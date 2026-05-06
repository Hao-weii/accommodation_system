from django.db import models
from django.conf import settings
from django.utils import timezone
import random
import string
from django.core.exceptions import ValidationError


class Booking(models.Model):
    """預訂/租賃模型，記錄訂房流程"""

    class Status(models.TextChoices):
        PENDING = 'PENDING', '待確認'
        CONFIRMED = 'CONFIRMED', '已確認'
        CHECKED_IN = 'CHECKED_IN', '已入住'
        EXTENDED = 'EXTENDED', '延長入住'
        REQUESTING_CHECKOUT = 'REQUESTING_CHECKOUT', '請求退房'
        CHECKED_OUT = 'CHECKED_OUT', '已退房'
        OVERDUE = 'OVERDUE', '逾期未退'
        DAMAGED = 'DAMAGED', '損壞待處理'
        EMERGENCY = 'EMERGENCY', '意外情況'
        CANCELLED = 'CANCELLED', '已取消'

    # 關聯
    rental_property = models.ForeignKey(
        'properties.Property',  # 使用字符串引用避免循環導入
        on_delete=models.CASCADE,
        related_name='bookings',
        verbose_name='房源'
    )
    guest = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bookings',
        verbose_name='房客'
    )

    # 預訂編號
    booking_number = models.CharField(
        max_length=20,
        unique=True,
        verbose_name='預訂編號',
        blank=True
    )

    # 時間資訊
    check_in_date = models.DateField(verbose_name='入住日期')
    check_out_date = models.DateField(verbose_name='退房日期')
    booking_date = models.DateTimeField(auto_now_add=True, verbose_name='預訂日期')
    actual_check_in_date = models.DateField(
        blank=True, null=True, verbose_name='實際入住日期')
    actual_check_out_date = models.DateField(
        blank=True, null=True, verbose_name='實際退房日期')

    # 狀態與金額
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name='狀態'
    )
    total_price = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name='總價')

    # 額外資訊
    guest_count = models.PositiveIntegerField(default=1, verbose_name='入住人數')
    special_requests = models.TextField(
        blank=True, null=True, verbose_name='特殊要求')
    host_notes = models.TextField(blank=True, null=True, verbose_name='房東備註')

    # 時間戳記
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='創建時間')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新時間')

    class Meta:
        verbose_name = '預訂'
        verbose_name_plural = '預訂'
        ordering = ['-booking_date']

    def __str__(self):
        return f"{self.booking_number} - {self.guest.username} - {self.rental_property.title}"

    def clean(self):
        """驗證預訂數據"""
        super().clean()

        # 檢查日期有效性
        if self.check_in_date and self.check_out_date:
            if self.check_in_date >= self.check_out_date:
                raise ValidationError('退房日期必須晚於入住日期')

            if self.check_in_date < timezone.now().date():
                raise ValidationError('入住日期不能是過去的日期')

        # 檢查是否有 rental_property 屬性
        if not hasattr(self, 'rental_property') or not self.rental_property:
            # 在表單驗證階段可能沒有設置，跳過對 rental_property 相關的檢查
            return

        # 檢查入住人數
        if self.guest_count > self.rental_property.max_guests:
            raise ValidationError(
                f'入住人數不能超過房源最大容納人數 ({self.rental_property.max_guests})')

        # 檢查日期衝突
        if self.pk is None:  # 新建預訂時檢查
            conflicting_bookings = Booking.objects.filter(
                rental_property=self.rental_property,
                status__in=['CONFIRMED', 'CHECKED_IN', 'EXTENDED'],
                check_in_date__lt=self.check_out_date,
                check_out_date__gt=self.check_in_date
            ).exclude(pk=self.pk)

            if conflicting_bookings.exists():
                raise ValidationError('該日期範圍內已有其他預訂')

    def calculate_total_price(self):
        """計算預訂總價"""
        if not self.check_in_date or not self.check_out_date:
            return 0

        # 如果 rental_property 尚未設置，返回默認值
        if not hasattr(self, 'rental_property') or not self.rental_property:
            return 0

        try:
            days = self.get_days_count()
            base_price = self.rental_property.price_per_day
            total_price = base_price * days

            # 根據入住人數調整價格
            if self.guest_count > self.rental_property.base_guests:
                extra_guests = self.guest_count - self.rental_property.base_guests
                total_price += extra_guests * self.rental_property.price_per_extra_guest * days

            return total_price
        except Exception:
            # 在某些情況下可能無法訪問 rental_property 的相關屬性
            return 0

    def save(self, *args, **kwargs):
        # 如果是新建預訂且沒有預訂編號，則生成一個
        if not self.booking_number:
            self.booking_number = self._generate_booking_number()

        # 計算總價
        if not self.total_price:
            self.total_price = self.calculate_total_price()

        # 檢查狀態是否改變
        if self.pk:
            old_instance = Booking.objects.get(pk=self.pk)
            if old_instance.status != self.status:
                self._handle_status_change(old_instance.status, self.status)

        super().save(*args, **kwargs)

    def _generate_booking_number(self):
        """生成預訂編號：BK + 年月日 + 4位隨機數字"""
        date_str = timezone.now().strftime('%Y%m%d')
        random_str = ''.join(random.choices(string.digits, k=4))
        booking_number = f'BK{date_str}{random_str}'

        # 確保編號唯一
        while Booking.objects.filter(booking_number=booking_number).exists():
            random_str = ''.join(random.choices(string.digits, k=4))
            booking_number = f'BK{date_str}{random_str}'

        return booking_number

    def _handle_status_change(self, old_status, new_status):
        """處理狀態變更時的操作"""
        if new_status == self.Status.CONFIRMED:
            self._send_booking_confirmation()
        elif new_status == self.Status.CHECKED_IN:
            self._send_checkin_notification()
        elif new_status == self.Status.CHECKED_OUT:
            self._send_checkout_notification()
            self._trigger_review_process()

    def _send_booking_confirmation(self):
        """發送預訂確認通知"""
        # TODO: 實現發送通知的邏輯
        pass

    def _send_checkin_notification(self):
        """發送入住通知"""
        # TODO: 實現發送通知的邏輯
        pass

    def _send_checkout_notification(self):
        """發送退房通知"""
        # TODO: 實現發送通知的邏輯
        pass

    def _trigger_review_process(self):
        """觸發評價流程"""
        # TODO: 實現評價流程的邏輯
        pass

    def get_days_count(self):
        """計算入住天數"""
        if self.check_in_date and self.check_out_date:
            return (self.check_out_date - self.check_in_date).days
        return 0


class HouseConditionRecord(models.Model):
    """房屋狀況記錄模型，記錄入住退房時房屋狀況"""

    class RecordType(models.TextChoices):
        CHECK_IN = 'CHECK_IN', '入住記錄'
        CHECK_OUT = 'CHECK_OUT', '退房記錄'

    booking = models.ForeignKey(
        'Booking',  # 使用字符串引用避免循環導入
        on_delete=models.CASCADE,
        related_name='condition_records',
        verbose_name='預訂'
    )
    recorder = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='condition_records',
        verbose_name='記錄者'
    )
    record_type = models.CharField(
        max_length=10,
        choices=RecordType.choices,
        verbose_name='記錄類型'
    )
    description = models.TextField(verbose_name='描述')
    is_damaged = models.BooleanField(default=False, verbose_name='是否有損壞')
    damage_details = models.TextField(
        blank=True, null=True, verbose_name='損壞詳情')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='創建時間')

    class Meta:
        verbose_name = '房屋狀況記錄'
        verbose_name_plural = '房屋狀況記錄'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_record_type_display()} - {self.booking.rental_property.title} ({self.created_at.date()})"


class ConditionRecordImage(models.Model):
    """房屋狀況記錄照片模型"""

    condition_record = models.ForeignKey(
        HouseConditionRecord,
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name='房屋狀況記錄'
    )
    image = models.ImageField(
        upload_to='condition_record_images/', verbose_name='照片')
    caption = models.CharField(
        max_length=200, blank=True, null=True, verbose_name='說明')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='上傳時間')

    class Meta:
        verbose_name = '房屋狀況記錄照片'
        verbose_name_plural = '房屋狀況記錄照片'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.condition_record.booking.rental_property.title} - {self.caption if self.caption else '照片'}"
