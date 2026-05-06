from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
import uuid


class User(AbstractUser):
    """自定義用戶模型，包含更多用戶相關資訊"""

    class Role(models.TextChoices):
        ADMIN = 'ADMIN', '系統管理員'
        HOST = 'HOST', '房東'
        GUEST = 'GUEST', '房客'

    # 基本資訊
    phone = models.CharField(max_length=20, blank=True,
                             null=True, verbose_name='電話號碼')
    address = models.TextField(blank=True, null=True, verbose_name='地址')
    bio = models.TextField(blank=True, null=True, verbose_name='個人簡介')
    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.GUEST,
        verbose_name='角色'
    )
    avatar = models.ImageField(
        upload_to='avatars/', default='avatars/@user_image.jpg', blank=True, verbose_name='頭像')

    # 信用相關
    credit_score = models.IntegerField(default=100, verbose_name='信用分數')
    is_verified = models.BooleanField(default=False, verbose_name='是否已驗證')
    
    # 驗證相關
    email_verified = models.BooleanField(default=False, verbose_name='郵箱已驗證')
    phone_verified = models.BooleanField(default=False, verbose_name='手機已驗證')
    email_verification_token = models.UUIDField(null=True, blank=True, verbose_name='郵箱驗證令牌')
    phone_verification_code = models.CharField(max_length=6, null=True, blank=True, verbose_name='手機驗證碼')
    verification_token_created_at = models.DateTimeField(null=True, blank=True, verbose_name='驗證令牌創建時間')

    # 第三方認證資訊
    oauth_provider = models.CharField(
        max_length=20, blank=True, null=True, verbose_name='第三方認證提供者')
    oauth_uid = models.CharField(
        max_length=100, blank=True, null=True, verbose_name='第三方認證ID')
    
    # API令牌
    api_token = models.UUIDField(default=uuid.uuid4, unique=True, verbose_name='API令牌', null=True, blank=True)
    api_token_expires_at = models.DateTimeField(null=True, blank=True, verbose_name='API令牌到期時間')

    # 成為房東申請
    host_application_status = models.CharField(
        max_length=20, 
        choices=[
            ('PENDING', '審核中'),
            ('APPROVED', '已批准'),
            ('REJECTED', '已拒絕'),
            ('NONE', '未申請')
        ],
        default='NONE',
        verbose_name='房東申請狀態'
    )
    host_application_date = models.DateTimeField(null=True, blank=True, verbose_name='房東申請日期')
    host_application_note = models.TextField(blank=True, null=True, verbose_name='房東申請附註')

    # 會話狀態 - 新增字段
    current_view = models.CharField(
        max_length=10,
        choices=[('host', '房東視角'), ('guest', '房客視角')],
        default='guest',
        verbose_name='當前視角'
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='創建時間')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新時間')

    class Meta:
        verbose_name = '用戶'
        verbose_name_plural = '用戶'

    def __str__(self):
        return self.username
    
    def generate_email_verification_token(self):
        """生成郵箱驗證令牌"""
        self.email_verification_token = uuid.uuid4()
        self.verification_token_created_at = timezone.now()
        self.save()
        return self.email_verification_token
    
    def generate_phone_verification_code(self):
        """生成手機驗證碼"""
        import random
        self.phone_verification_code = ''.join([str(random.randint(0, 9)) for _ in range(6)])
        self.verification_token_created_at = timezone.now()
        self.save()
        return self.phone_verification_code
    
    def generate_api_token(self, expires_in_days=30):
        """生成API令牌"""
        self.api_token = uuid.uuid4()
        self.api_token_expires_at = timezone.now() + timezone.timedelta(days=expires_in_days)
        self.save()
        return self.api_token
    
    def is_token_valid(self):
        """檢查API令牌是否有效"""
        if not self.api_token_expires_at:
            return False
        return timezone.now() < self.api_token_expires_at
        
    # 新增角色相關方法
    def is_host(self):
        """檢查用戶是否為房東"""
        return self.role == self.Role.HOST
        
    def is_guest(self):
        """檢查用戶是否為房客"""
        return self.role == self.Role.GUEST
        
    def can_become_host(self):
        """檢查用戶是否可以成為房東"""
        return self.email_verified and self.phone_verified
        
    def switch_to_host_view(self):
        """切換到房東視角"""
        if self.is_host():
            self.current_view = 'host'
            self.save(update_fields=['current_view'])
            return True
        return False
        
    def switch_to_guest_view(self):
        """切換到房客視角"""
        self.current_view = 'guest'
        self.save(update_fields=['current_view'])
        return True


class UserProfile(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(blank=True, null=True, verbose_name='個人簡介')
    location = models.CharField(
        max_length=100, blank=True, null=True, verbose_name='位置')
    preferred_language = models.CharField(
        max_length=10, 
        default='zh-tw',
        choices=[
            ('zh-tw', '繁體中文'),
            ('en', 'English'),
            ('ja', '日本語'),
        ],
        verbose_name='偏好語言'
    )
    preferred_currency = models.CharField(
        max_length=3,
        default='TWD',
        choices=[
            ('TWD', '新台幣'),
            ('USD', '美元'),
            ('JPY', '日元'),
        ],
        verbose_name='偏好幣別'
    )

    def __str__(self):
        return f'{self.user.username} 的個人資料'
