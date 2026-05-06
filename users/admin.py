from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'role_badge', 'verification_status',
                    'credit_score_display', 'created_at')
    list_filter = ('role', 'is_verified', 'is_staff', 'is_active')
    search_fields = ('username', 'email', 'phone', 'first_name', 'last_name')
    ordering = ('-created_at',)

    def role_badge(self, obj):
        colors = {
            'GUEST': '#28a745',  # 綠色
            'HOST': '#007bff',   # 藍色
            'ADMIN': '#dc3545'   # 紅色
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; '
            'border-radius: 3px;">{}</span>',
            colors.get(obj.role, '#6c757d'),
            obj.get_role_display()
        )
    role_badge.short_description = '角色'

    def verification_status(self, obj):
        if obj.is_verified:
            return format_html(
                '<span style="color: #28a745;"><strong>✓</strong> 已驗證</span>'
            )
        return format_html(
            '<span style="color: #dc3545;"><strong>✗</strong> 未驗證</span>'
        )
    verification_status.short_description = '驗證狀態'

    def credit_score_display(self, obj):
        color = '#28a745' if obj.credit_score >= 80 else '#dc3545'
        return format_html(
            '<span style="color: {};"><strong>{}</strong></span>',
            color, obj.credit_score
        )
    credit_score_display.short_description = '信用評分'

    fieldsets = (
        (None, {
            'fields': ('username', 'password'),
            'description': '用戶的基本登入資訊'
        }),
        ('個人資訊', {
            'fields': (
                'first_name', 'last_name', 'email',
                'phone', 'address', 'avatar'
            ),
            'description': '用戶的個人聯絡資訊'
        }),
        ('角色與驗證', {
            'fields': ('role', 'is_verified', 'credit_score'),
            'description': '用戶的角色設定和身份驗證狀態',
            'classes': ('wide',)
        }),
        ('第三方認證', {
            'fields': ('oauth_provider', 'oauth_uid'),
            'classes': ('collapse',),
            'description': '第三方登入相關資訊'
        }),
        ('權限設置', {
            'fields': ('is_active', 'is_staff', 'is_superuser',
                       'groups', 'user_permissions'),
            'classes': ('collapse',),
            'description': '用戶權限和群組設置'
        }),
        ('時間戳記', {
            'fields': ('last_login', 'date_joined', 'created_at', 'updated_at'),
            'classes': ('collapse',),
            'description': '帳號相關時間記錄'
        }),
    )

    readonly_fields = ('created_at', 'updated_at', 'last_login', 'date_joined')

    actions = ['verify_users', 'unverify_users', 'reset_credit_score']

    def verify_users(self, request, queryset):
        updated = queryset.update(is_verified=True)
        self.message_user(request, f'成功驗證 {updated} 位用戶')
    verify_users.short_description = '將選中用戶標記為已驗證'

    def unverify_users(self, request, queryset):
        updated = queryset.update(is_verified=False)
        self.message_user(request, f'已取消 {updated} 位用戶的驗證狀態')
    unverify_users.short_description = '將選中用戶標記為未驗證'

    def reset_credit_score(self, request, queryset):
        updated = queryset.update(credit_score=100)
        self.message_user(request, f'已重置 {updated} 位用戶的信用評分為 100')
    reset_credit_score.short_description = '重置選中用戶的信用評分'

    class Media:
        css = {
            'all': ('admin/css/custom_admin.css',)
        }
