from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


class Review(models.Model):
    """評價模型，用於記錄交易評價"""

    class ReviewType(models.TextChoices):
        GUEST_TO_HOST = 'GUEST_TO_HOST', '房客評價房東'
        HOST_TO_GUEST = 'HOST_TO_GUEST', '房東評價房客'

    class ReviewStatus(models.TextChoices):
        PENDING = 'PENDING', '待審核'
        APPROVED = 'APPROVED', '已通過'
        REJECTED = 'REJECTED', '已拒絕'
        HIDDEN = 'HIDDEN', '已隱藏'
        FEATURED = 'FEATURED', '精選評價'

    booking = models.ForeignKey(
        'bookings.Booking',  # 使用字符串引用避免循環導入
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name='預訂'
    )
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='given_reviews',
        verbose_name='評價者'
    )
    reviewee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='received_reviews',
        verbose_name='被評價者'
    )
    review_type = models.CharField(
        max_length=15,
        choices=ReviewType.choices,
        verbose_name='評價類型'
    )
    status = models.CharField(
        max_length=10,
        choices=ReviewStatus.choices,
        default=ReviewStatus.PENDING,
        verbose_name='評價狀態'
    )
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name='評分（1-5）'
    )
    comment = models.TextField(verbose_name='評價內容')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='創建時間')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新時間')
    admin_notes = models.TextField(blank=True, null=True, verbose_name='管理員備註')

    # 針對特定方面的評分（可選）
    cleanliness_rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        blank=True,
        null=True,
        verbose_name='清潔度評分'
    )
    communication_rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        blank=True,
        null=True,
        verbose_name='溝通評分'
    )
    value_rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        blank=True,
        null=True,
        verbose_name='性價比評分'
    )
    accuracy_rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        blank=True,
        null=True,
        verbose_name='準確度評分'
    )

    class Meta:
        verbose_name = '評價'
        verbose_name_plural = '評價'
        ordering = ['-created_at']
        # 確保每個預訂只有一個相同類型的評價
        constraints = [
            models.UniqueConstraint(
                fields=['booking', 'review_type'],
                name='unique_review_per_booking_type'
            )
        ]

    def __str__(self):
        return f"{self.reviewer.username} → {self.reviewee.username} ({self.rating}星)"

    def get_average_detailed_rating(self):
        """計算詳細評分的平均值"""
        ratings = [
            self.cleanliness_rating,
            self.communication_rating,
            self.value_rating,
            self.accuracy_rating
        ]
        valid_ratings = [r for r in ratings if r is not None]
        if not valid_ratings:
            return None
        return sum(valid_ratings) / len(valid_ratings)

    def approve(self, admin_notes=None):
        """審核通過評價"""
        self.status = self.ReviewStatus.APPROVED
        if admin_notes:
            self.admin_notes = admin_notes
        self.save()

    def reject(self, admin_notes=None):
        """拒絕評價"""
        self.status = self.ReviewStatus.REJECTED
        if admin_notes:
            self.admin_notes = admin_notes
        self.save()

    def hide(self, admin_notes=None):
        """隱藏評價"""
        self.status = self.ReviewStatus.HIDDEN
        if admin_notes:
            self.admin_notes = admin_notes
        self.save()

    def feature(self, admin_notes=None):
        """設置為精選評價"""
        self.status = self.ReviewStatus.FEATURED
        if admin_notes:
            self.admin_notes = admin_notes
        self.save()


class ReviewReply(models.Model):
    """評論回覆模型"""
    review = models.ForeignKey(
        Review,
        on_delete=models.CASCADE,
        related_name='replies',
        verbose_name='評論'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='review_replies',
        verbose_name='回覆者'
    )
    content = models.TextField(verbose_name='回覆內容')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='創建時間')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新時間')

    class Meta:
        verbose_name = '評論回覆'
        verbose_name_plural = '評論回覆'
        ordering = ['created_at']

    def __str__(self):
        return f"{self.user.username}對評論#{self.review.id}的回覆"
