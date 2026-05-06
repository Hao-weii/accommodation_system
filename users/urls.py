from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views
from .views import UserViewSet

app_name = 'users'

# 創建API路由
router = DefaultRouter()
router.register(r'api', UserViewSet)

urlpatterns = [
    # 網頁視圖
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='user_logout'),
    path('profile/', views.profile, name='user_profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('profile/change-password/', views.change_password, name='change_password'),
    path('register/', views.register, name='register'),
    path('guest/dashboard/', views.guest_dashboard, name='guest_dashboard'),
    path('host/dashboard/', views.host_dashboard, name='host_dashboard'),
    
    # API路由
    path('', include(router.urls)),
    
    # 驗證視圖
    path('verification/', views.verification_dashboard, name='verification_dashboard'),
    path('verify/email/send/', views.send_email_verification, name='send_email_verification'),
    path('verify/email/', views.verify_email, name='verify_email'),
    path('verify/phone/send/', views.send_phone_verification, name='send_phone_verification'),
    path('verify/phone/', views.verify_phone, name='verify_phone'),
    
    # 房東申請
    path('become-host/', views.apply_to_be_host, name='apply_to_be_host'),
    
    # 視角切換
    path('switch-view/<str:view_type>/', views.switch_view, name='switch_view'),
    
    # 頭像上傳
    path('upload-avatar/', views.upload_avatar, name='upload_avatar'),
]
