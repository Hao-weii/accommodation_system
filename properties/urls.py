from django.urls import path
from . import views
from rest_framework.routers import DefaultRouter

app_name = 'properties'

router = DefaultRouter()
router.register(r'properties', views.PropertyViewSet)

urlpatterns = [
    path('list/', views.property_list, name='property_list'),
    path('create/', views.property_create, name='property_create'),
    path('host/', views.host_properties, name='host_properties'),
    path('search/', views.property_search, name='property_search'),
    path('<int:pk>/', views.property_detail, name='property_detail'),
    path('<int:pk>/edit/', views.property_edit, name='property_edit'),
    path('<int:pk>/delete/', views.property_delete, name='property_delete'),
    path('<int:pk>/images/', views.property_images, name='property_images'),
    path('<int:pk>/upload_images/', views.upload_images, name='upload_images'),
    path('image/<int:image_pk>/delete/', views.delete_image, name='delete_image'),
] + router.urls
