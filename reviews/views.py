from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import get_user_model
from .models import Review, ReviewReply
from .forms import ReviewForm, ReviewReplyForm
from bookings.models import Booking
from properties.models import Property
from rest_framework import viewsets, filters, pagination
from django_filters.rest_framework import DjangoFilterBackend
from .serializers import ReviewSerializer
from rest_framework.permissions import IsAuthenticated

# Create your views here.


@login_required
def create_review(request, booking_pk):
    """創建評價"""
    booking = get_object_or_404(Booking, pk=booking_pk)

    # 檢查用戶是否有權限評價
    if request.user != booking.guest and request.user != booking.property.host:
        messages.error(request, '您沒有權限評價此預訂')
        return redirect('bookings:booking_detail', pk=booking_pk)

    # 檢查是否已經評價過
    review_type = 'GUEST_TO_HOST' if request.user == booking.guest else 'HOST_TO_GUEST'
    if Review.objects.filter(booking=booking, review_type=review_type).exists():
        messages.error(request, '您已經評價過此預訂')
        return redirect('bookings:booking_detail', pk=booking_pk)

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.booking = booking
            review.reviewer = request.user
            review.reviewee = booking.property.host if request.user == booking.guest else booking.guest
            review.review_type = review_type
            review.save()
            messages.success(request, '評價已成功提交，等待審核')
            return redirect('bookings:booking_detail', pk=booking_pk)
    else:
        form = ReviewForm()

    return render(request, 'reviews/create_review.html', {
        'form': form,
        'booking': booking
    })


@login_required
def review_detail(request, pk):
    """查看評價詳情"""
    review = get_object_or_404(Review, pk=pk)

    # 檢查用戶是否有權限查看
    if request.user != review.reviewer and request.user != review.reviewee:
        messages.error(request, '您沒有權限查看此評價')
        return redirect('bookings:booking_detail', pk=review.booking.pk)

    if request.method == 'POST' and request.user == review.reviewee:
        reply_form = ReviewReplyForm(request.POST)
        if reply_form.is_valid():
            reply = reply_form.save(commit=False)
            reply.review = review
            reply.user = request.user
            reply.save()
            messages.success(request, '回覆已成功提交')
            return redirect('reviews:review_detail', pk=pk)
    else:
        reply_form = ReviewReplyForm()

    return render(request, 'reviews/review_detail.html', {
        'review': review,
        'reply_form': reply_form
    })


@login_required
def edit_review(request, pk):
    """編輯評價"""
    review = get_object_or_404(Review, pk=pk)

    # 檢查用戶是否有權限編輯
    if request.user != review.reviewer:
        messages.error(request, '您沒有權限編輯此評價')
        return redirect('reviews:review_detail', pk=pk)

    if request.method == 'POST':
        form = ReviewForm(request.POST, instance=review)
        if form.is_valid():
            form.save()
            messages.success(request, '評價已成功更新')
            return redirect('reviews:review_detail', pk=pk)
    else:
        form = ReviewForm(instance=review)

    return render(request, 'reviews/edit_review.html', {
        'form': form,
        'review': review
    })


@login_required
def delete_review(request, pk):
    """刪除評價"""
    review = get_object_or_404(Review, pk=pk)

    # 檢查用戶是否有權限刪除
    if request.user != review.reviewer:
        messages.error(request, '您沒有權限刪除此評價')
        return redirect('reviews:review_detail', pk=pk)

    if request.method == 'POST':
        booking_pk = review.booking.pk
        review.delete()
        messages.success(request, '評價已成功刪除')
        return redirect('bookings:booking_detail', pk=booking_pk)

    return render(request, 'reviews/delete_review.html', {
        'review': review
    })


@login_required
def property_reviews(request, property_pk):
    """查看房源的所有評價"""
    property = get_object_or_404(Property, pk=property_pk)
    reviews = Review.objects.filter(
        booking__property=property,
        status='APPROVED'
    ).order_by('-created_at')

    return render(request, 'reviews/property_reviews.html', {
        'property': property,
        'reviews': reviews
    })


@login_required
def user_reviews(request, user_pk):
    """查看用戶的所有評價"""
    user = get_object_or_404(get_user_model(), pk=user_pk)
    reviews = Review.objects.filter(
        reviewee=user,
        status='APPROVED'
    ).order_by('-created_at')

    return render(request, 'reviews/user_reviews.html', {
        'user': user,
        'reviews': reviews
    })


@login_required
def my_received_reviews(request):
    """查看我收到的評價"""
    reviews = Review.objects.filter(
        reviewee=request.user,
        status='APPROVED'
    ).order_by('-created_at')

    return render(request, 'reviews/my_received_reviews.html', {
        'reviews': reviews
    })


@login_required
def my_given_reviews(request):
    """查看我發出的評價"""
    reviews = Review.objects.filter(
        reviewer=request.user
    ).order_by('-created_at')

    return render(request, 'reviews/my_given_reviews.html', {
        'reviews': reviews
    })


@login_required
def reply_to_review(request, pk):
    """回覆評價"""
    review = get_object_or_404(Review, pk=pk)

    # 檢查用戶是否有權限回覆
    if request.user != review.reviewee:
        messages.error(request, '您沒有權限回覆此評價')
        return redirect('reviews:review_detail', pk=pk)

    if request.method == 'POST':
        form = ReviewReplyForm(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.review = review
            reply.user = request.user
            reply.save()
            messages.success(request, '回覆已成功提交')
            return redirect('reviews:review_detail', pk=pk)
    else:
        form = ReviewReplyForm()

    return render(request, 'reviews/reply_to_review.html', {
        'form': form,
        'review': review
    })


@login_required
def edit_reply(request, pk):
    """編輯回覆"""
    reply = get_object_or_404(ReviewReply, pk=pk)

    # 檢查用戶是否有權限編輯
    if request.user != reply.user:
        messages.error(request, '您沒有權限編輯此回覆')
        return redirect('reviews:review_detail', pk=reply.review.pk)

    if request.method == 'POST':
        form = ReviewReplyForm(request.POST, instance=reply)
        if form.is_valid():
            form.save()
            messages.success(request, '回覆已成功更新')
            return redirect('reviews:review_detail', pk=reply.review.pk)
    else:
        form = ReviewReplyForm(instance=reply)

    return render(request, 'reviews/edit_reply.html', {
        'form': form,
        'reply': reply
    })


@login_required
def delete_reply(request, pk):
    """刪除回覆"""
    reply = get_object_or_404(ReviewReply, pk=pk)

    # 檢查用戶是否有權限刪除
    if request.user != reply.user:
        messages.error(request, '您沒有權限刪除此回覆')
        return redirect('reviews:review_detail', pk=reply.review.pk)

    if request.method == 'POST':
        review_pk = reply.review.pk
        reply.delete()
        messages.success(request, '回覆已成功刪除')
        return redirect('reviews:review_detail', pk=review_pk)

    return render(request, 'reviews/delete_reply.html', {
        'reply': reply
    })


class ReviewViewSet(viewsets.ModelViewSet):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'reviewer', 'reviewee', 'booking']
    search_fields = ['reviewer__username', 'reviewee__username', 'booking__id']
    ordering_fields = ['created_at', 'rating']
    ordering = ['-created_at']
    pagination_class = pagination.PageNumberPagination
    permission_classes = [IsAuthenticated]
    """
    list:
    取得評價列表，可搜尋、排序、分頁。
    retrieve:
    取得單一評價詳情。
    create:
    新增評價（需登入）。
    update:
    更新評價（需登入）。
    delete:
    刪除評價（需登入）。
    """
