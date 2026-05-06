"""
URL configuration for accommodation_system project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.http import HttpResponse
from django.shortcuts import render
from users import views as user_views
from properties.models import Property
from reviews.models import Review
from django.db.models import Avg, Count, OuterRef, Subquery
from rest_framework import permissions
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView


def home(request):
    approved_guest_reviews = Review.objects.filter(
        booking__rental_property=OuterRef('pk'),
        review_type=Review.ReviewType.GUEST_TO_HOST,
        status=Review.ReviewStatus.APPROVED,
    )
    avg_rating_sq = approved_guest_reviews.values(
        'booking__rental_property'
    ).annotate(avg=Avg('rating')).values('avg')
    num_reviews_sq = approved_guest_reviews.values(
        'booking__rental_property'
    ).annotate(c=Count('id')).values('c')

    popular_properties_annotated = Property.objects.filter(
        status='AVAILABLE'
    ).annotate(
        avg_rating=Subquery(avg_rating_sq),
        num_reviews=Subquery(num_reviews_sq),
    ).prefetch_related(
        'images'
    ).order_by('-created_at')[:8]

    return render(request, 'home.html', {
        'popular_properties': popular_properties_annotated
    })


# 自定義管理界面標題
admin.site.site_header = settings.ADMIN_SITE_HEADER
admin.site.site_title = settings.ADMIN_SITE_TITLE
admin.site.index_title = settings.ADMIN_INDEX_TITLE

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Home
    path('', home, name='home'),
    
    # API 自有的
    path('api/users/', include(('users.urls', 'users'), namespace='api_users')),
    path('users/', include(('users.urls', 'users'), namespace='web_users')),
    path("api/properties/", include("properties.urls")),
    path("api/bookings/", include("bookings.urls")),
    path("api/reviews/", include("reviews.urls")),
    path("api/payments/", include("payments.urls")),
    path("api/favorites/", include("favorites.urls")),
    
    # OAuth
    path('api/oauth/', include('oauth2_provider.urls', namespace='oauth2_provider')),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
]

# 添加媒體文件的 URL 配置
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,
                          document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL,
                          document_root=settings.STATIC_ROOT)
