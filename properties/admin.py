from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Count, Avg
from django.http import HttpResponse
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
import csv
from .models import Property, PropertyImage

# 自定義價格範圍過濾器


class PriceRangeFilter(admin.SimpleListFilter):
    title = '價格範圍'
    parameter_name = 'price_range'

    def lookups(self, request, model_admin):
        return (
            ('low', '經濟型 (< NT$1000/天)'),
            ('mid', '標準型 (NT$1000-3000/天)'),
            ('high', '豪華型 (> NT$3000/天)'),
        )

    def queryset(self, request, queryset):
        if self.value() == 'low':
            return queryset.filter(price_per_day__lt=1000)
        if self.value() == 'mid':
            return queryset.filter(price_per_day__gte=1000, price_per_day__lte=3000)
        if self.value() == 'high':
            return queryset.filter(price_per_day__gt=3000)


class PropertyImageInline(admin.TabularInline):
    model = PropertyImage
    extra = 1
    fields = ['image', 'caption', 'is_primary', 'image_preview']
    readonly_fields = ['image_preview']

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-height: 100px; max-width: 200px;"/>',
                obj.image.url
            )
        return "無圖片"
    image_preview.short_description = '圖片預覽'


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ('title', 'owner_info', 'property_info', 'price_info',
                    'status_badge', 'booking_count', 'created_at')
    list_filter = [
        PriceRangeFilter,
        'status', 'property_type', 'rental_type', 'city',
        'has_wifi', 'has_parking', 'has_air_conditioning'
    ]
    search_fields = ['title', 'description', 'address', 'city', 'district',
                     'owner__username', 'owner__email']
    readonly_fields = ('created_at', 'updated_at', 'booking_count')

    def owner_info(self, obj):
        return format_html(
            '<span style="color: #007bff;">{}</span><br/>'
            '<small style="color: #6c757d;">{}</small>',
            obj.owner.username,
            obj.owner.email
        )
    owner_info.short_description = '房東資訊'

    def property_info(self, obj):
        return format_html(
            '<strong>{}</strong><br/>'
            '<small style="color: #6c757d;">{}, {}</small>',
            obj.get_property_type_display(),
            obj.city,
            obj.district
        )
    property_info.short_description = '房源資訊'

    def price_info(self, obj):
        if obj.rental_type == 'SHORT_TERM':
            return format_html(
                '<span style="color: #28a745;">NT$ {}/天</span>',
                obj.price_per_day
            )
        return format_html(
            '<span style="color: #28a745;">NT$ {}/月</span>',
            obj.price_per_month
        )
    price_info.short_description = '價格'

    def status_badge(self, obj):
        colors = {
            'AVAILABLE': '#28a745',
            'RENTED': '#ffc107',
            'MAINTENANCE': '#dc3545',
            'UNAVAILABLE': '#6c757d'
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; '
            'border-radius: 3px;">{}</span>',
            colors.get(obj.status, '#6c757d'),
            obj.get_status_display()
        )
    status_badge.short_description = '狀態'

    def booking_count(self, obj):
        count = obj.bookings.count()
        return format_html(
            '<span style="color: {}">{}</span>',
            '#28a745' if count > 0 else '#6c757d',
            count
        )
    booking_count.short_description = '預訂數'

    fieldsets = (
        ('基本資訊', {
            'fields': (
                ('owner', 'title'),
                'description',
                ('address', 'city', 'district')
            ),
            'description': '房源的基本資訊和位置'
        }),
        ('房源特性', {
            'fields': (
                ('property_type', 'rental_type'),
                ('price_per_day', 'price_per_month'),
                ('bedrooms', 'bathrooms', 'capacity', 'size'),
                ('max_guests', 'base_guests', 'price_per_extra_guest')
            ),
            'description': '房源的類型、價格和容量資訊'
        }),
        ('設備與設施', {
            'fields': (
                ('has_wifi', 'has_kitchen', 'has_air_conditioning'),
                ('has_heating', 'has_tv', 'has_parking'),
                ('has_elevator', 'amenities')
            ),
            'classes': ('collapse',),
            'description': '房源提供的設備和設施'
        }),
        ('狀態與統計', {
            'fields': ('status', 'booking_count'),
            'description': '房源當前狀態和預訂統計'
        }),
        ('時間戳記', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
            'description': '創建和更新時間'
        }),
    )

    inlines = [PropertyImageInline]

    actions = ['make_available', 'make_unavailable',
               'make_maintenance', 'export_as_csv']

    def make_available(self, request, queryset):
        updated = queryset.update(status='AVAILABLE')
        self.message_user(request, f'已將 {updated} 個房源標記為可租用')
    make_available.short_description = '將選中房源標記為可租用'

    def make_unavailable(self, request, queryset):
        updated = queryset.update(status='UNAVAILABLE')
        self.message_user(request, f'已將 {updated} 個房源標記為不可用')
    make_unavailable.short_description = '將選中房源標記為不可用'

    def make_maintenance(self, request, queryset):
        updated = queryset.update(status='MAINTENANCE')
        self.message_user(request, f'已將 {updated} 個房源標記為維修中')
    make_maintenance.short_description = '將選中房源標記為維修中'

    def export_as_csv(self, request, queryset):
        meta = self.model._meta
        field_names = [field.name for field in meta.fields]

        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename=房源清單.csv'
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
    export_as_csv.short_description = '導出選中房源為 CSV'

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        queryset = queryset.annotate(
            booking_count=Count('bookings')
        )
        return queryset

    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}
        queryset = self.get_queryset(request)
        stats = {
            'total_properties': queryset.count(),
            'available_properties': queryset.filter(status='AVAILABLE').count(),
            'avg_price_per_day': queryset.filter(rental_type='SHORT_TERM').aggregate(Avg('price_per_day'))['price_per_day__avg'],
            'avg_price_per_month': queryset.filter(rental_type='LONG_TERM').aggregate(Avg('price_per_month'))['price_per_month__avg'],
        }
        extra_context['stats'] = stats
        return super().changelist_view(request, extra_context=extra_context)

    class Media:
        css = {
            'all': ('admin/css/custom_admin.css',)
        }


@admin.register(PropertyImage)
class PropertyImageAdmin(admin.ModelAdmin):
    list_display = ('image_preview', 'property_link', 'caption',
                    'is_primary', 'created_at')
    list_filter = ('is_primary', 'created_at')
    search_fields = ('property__title', 'caption')
    readonly_fields = ('created_at', 'image_preview')

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-height: 50px;"/>',
                obj.image.url
            )
        return "無圖片"
    image_preview.short_description = '圖片'

    def property_link(self, obj):
        return format_html(
            '<a href="{}">{}</a>',
            f'/admin/properties/property/{obj.property.id}/change/',
            obj.property.title
        )
    property_link.short_description = '所屬房源'

    actions = ['make_primary', 'make_not_primary']

    def make_primary(self, request, queryset):
        # 先將所有圖片設為非主要
        for obj in queryset:
            PropertyImage.objects.filter(
                property=obj.property).update(is_primary=False)
        # 將選中的第一張圖片設為主要
        if queryset.exists():
            queryset.first().is_primary = True
            queryset.first().save()
        self.message_user(request, '已更新主要圖片設定')
    make_primary.short_description = '設為主要圖片'

    def make_not_primary(self, request, queryset):
        updated = queryset.update(is_primary=False)
        self.message_user(request, f'已將 {updated} 張圖片設為非主要圖片')
    make_not_primary.short_description = '取消主要圖片設定'

# 添加信號接收器


@receiver(post_save, sender=Property)
def property_saved(sender, instance, created, **kwargs):
    if created:
        # 發送郵件通知管理員
        send_mail(
            '新房源上架通知',
            f'新房源 "{instance.title}" 已創建，請審核。\n'
            f'位置：{instance.city} {instance.district}\n'
            f'房東：{instance.owner.username}',
            'system@example.com',
            ['admin@example.com'],
            fail_silently=True,
        )
    elif instance.status == 'MAINTENANCE':
        # 發送維護通知
        send_mail(
            '房源進入維護狀態',
            f'房源 "{instance.title}" 已進入維護狀態。\n'
            f'請相關人員注意處理。',
            'system@example.com',
            ['maintenance@example.com'],
            fail_silently=True,
        )
