from django.urls import path
from . import views
from rest_framework.routers import DefaultRouter

app_name = 'bookings'

router = DefaultRouter()
router.register(r'bookings', views.BookingViewSet)

urlpatterns = router.urls

# 預訂流程
urlpatterns.append(path('create/<int:property_pk>/', views.booking_create, name='booking_create'))
urlpatterns.append(path('<int:pk>/', views.booking_detail, name='booking_detail'))
urlpatterns.append(path('<int:pk>/confirm/', views.booking_confirm, name='booking_confirm'))
urlpatterns.append(path('<int:pk>/cancel/', views.booking_cancel, name='booking_cancel'))

# 入住和退房
urlpatterns.append(path('<int:pk>/check-in/', views.check_in, name='check_in'))
urlpatterns.append(path('<int:pk>/check-out/', views.check_out, name='check_out'))
urlpatterns.append(path('<int:pk>/extend/', views.extend_stay, name='extend_stay'))

# 房屋狀況記錄
urlpatterns.append(path('<int:pk>/condition/', views.house_condition, name='house_condition'))
urlpatterns.append(path('<int:pk>/condition/create/', views.create_condition_record,
                     name='create_condition_record'))
urlpatterns.append(path('condition/<int:record_pk>/', views.condition_record_detail,
                     name='condition_record_detail'))
urlpatterns.append(path('condition/<int:record_pk>/images/',
                     views.upload_condition_images, name='upload_condition_images'))

# 預訂列表
urlpatterns.append(path('', views.BookingList.as_view(), name='booking_list'))
urlpatterns.append(path('history/', views.booking_history, name='booking_history'))
urlpatterns.append(path('guest/', views.guest_bookings, name='guest_bookings'))
urlpatterns.append(path('host/', views.host_bookings, name='host_bookings'))
