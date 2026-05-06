from django.urls import path
from . import views
from rest_framework.routers import DefaultRouter

app_name = 'reviews'

router = DefaultRouter()
router.register(r'reviews', views.ReviewViewSet)

urlpatterns = router.urls

# 評價管理
urlpatterns.append(path('create/<int:booking_pk>/', views.create_review, name='create_review'))
urlpatterns.append(path('<int:pk>/', views.review_detail, name='review_detail'))
urlpatterns.append(path('<int:pk>/edit/', views.edit_review, name='edit_review'))
urlpatterns.append(path('<int:pk>/delete/', views.delete_review, name='delete_review'))

# 評價列表
urlpatterns.append(path('property/<int:property_pk>/',
         views.property_reviews, name='property_reviews'))
urlpatterns.append(path('user/<int:user_pk>/', views.user_reviews, name='user_reviews'))
urlpatterns.append(path('my/received/', views.my_received_reviews, name='my_received_reviews'))
urlpatterns.append(path('my/given/', views.my_given_reviews, name='my_given_reviews'))

# 評價回覆
urlpatterns.append(path('<int:pk>/reply/', views.reply_to_review, name='reply_to_review'))
urlpatterns.append(path('reply/<int:pk>/edit/', views.edit_reply, name='edit_reply'))
urlpatterns.append(path('reply/<int:pk>/delete/', views.delete_reply, name='delete_reply'))
