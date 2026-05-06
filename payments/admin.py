from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'booking', 'amount',
                    'payment_method', 'status', 'payment_date')
    list_filter = ('payment_method', 'status', 'payment_date')
    search_fields = ('booking__property__title',
                     'booking__guest__username', 'transaction_id')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('關聯', {'fields': ('booking',)}),
        ('付款資訊', {'fields': ('amount', 'payment_method',
         'status', 'transaction_id', 'payment_date')}),
        ('卡片資訊', {'fields': ('card_last_four', 'card_type')}),
        ('退款資訊', {'fields': ('refund_amount', 'refund_date', 'refund_reason')}),
        ('其他資訊', {'fields': ('notes', 'created_at', 'updated_at')}),
    )
