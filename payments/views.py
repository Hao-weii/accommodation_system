from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from bookings.models import Booking
from .models import Payment
from rest_framework import viewsets, filters, pagination
from .serializers import PaymentSerializer
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.permissions import IsAuthenticated

# Create your views here.


@login_required
def create_payment(request, booking_pk):
    """創建支付"""
    booking = get_object_or_404(Booking, pk=booking_pk)

    # 檢查用戶是否有權限支付
    if request.user != booking.guest:
        messages.error(request, '您沒有權限為此預訂付款')
        return redirect('booking_detail', pk=booking_pk)

    # 檢查是否已經支付
    if Payment.objects.filter(booking=booking).exists():
        messages.error(request, '此預訂已經支付過了')
        return redirect('booking_detail', pk=booking_pk)

    if request.method == 'POST':
        # 這裡應該添加實際的支付邏輯
        # 目前只是創建一個支付記錄
        payment = Payment.objects.create(
            booking=booking,
            amount=booking.total_price,
            payer=request.user,
            status=Payment.PaymentStatus.PENDING
        )

        messages.success(request, '支付已創建，請完成付款')
        return redirect('payment_detail', pk=payment.pk)

    return render(request, 'payments/create_payment.html', {
        'booking': booking
    })


# TODO: 實現支付詳情視圖
# @login_required
# def payment_detail(request, pk):
#     """查看支付詳情"""
#     payment = get_object_or_404(Payment, pk=pk)
#
#     # 檢查用戶是否有權限查看
#     if request.user != payment.payer and request.user != payment.booking.rental_property.host:
#         messages.error(request, '您沒有權限查看此支付')
#         return redirect('booking_detail', pk=payment.booking.pk)
#
#     return render(request, 'payments/payment_detail.html', {
#         'payment': payment
#     })

class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'booking']
    search_fields = ['booking__id']
    ordering_fields = ['created_at', 'amount']
    ordering = ['-created_at']
    pagination_class = pagination.PageNumberPagination
    permission_classes = [IsAuthenticated]
    """
    list:
    取得支付列表，可搜尋、排序、分頁。
    retrieve:
    取得單一支付詳情。
    create:
    新增支付（需登入）。
    update:
    更新支付（需登入）。
    delete:
    刪除支付（需登入）。
    """
