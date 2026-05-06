from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from django.db.models import Count, Sum, Avg, F
from django.http import HttpResponse
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.core.mail import send_mail
import csv
from datetime import timedelta
from .models import Booking, HouseConditionRecord, ConditionRecordImage


class ConditionRecordImageInline(admin.TabularInline):
    model = ConditionRecordImage
    extra = 1
    fields = ['image', 'caption', 'image_preview']
    readonly_fields = ['image_preview']

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-height: 100px;"/>',
                obj.image.url
            )
        return "無圖片"
    image_preview.short_description = '圖片預覽'


class HouseConditionRecordInline(admin.TabularInline):
    model = HouseConditionRecord
    extra = 0
    show_change_link = True
    fields = ['record_type', 'recorder',
              'description', 'is_damaged', 'damage_details']
    readonly_fields = ['created_at']


# 自定義預訂時長過濾器
class BookingDurationFilter(admin.SimpleListFilter):
    title = '預訂時長'
    parameter_name = 'duration'

    def lookups(self, request, model_admin):
        return (
            ('short', '短期 (1-3天)'),
            ('medium', '中期 (4-7天)'),
            ('long', '長期 (8天以上)'),
        )

    def queryset(self, request, queryset):
        if self.value() == 'short':
            return queryset.filter(check_out_date__sub=F('check_in_date')).filter(check_out_date__sub=F('check_in_date') <= 3)
        if self.value() == 'medium':
            return queryset.filter(check_out_date__sub=F('check_in_date')).filter(check_out_date__sub=F('check_in_date') > 3).filter(check_out_date__sub=F('check_in_date') <= 7)
        if self.value() == 'long':
            return queryset.filter(check_out_date__sub=F('check_in_date')).filter(check_out_date__sub=F('check_in_date') > 7)
        return queryset


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('booking_number_display', 'property_info', 'guest_info',
                    'date_range', 'status_badge', 'total_price_display')
    list_filter = [
        BookingDurationFilter,
        'status',
        ('check_in_date', admin.DateFieldListFilter),
        ('check_out_date', admin.DateFieldListFilter),
        'rental_property__city'
    ]
    search_fields = [
        'booking_number', 'rental_property__title', 'guest__username',
        'guest__email', 'special_requests'
    ]
    readonly_fields = ('booking_number', 'booking_date', 'created_at',
                       'updated_at', 'days_count', 'total_price')

    def booking_number_display(self, obj):
        return format_html(
            '<span style="font-family: monospace;">{}</span>',
            obj.booking_number
        )
    booking_number_display.short_description = '預訂編號'

    def property_info(self, obj):
        return format_html(
            '<strong>{}</strong><br/>'
            '<small style="color: #6c757d;">{}, {}</small>',
            obj.rental_property.title,
            obj.rental_property.city,
            obj.rental_property.district
        )
    property_info.short_description = '房源資訊'

    def guest_info(self, obj):
        return format_html(
            '<span style="color: #007bff;">{}</span><br/>'
            '<small style="color: #6c757d;">{}</small>',
            obj.guest.username,
            obj.guest.email
        )
    guest_info.short_description = '房客資訊'

    def date_range(self, obj):
        return format_html(
            '入住：<span style="color: #28a745;">{}</span><br/>'
            '退房：<span style="color: #dc3545;">{}</span>',
            obj.check_in_date,
            obj.check_out_date
        )
    date_range.short_description = '入住期間'

    def status_badge(self, obj):
        colors = {
            'PENDING': '#ffc107',      # 黃色
            'CONFIRMED': '#28a745',    # 綠色
            'CHECKED_IN': '#007bff',   # 藍色
            'CHECKED_OUT': '#6c757d',  # 灰色
            'CANCELLED': '#dc3545'     # 紅色
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; '
            'border-radius: 3px;">{}</span>',
            colors.get(obj.status, '#6c757d'),
            obj.get_status_display()
        )
    status_badge.short_description = '狀態'

    def total_price_display(self, obj):
        return format_html(
            '<span style="color: #28a745;">NT$ {}</span>',
            obj.total_price
        )
    total_price_display.short_description = '總金額'

    def days_count(self, obj):
        if obj.check_in_date and obj.check_out_date:
            delta = obj.check_out_date - obj.check_in_date
            return delta.days
        return 0
    days_count.short_description = '入住天數'

    fieldsets = (
        ('預訂資訊', {
            'fields': (
                ('rental_property', 'guest'),
                'status'
            ),
            'description': '預訂的基本資訊'
        }),
        ('時間資訊', {
            'fields': (
                ('check_in_date', 'check_out_date'),
                ('actual_check_in_date', 'actual_check_out_date'),
                'booking_date',
                'days_count'
            ),
            'description': '入住和退房時間資訊'
        }),
        ('費用資訊', {
            'fields': (
                'total_price',
                'guest_count'
            ),
            'description': '預訂費用相關資訊'
        }),
        ('備註資訊', {
            'fields': (
                'special_requests',
                'host_notes'
            ),
            'classes': ('collapse',),
            'description': '特殊要求和房東備註'
        }),
        ('時間戳記', {
            'fields': (
                'created_at',
                'updated_at'
            ),
            'classes': ('collapse',),
            'description': '系統時間記錄'
        }),
    )

    inlines = [HouseConditionRecordInline]

    actions = [
        'confirm_bookings', 'check_in_bookings',
        'check_out_bookings', 'cancel_bookings',
        'export_as_csv'
    ]

    def confirm_bookings(self, request, queryset):
        updated = queryset.filter(status='PENDING').update(
            status='CONFIRMED'
        )
        self.message_user(request, f'已確認 {updated} 筆預訂')
    confirm_bookings.short_description = '確認選中的預訂'

    def check_in_bookings(self, request, queryset):
        now = timezone.now().date()
        updated = queryset.filter(status='CONFIRMED').update(
            status='CHECKED_IN',
            actual_check_in_date=now
        )
        self.message_user(request, f'已將 {updated} 筆預訂標記為已入住')
    check_in_bookings.short_description = '將選中的預訂標記為已入住'

    def check_out_bookings(self, request, queryset):
        now = timezone.now().date()
        updated = queryset.filter(status='CHECKED_IN').update(
            status='CHECKED_OUT',
            actual_check_out_date=now
        )
        self.message_user(request, f'已將 {updated} 筆預訂標記為已退房')
    check_out_bookings.short_description = '將選中的預訂標記為已退房'

    def cancel_bookings(self, request, queryset):
        updated = queryset.filter(
            status__in=['PENDING', 'CONFIRMED']
        ).update(status='CANCELLED')
        self.message_user(request, f'已取消 {updated} 筆預訂')
    cancel_bookings.short_description = '取消選中的預訂'

    def export_as_csv(self, request, queryset):
        meta = self.model._meta
        field_names = [field.name for field in meta.fields]

        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename=預訂清單.csv'
        response.write('\ufeff'.encode('utf8'))  # 添加 BOM 以支持中文

        writer = csv.writer(response)
        writer.writerow(
            [meta.get_field(field).verbose_name for field in field_names])

        for obj in queryset:
            row = []
            for field in field_names:
                value = getattr(obj, field)
                if hasattr(obj, f'get_{field}_display'):
                    value = getattr(obj, f'get_{field}_display')()
                row.append(str(value))
            writer.writerow(row)

        return response
    export_as_csv.short_description = '導出選中預訂為 CSV'

    # 添加統計信息到變更列表頁面
    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}
        queryset = self.get_queryset(request)
        today = timezone.now().date()

        stats = {
            'total_bookings': queryset.count(),
            'pending_bookings': queryset.filter(status='PENDING').count(),
            'today_check_in': queryset.filter(check_in_date=today).count(),
            'today_check_out': queryset.filter(check_out_date=today).count(),
            'total_revenue': queryset.filter(status__in=['CONFIRMED', 'CHECKED_IN', 'CHECKED_OUT']).aggregate(Sum('total_price'))['total_price__sum'] or 0,
            'avg_stay_length': queryset.filter(status__in=['CONFIRMED', 'CHECKED_IN', 'CHECKED_OUT']).annotate(
                stay_length=F('check_out_date') - F('check_in_date')
            ).aggregate(Avg('stay_length'))['stay_length__avg'] or 0
        }
        extra_context['stats'] = stats
        return super().changelist_view(request, extra_context=extra_context)

    class Media:
        css = {
            'all': ('admin/css/custom_admin.css',)
        }


@admin.register(HouseConditionRecord)
class HouseConditionRecordAdmin(admin.ModelAdmin):
    list_display = ('booking_info', 'record_type_badge',
                    'recorder_info', 'damage_status', 'created_at')
    list_filter = ('record_type', 'is_damaged', 'created_at')
    search_fields = [
        'booking__booking_number',
        'booking__rental_property__title',
        'recorder__username',
        'description',
        'damage_details'
    ]
    readonly_fields = ('created_at',)

    def booking_info(self, obj):
        return format_html(
            '<strong>{}</strong><br/>'
            '<small style="color: #6c757d;">{}</small>',
            obj.booking.booking_number,
            obj.booking.rental_property.title
        )
    booking_info.short_description = '預訂資訊'

    def record_type_badge(self, obj):
        colors = {
            'CHECK_IN': '#28a745',
            'CHECK_OUT': '#dc3545',
            'INSPECTION': '#007bff'
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; '
            'border-radius: 3px;">{}</span>',
            colors.get(obj.record_type, '#6c757d'),
            obj.get_record_type_display()
        )
    record_type_badge.short_description = '記錄類型'

    def recorder_info(self, obj):
        return format_html(
            '<span style="color: #007bff;">{}</span>',
            obj.recorder.username
        )
    recorder_info.short_description = '記錄者'

    def damage_status(self, obj):
        if obj.is_damaged:
            return format_html(
                '<span style="color: #dc3545;"><strong>✗</strong> 有損壞</span>'
            )
        return format_html(
            '<span style="color: #28a745;"><strong>✓</strong> 正常</span>'
        )
    damage_status.short_description = '損壞狀態'

    fieldsets = (
        ('基本資訊', {
            'fields': (
                'booking',
                'recorder',
                'record_type'
            ),
            'description': '記錄的基本資訊'
        }),
        ('檢查結果', {
            'fields': (
                'description',
                'is_damaged',
                'damage_details'
            ),
            'description': '房屋狀況檢查結果'
        }),
        ('時間戳記', {
            'fields': ('created_at',),
            'classes': ('collapse',),
            'description': '記錄時間'
        }),
    )

    inlines = [ConditionRecordImageInline]

    actions = ['mark_as_damaged', 'mark_as_normal']

    def mark_as_damaged(self, request, queryset):
        updated = queryset.update(is_damaged=True)
        self.message_user(request, f'已將 {updated} 筆記錄標記為損壞狀態')
    mark_as_damaged.short_description = '標記為損壞狀態'

    def mark_as_normal(self, request, queryset):
        updated = queryset.update(is_damaged=False)
        self.message_user(request, f'已將 {updated} 筆記錄標記為正常狀態')
    mark_as_normal.short_description = '標記為正常狀態'


@admin.register(ConditionRecordImage)
class ConditionRecordImageAdmin(admin.ModelAdmin):
    list_display = ('image_preview', 'record_info', 'caption', 'created_at')
    list_filter = ('created_at', 'condition_record__record_type')
    search_fields = [
        'condition_record__booking__booking_number',
        'condition_record__booking__rental_property__title',
        'caption'
    ]
    readonly_fields = ('created_at', 'image_preview')

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-height: 50px;"/>',
                obj.image.url
            )
        return "無圖片"
    image_preview.short_description = '圖片'

    def record_info(self, obj):
        return format_html(
            '<strong>{}</strong><br/>'
            '<small style="color: #6c757d;">{}</small>',
            obj.condition_record.booking.rental_property.title,
            obj.condition_record.get_record_type_display()
        )
    record_info.short_description = '記錄資訊'

    fieldsets = (
        ('基本資訊', {
            'fields': (
                'condition_record',
                'image',
                'image_preview',
                'caption'
            )
        }),
        ('時間戳記', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )

# 添加信號接收器


@receiver(pre_save, sender=Booking)
def booking_status_changed(sender, instance, **kwargs):
    if instance.pk:  # 如果是更新現有預訂
        old_instance = Booking.objects.get(pk=instance.pk)
        if old_instance.status != instance.status:
            # 發送狀態變更通知
            send_mail(
                '預訂狀態更新通知',
                f'您的預訂 {instance.booking_number} 狀態已更新為：{instance.get_status_display()}\n'
                f'房源：{instance.rental_property.title}\n'
                f'入住日期：{instance.check_in_date}\n'
                f'退房日期：{instance.check_out_date}',
                'system@example.com',
                [instance.guest.email],
                fail_silently=True,
            )


@receiver(post_save, sender=Booking)
def booking_saved(sender, instance, created, **kwargs):
    if created:
        # 發送新預訂通知給房東
        send_mail(
            '新預訂通知',
            f'您的房源 "{instance.rental_property.title}" 收到了新的預訂。\n'
            f'預訂編號：{instance.booking_number}\n'
            f'入住日期：{instance.check_in_date}\n'
            f'退房日期：{instance.check_out_date}\n'
            f'房客：{instance.guest.username}',
            'system@example.com',
            [instance.rental_property.owner.email],
            fail_silently=True,
        )
