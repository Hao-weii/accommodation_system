from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import FavoriteViewSet, guest_favorites

app_name = 'favorites'

router = DefaultRouter()
router.register(r'favorites', FavoriteViewSet)

urlpatterns = [
    path('guest/', guest_favorites, name='guest_favorites'),
] + router.urls
