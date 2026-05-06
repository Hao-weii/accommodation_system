from django.db import models


class Payment(models.Model):
    """付款模型，記錄交易付款資訊"""

    class PaymentMethod(models.TextChoices):
        CREDIT_CARD = 'CREDIT_CARD', '信用卡'
        DEBIT_CARD = 'DEBIT_CARD', '金融卡'
        PAYPAL = 'PAYPAL', 'PayPal'
        GOOGLE_PAY = 'GOOGLE_PAY', 'Google Pay'
        APPLE_PAY = 'APPLE_PAY', 'Apple Pay'
        BANK_TRANSFER = 'BANK_TRANSFER', '銀行轉帳'
        OTHER = 'OTHER', '其他'

    class PaymentStatus(models.TextChoices):
        PENDING = 'PENDING', '待處理'
        PROCESSING = 'PROCESSING', '處理中'
        COMPLETED = 'COMPLETED', '已完成'
        FAILED = 'FAILED', '失敗'
        REFUNDED = 'REFUNDED', '已退款'
        PARTIALLY_REFUNDED = 'PARTIALLY_REFUNDED', '部分退款'
        CANCELLED = 'CANCELLED', '已取消'

    booking = models.ForeignKey(
        'bookings.Booking',  # 使用字符串引用避免循環導入
        on_delete=models.CASCADE,
        related_name='payments',
        verbose_name='預訂'
    )
    amount = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name='金額')
    payment_method = models.CharField(
        max_length=20,
        choices=PaymentMethod.choices,
        verbose_name='付款方式'
    )
    status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING,
        verbose_name='狀態'
    )
    transaction_id = models.CharField(
        max_length=100, blank=True, null=True, verbose_name='交易識別碼')
    payment_date = models.DateTimeField(
        blank=True, null=True, verbose_name='付款日期')

    # 信用卡資訊 (加密或部分顯示)
    card_last_four = models.CharField(
        max_length=4, blank=True, null=True, verbose_name='卡號末四碼')
    card_type = models.CharField(
        max_length=20, blank=True, null=True, verbose_name='卡片類型')

    # 退款資訊
    refund_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name='退款金額'
    )
    refund_date = models.DateTimeField(
        blank=True, null=True, verbose_name='退款日期')
    refund_reason = models.TextField(
        blank=True, null=True, verbose_name='退款原因')

    # 其他付款資訊
    notes = models.TextField(blank=True, null=True, verbose_name='備註')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='創建時間')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新時間')

    class Meta:
        verbose_name = '付款'
        verbose_name_plural = '付款'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.booking} - {self.amount} ({self.get_status_display()})"
