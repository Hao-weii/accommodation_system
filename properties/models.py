from django.db import models
from django.conf import settings


class Property(models.Model):
    """房源模型，包含房源基本資訊"""

    class PropertyType(models.TextChoices):
        APARTMENT = 'APARTMENT', '公寓'
        HOUSE = 'HOUSE', '獨棟房屋'
        ROOM = 'ROOM', '單間'
        OTHER = 'OTHER', '其他'

    class RentalType(models.TextChoices):
        SHORT_TERM = 'SHORT_TERM', '短期出租'
        LONG_TERM = 'LONG_TERM', '長期出租'

    class Status(models.TextChoices):
        AVAILABLE = 'AVAILABLE', '可租用'
        RENTED = 'RENTED', '已出租'
        MAINTENANCE = 'MAINTENANCE', '維修中'
        UNAVAILABLE = 'UNAVAILABLE', '不可用'

    # 外鍵關聯
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='owned_properties',
        verbose_name='房東'
    )

    # 基本資訊
    title = models.CharField(max_length=200, verbose_name='標題')
    description = models.TextField(verbose_name='描述')
    address = models.TextField(verbose_name='地址')
    city = models.CharField(max_length=100, verbose_name='城市')
    district = models.CharField(max_length=100, verbose_name='區域')

    # 特性
    property_type = models.CharField(
        max_length=20,
        choices=PropertyType.choices,
        default=PropertyType.APARTMENT,
        verbose_name='房源類型'
    )
    rental_type = models.CharField(
        max_length=20,
        choices=RentalType.choices,
        default=RentalType.SHORT_TERM,
        verbose_name='出租類型'
    )
    price_per_day = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name='每日價格'
    )
    price_per_month = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name='每月價格'
    )
    bedrooms = models.PositiveIntegerField(default=1, verbose_name='臥室數')
    bathrooms = models.PositiveIntegerField(default=1, verbose_name='衛浴數')
    capacity = models.PositiveIntegerField(default=1, verbose_name='可容納人數')
    size = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name='面積（平方公尺）'
    )
    max_guests = models.PositiveIntegerField(default=1, verbose_name='最大入住人數')
    base_guests = models.PositiveIntegerField(default=1, verbose_name='基礎入住人數')
    price_per_extra_guest = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name='額外客人每晚價格'
    )

    # 設備與設施
    has_wifi = models.BooleanField(default=False, verbose_name='有WiFi')
    has_kitchen = models.BooleanField(default=False, verbose_name='有廚房')
    has_air_conditioning = models.BooleanField(
        default=False, verbose_name='有空調')
    has_heating = models.BooleanField(default=False, verbose_name='有暖氣')
    has_tv = models.BooleanField(default=False, verbose_name='有電視')
    has_parking = models.BooleanField(default=False, verbose_name='有停車位')
    has_elevator = models.BooleanField(default=False, verbose_name='有電梯')
    amenities = models.ManyToManyField(
        'Amenity', related_name='properties', blank=True, verbose_name='其他設施')

    # 狀態
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.AVAILABLE,
        verbose_name='狀態',
        db_index=True
    )

    # 時間戳記
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='創建時間', db_index=True)
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新時間')

    class Meta:
        db_table = 'properties_property'
        verbose_name = '房源'
        verbose_name_plural = '房源'
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def get_property_type_display_custom(self):
        """自定義方法獲取房源類型的顯示名稱"""
        return dict(self.PropertyType.choices).get(self.property_type, '')


class PropertyImage(models.Model):
    """房源照片模型"""

    property = models.ForeignKey(
        Property,
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name='房源'
    )
    image = models.ImageField(upload_to='property_images/', verbose_name='照片')
    caption = models.CharField(
        max_length=200, blank=True, null=True, verbose_name='標題說明')
    is_primary = models.BooleanField(default=False, verbose_name='是否為主要照片')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='上傳時間')

    class Meta:
        db_table = 'properties_propertyimage'
        verbose_name = '房源照片'
        verbose_name_plural = '房源照片'
        ordering = ['-is_primary', '-created_at']

    def __str__(self):
        return f"{self.property.title} - {self.caption if self.caption else '照片'}"


class Amenity(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='設施名稱')

    class Meta:
        db_table = 'amenity'
        verbose_name = '設施'
        verbose_name_plural = '設施'

    def __str__(self):
        return self.name
