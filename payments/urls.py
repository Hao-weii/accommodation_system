from django.urls import path
from . import views
from rest_framework.routers import DefaultRouter

app_name = 'payments'

router = DefaultRouter()
router.register(r'payments', views.PaymentViewSet)

urlpatterns = router.urls

# 支付流程
path('create/<int:booking_pk>/', views.create_payment, name='create_payment'),
# TODO: 實現支付詳情路由
# path('detail/<int:pk>/', views.payment_detail, name='payment_detail'),
# path('<int:pk>/', views.payment_detail, name='payment_detail'),
# path('<int:pk>/process/', views.process_payment, name='process_payment'),
# path('callback/<str:provider>/', views.payment_callback, name='payment_callback'),

# 退款流程
# path('<int:pk>/refund/', views.request_refund, name='request_refund'),
# path('<int:pk>/refund/process/', views.process_refund, name='process_refund'),

# 支付歷史
# path('history/', views.payment_history, name='payment_history'),
# path('transactions/', views.transaction_list, name='transaction_list'),

# 收據和發票
# path('<int:pk>/receipt/', views.generate_receipt, name='generate_receipt'),
# path('<int:pk>/invoice/', views.generate_invoice, name='generate_invoice'),
