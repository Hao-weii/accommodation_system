from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.utils import timezone
from django.views.generic import ListView
from .models import Booking, HouseConditionRecord, ConditionRecordImage
from properties.models import Property
from favorites.models import Favorite
from .forms import BookingForm  # 導入 BookingForm
from rest_framework import viewsets, filters, pagination
from django_filters.rest_framework import DjangoFilterBackend
from .serializers import BookingSerializer
from rest_framework.permissions import IsAuthenticated

# Create your views here.


@login_required
def booking_create(request, property_pk):
    """創建預訂，使用 BookingForm 進行驗證"""
    property = get_object_or_404(Property, pk=property_pk)

    if request.method == 'POST':
        # 使用 POST 數據和 property 實例初始化表單
        form = BookingForm(request.POST, property=property)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.rental_property = property
            booking.guest = request.user
            booking.total_price = booking.calculate_total_price()  # 計算總價
            booking.status = 'PENDING'  # 或根據業務邏輯設置為 CONFIRMED
            booking.save()
            messages.success(request, '預訂請求已提交')
            # 成功後重定向到預訂詳情頁面或其他頁面
            # 假設您有 booking_detail 的 URL name
            # return redirect('bookings:booking_detail', pk=booking.pk)
            # 暫時重定向到用戶的儀表板
            return redirect('users:guest_dashboard')
        else:
            # 如果表單無效，顯示錯誤信息
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(
                        request, f"{form.fields[field].label if field in form.fields else field}: {error}")
            # 保留 property 對象以便重新渲染模板

    else:  # GET 請求
        # 嘗試從 GET 參數獲取初始值
        initial_data = {}
        # 處理入住日期
        if 'check_in_date' in request.GET and request.GET.get('check_in_date'):
            initial_data['check_in_date'] = request.GET.get('check_in_date')

        # 處理退房日期
        if 'check_out_date' in request.GET and request.GET.get('check_out_date'):
            initial_data['check_out_date'] = request.GET.get('check_out_date')

        # 處理入住人數，確保轉換為整數
        if 'guests' in request.GET and request.GET.get('guests'):
            try:
                guests = int(request.GET.get('guests'))
                if guests > 0:
                    initial_data['guest_count'] = guests
            except (ValueError, TypeError):
                # 如果無法轉換為整數，不設置初始值
                pass

        # 使用初始數據和 property 實例初始化表單
        form = BookingForm(initial=initial_data, property=property)

    # 無論 GET 或 POST 失敗，都渲染帶有表單的模板
    return render(request, 'bookings/booking_create.html', {'property': property, 'form': form})


@login_required
def booking_detail(request, pk):
    """顯示預訂詳情"""
    booking = get_object_or_404(Booking, pk=pk)
    if request.user != booking.guest and request.user != booking.rental_property.owner:
        messages.error(request, '您沒有權限查看此預訂')
        return redirect('properties:property_list')

    return render(request, 'bookings/booking_detail.html', {'booking': booking})


@login_required
def booking_confirm(request, pk):
    """確認預訂"""
    booking = get_object_or_404(Booking, pk=pk)
    if request.user != booking.rental_property.owner:
        messages.error(request, '您沒有權限確認此預訂')
        return redirect('bookings:booking_detail', pk=pk)

    booking.status = 'CONFIRMED'
    booking.save()
    messages.success(request, '預訂已確認')
    return redirect('bookings:booking_detail', pk=pk)


@login_required
def booking_cancel(request, pk):
    """取消預訂"""
    booking = get_object_or_404(Booking, pk=pk)
    if request.user != booking.guest and request.user != booking.rental_property.owner:
        messages.error(request, '您沒有權限取消此預訂')
        return redirect('bookings:booking_detail', pk=pk)

    booking.status = 'CANCELLED'
    booking.save()
    messages.success(request, '預訂已取消')
    return redirect('bookings:booking_detail', pk=pk)


@login_required
def check_in(request, pk):
    """辦理入住"""
    booking = get_object_or_404(Booking, pk=pk)
    if request.user != booking.rental_property.owner:
        messages.error(request, '您沒有權限辦理入住')
        return redirect('bookings:booking_detail', pk=pk)

    booking.check_in_time = timezone.now()
    booking.status = 'CHECKED_IN'
    booking.save()
    messages.success(request, '入住已辦理')
    return redirect('bookings:booking_detail', pk=pk)


@login_required
def check_out(request, pk):
    """辦理退房"""
    booking = get_object_or_404(Booking, pk=pk)
    if request.user != booking.rental_property.owner:
        messages.error(request, '您沒有權限辦理退房')
        return redirect('bookings:booking_detail', pk=pk)

    booking.check_out_time = timezone.now()
    booking.status = 'CHECKED_OUT'
    booking.save()
    messages.success(request, '退房已辦理')
    return redirect('bookings:booking_detail', pk=pk)


@login_required
def extend_stay(request, pk):
    """延長入住時間"""
    booking = get_object_or_404(Booking, pk=pk)
    if request.user != booking.guest and request.user != booking.rental_property.owner:
        messages.error(request, '您沒有權限操作此預訂')
        return redirect('bookings:booking_detail', pk=pk)

    # TODO: 實現延長入住的邏輯
    booking.status = 'EXTENDED'
    booking.save()
    messages.success(request, '已延長入住')
    return redirect('bookings:booking_detail', pk=pk)


@login_required
def house_condition(request, pk):
    """記錄房屋狀況"""
    booking = get_object_or_404(Booking, pk=pk)
    if request.user != booking.guest and request.user != booking.rental_property.owner:
        messages.error(request, '您沒有權限查看此預訂的房屋狀況')
        return redirect('bookings:booking_detail', pk=pk)

    # 獲取該預訂的所有房屋狀況記錄
    condition_records = booking.house_condition_records.all()

    return render(request, 'bookings/house_condition.html', {
        'booking': booking,
        'condition_records': condition_records
    })


@login_required
def create_condition_record(request, pk):
    """創建房屋狀況記錄"""
    booking = get_object_or_404(Booking, pk=pk)
    if request.user != booking.guest and request.user != booking.rental_property.owner:
        messages.error(request, '您沒有權限創建房屋狀況記錄')
        return redirect('bookings:booking_detail', pk=pk)

    if request.method == 'POST':
        # TODO: 處理表單提交
        description = request.POST.get('description')
        record_type = request.POST.get('record_type')
        
        condition_record = HouseConditionRecord.objects.create(
            booking=booking,
            created_by=request.user,
            description=description,
            record_type=record_type
        )
        
        messages.success(request, '房屋狀況記錄已創建')
        return redirect('bookings:condition_record_detail', record_pk=condition_record.pk)
    
    return render(request, 'bookings/create_condition_record.html', {
        'booking': booking
    })


@login_required
def condition_record_detail(request, record_pk):
    """查看房屋狀況記錄詳情"""
    condition_record = get_object_or_404(HouseConditionRecord, pk=record_pk)
    booking = condition_record.booking

    if request.user != booking.guest and request.user != booking.rental_property.owner:
        messages.error(request, '您沒有權限查看此房屋狀況記錄')
        return redirect('bookings:booking_detail', pk=booking.pk)

    return render(request, 'bookings/condition_record_detail.html', {
        'condition_record': condition_record,
        'booking': booking
    })


@login_required
def upload_condition_images(request, record_pk):
    """上傳房屋狀況圖片"""
    condition_record = get_object_or_404(HouseConditionRecord, pk=record_pk)
    booking = condition_record.booking

    if request.user != booking.rental_property.owner:
        messages.error(request, '您沒有權限上傳房屋狀況圖片')
        return redirect('condition_record_detail', record_pk=record_pk)

    if request.method == 'POST':
        images = request.FILES.getlist('images')
        for image in images:
            ConditionRecordImage.objects.create(
                condition_record=condition_record,
                image=image,
                uploaded_by=request.user
            )
        messages.success(request, '圖片上傳成功')
        return redirect('condition_record_detail', record_pk=record_pk)

    return render(request, 'bookings/upload_condition_images.html', {
        'condition_record': condition_record,
        'booking': booking
    })


class BookingList(LoginRequiredMixin, ListView):
    """預訂列表視圖 (要求登入)"""
    model = Booking
    template_name = 'bookings/booking_list.html'
    context_object_name = 'bookings'
    paginate_by = 10

    def get_queryset(self):
        """根據用戶角色過濾預訂"""
        user = self.request.user
        if user.role == user.Role.HOST:
            # 房東查看自己房源的預訂
            properties = Property.objects.filter(owner=user)
            return Booking.objects.filter(rental_property__in=properties)
        else:
            # 房客查看自己的預訂
            return Booking.objects.filter(guest=user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # 因為使用了 LoginRequiredMixin，這裡的 user 一定是登入用戶
        context['user_role'] = self.request.user.role
        return context


@login_required
def booking_history(request):
    """顯示預訂歷史記錄"""
    user = request.user
    if user.role == user.Role.HOST:
        # 房東查看自己房源的歷史預訂
        bookings = Booking.objects.filter(
            rental_property__host=user,
            status__in=['CHECKED_OUT', 'CANCELLED']
        ).order_by('-check_out_date')
    else:
        # 房客查看自己的歷史預訂
        bookings = Booking.objects.filter(
            guest=user,
            status__in=['CHECKED_OUT', 'CANCELLED']
        ).order_by('-check_out_date')

    context = {
        'bookings': bookings,
        'user_role': user.role
    }
    return render(request, 'bookings/booking_history.html', context)


@login_required
def guest_bookings(request):
    """顯示房客的預訂列表"""
    bookings = Booking.objects.filter(
        guest=request.user).order_by('-created_at')
    return render(request, 'bookings/guest_bookings.html', {'bookings': bookings})


@login_required
def guest_favorites(request):
    """顯示房客的收藏列表"""
    favorites = Favorite.objects.filter(user=request.user)
    return render(request, 'bookings/guest_favorites.html', {'favorites': favorites})


@login_required
def host_bookings(request):
    # 直接通過rental_property__owner過濾當前用戶的所有預訂
    bookings = Booking.objects.filter(rental_property__owner=request.user)
    return render(request, 'bookings/host_bookings.html', {
        'bookings': bookings
    })


class BookingViewSet(viewsets.ModelViewSet):
    queryset = Booking.objects.all()
    serializer_class = BookingSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'guest', 'rental_property']
    search_fields = ['guest__username', 'rental_property__title']
    ordering_fields = ['created_at', 'check_in_date', 'check_out_date']
    ordering = ['-created_at']
    pagination_class = pagination.PageNumberPagination
    permission_classes = [IsAuthenticated]
    """
    list:
    取得預訂列表，可搜尋、排序、分頁。
    retrieve:
    取得單一預訂詳情。
    create:
    新增預訂（需登入）。
    update:
    更新預訂（需登入）。
    delete:
    刪除預訂（需登入）。
    """
