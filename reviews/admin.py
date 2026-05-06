from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Avg, Count, Q
from django.contrib.admin import SimpleListFilter
from .models import Review


class ReviewStatusFilter(SimpleListFilter):
    title = '評價狀態'
    parameter_name = 'status'

    def lookups(self, request, model_admin):
        return Review.ReviewStatus.choices

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(status=self.value())
        return queryset


class RatingFilter(SimpleListFilter):
    title = '評分'
    parameter_name = 'rating'

    def lookups(self, request, model_admin):
        return [
            ('5', '5星'),
            ('4', '4星'),
            ('3', '3星'),
            ('2', '2星'),
            ('1', '1星'),
        ]

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(rating=self.value())
        return queryset


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('id', 'booking_info', 'reviewer_info', 'reviewee_info',
                    'review_type_display', 'rating_stars', 'status_display',
                    'detailed_ratings', 'created_at')
    list_filter = (ReviewStatusFilter, RatingFilter,
                   'review_type', 'created_at')
    search_fields = ('reviewer__username', 'reviewee__username', 'comment',
                     'booking__property__title', 'admin_notes')
    readonly_fields = ('created_at', 'updated_at', 'average_rating')

    fieldsets = (
        ('關聯資訊', {
            'fields': ('booking', 'reviewer', 'reviewee', 'review_type'),
            'classes': ('wide',)
        }),
        ('評價內容', {
            'fields': ('rating', 'comment'),
            'classes': ('wide',)
        }),
        ('詳細評分', {
            'fields': (
                'cleanliness_rating', 'communication_rating',
                'value_rating', 'accuracy_rating', 'average_rating'
            ),
            'classes': ('wide',),
            'description': '各項評分範圍為1-5星，可選填'
        }),
        ('管理資訊', {
            'fields': ('status', 'admin_notes'),
            'classes': ('wide',),
            'description': '評價狀態和管理員備註'
        }),
        ('時間資訊', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    actions = ['approve_reviews', 'reject_reviews',
               'hide_reviews', 'feature_reviews']

    def booking_info(self, obj):
        return format_html(
            '<span style="color: #666;">{}</span><br>'
            '<small>預訂日期: {}</small>',
            obj.booking.property.title,
            obj.booking.booking_date.strftime('%Y-%m-%d %H:%M')
        )
    booking_info.short_description = '預訂資訊'

    def reviewer_info(self, obj):
        return format_html(
            '<div style="min-width: 100px;">'
            '<strong>{}</strong><br>'
            '<small style="color: #666;">{}</small>'
            '</div>',
            obj.reviewer.username,
            '房客' if obj.review_type == 'GUEST_TO_HOST' else '房東'
        )
    reviewer_info.short_description = '評價者'

    def reviewee_info(self, obj):
        return format_html(
            '<div style="min-width: 100px;">'
            '<strong>{}</strong><br>'
            '<small style="color: #666;">{}</small>'
            '</div>',
            obj.reviewee.username,
            '房東' if obj.review_type == 'GUEST_TO_HOST' else '房客'
        )
    reviewee_info.short_description = '被評價者'

    def review_type_display(self, obj):
        if obj.review_type == 'GUEST_TO_HOST':
            color = '#4CAF50'
            text = '房客評價房東'
        else:
            color = '#2196F3'
            text = '房東評價房客'
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color, text
        )
    review_type_display.short_description = '評價類型'

    def status_display(self, obj):
        status_colors = {
            'PENDING': '#FFA500',  # 橙色
            'APPROVED': '#4CAF50',  # 綠色
            'REJECTED': '#F44336',  # 紅色
            'HIDDEN': '#9E9E9E',    # 灰色
            'FEATURED': '#FFD700'   # 金色
        }
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            status_colors.get(obj.status, '#000000'),
            obj.get_status_display()
        )
    status_display.short_description = '狀態'

    def rating_stars(self, obj):
        stars = '★' * obj.rating + '☆' * (5 - obj.rating)
        color = '#FFD700' if obj.rating >= 4 else '#FFA500' if obj.rating >= 3 else '#FF4500'
        return format_html(
            '<span style="color: {}; font-size: 1.2em;">{}</span>',
            color, stars
        )
    rating_stars.short_description = '評分'

    def detailed_ratings(self, obj):
        ratings = []
        if obj.cleanliness_rating:
            ratings.append(f'清潔: {obj.cleanliness_rating}')
        if obj.communication_rating:
            ratings.append(f'溝通: {obj.communication_rating}')
        if obj.value_rating:
            ratings.append(f'性價比: {obj.value_rating}')
        if obj.accuracy_rating:
            ratings.append(f'準確度: {obj.accuracy_rating}')

        if not ratings:
            return '-'

        return format_html('<br>'.join(ratings))
    detailed_ratings.short_description = '詳細評分'

    def average_rating(self, obj):
        avg = obj.get_average_detailed_rating()
        if avg is None:
            return '-'
        return f'{avg:.1f}'
    average_rating.short_description = '平均詳細評分'

    def approve_reviews(self, request, queryset):
        for review in queryset:
            review.approve()
        self.message_user(request, f'已通過 {queryset.count()} 條評價')
    approve_reviews.short_description = '審核通過選中的評價'

    def reject_reviews(self, request, queryset):
        for review in queryset:
            review.reject()
        self.message_user(request, f'已拒絕 {queryset.count()} 條評價')
    reject_reviews.short_description = '拒絕選中的評價'

    def hide_reviews(self, request, queryset):
        for review in queryset:
            review.hide()
        self.message_user(request, f'已隱藏 {queryset.count()} 條評價')
    hide_reviews.short_description = '隱藏選中的評價'

    def feature_reviews(self, request, queryset):
        for review in queryset:
            review.feature()
        self.message_user(request, f'已將 {queryset.count()} 條評價設為精選')
    feature_reviews.short_description = '設為精選評價'

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('booking', 'reviewer', 'reviewee', 'booking__rental_property')

    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}

        # 統計各狀態的評價數量
        status_stats = Review.objects.values('status').annotate(
            count=Count('id')
        ).order_by('status')

        # 計算平均評分
        avg_rating = Review.objects.aggregate(
            avg_rating=Avg('rating')
        )['avg_rating'] or 0

        # 計算詳細評分的平均值
        avg_detailed_ratings = {
            'cleanliness': Review.objects.exclude(cleanliness_rating=None).aggregate(
                avg=Avg('cleanliness_rating')
            )['avg'] or 0,
            'communication': Review.objects.exclude(communication_rating=None).aggregate(
                avg=Avg('communication_rating')
            )['avg'] or 0,
            'value': Review.objects.exclude(value_rating=None).aggregate(
                avg=Avg('value_rating')
            )['avg'] or 0,
            'accuracy': Review.objects.exclude(accuracy_rating=None).aggregate(
                avg=Avg('accuracy_rating')
            )['avg'] or 0,
        }

        extra_context.update({
            'status_stats': status_stats,
            'avg_rating': round(avg_rating, 1),
            'avg_detailed_ratings': avg_detailed_ratings,
        })

        return super().changelist_view(request, extra_context=extra_context)

    class Media:
        css = {
            'all': ('admin/css/custom_admin.css',)
        }
