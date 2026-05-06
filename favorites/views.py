from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Favorite
from rest_framework import viewsets, filters, pagination
from .serializers import FavoriteSerializer
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.permissions import IsAuthenticated

# Create your views here.


@login_required
def guest_favorites(request):
    """显示用户的收藏列表"""
    favorites = Favorite.objects.filter(
        user=request.user).select_related('property')
    return render(request, 'favorites/guest_favorites.html', {'favorites': favorites})

class FavoriteViewSet(viewsets.ModelViewSet):
    queryset = Favorite.objects.all()
    serializer_class = FavoriteSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['user', 'property']
    search_fields = ['user__username', 'property__title']
    ordering_fields = ['created_at']
    ordering = ['-created_at']
    pagination_class = pagination.PageNumberPagination
    permission_classes = [IsAuthenticated]
    """
    list:
    取得收藏列表，可搜尋、排序、分頁。
    retrieve:
    取得單一收藏詳情。
    create:
    新增收藏（需登入）。
    update:
    更新收藏（需登入）。
    delete:
    刪除收藏（需登入）。
    """
