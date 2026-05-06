from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import redirect
from django.contrib.auth import update_session_auth_hash, login, authenticate, logout
from django.contrib.auth.forms import PasswordChangeForm, AuthenticationForm, UserCreationForm
from .forms import UserProfileForm, CustomUserCreationForm, ProfileEditForm
from .models import UserProfile
from django.conf import settings
from django.urls import reverse
from django.utils import timezone
import base64
import uuid
from django.core.files.base import ContentFile
from django.http import JsonResponse

# Create your views here.


@login_required
def profile(request):
    """顯示用戶個人資料"""
    context = {
        'user': request.user,
        'MEDIA_URL': settings.MEDIA_URL,
    }

    # 如果是房東，獲取其房源列表
    if request.user.role == 'HOST':
        from properties.models import Property
        context['properties'] = Property.objects.filter(owner=request.user)

    # 如果是租客，獲取其預訂列表
    elif request.user.role == 'GUEST':
        from bookings.models import Booking
        context['bookings'] = Booking.objects.filter(guest=request.user)

    return render(request, 'users/profile.html', context)


@login_required
def edit_profile(request):
    """編輯用戶個人資料"""
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, request.FILES, instance=request.user)
        
        # 檢查表單頭像更改標記
        avatar_changed = request.POST.get('avatar_changed') == '1'
        
        if form.is_valid():
            # 保存表單數據
            user = form.save(commit=False)
            
            # 如果頭像已經通過AJAX更新，無需再次處理頭像欄位
            if avatar_changed and not request.FILES.get('avatar'):
                # 頭像已經通過AJAX上傳，跳過頭像欄位處理
                pass
            
            user.save()
            messages.success(request, '個人資料已成功更新！')
            return redirect('users:user_profile')
        else:
            print("表單驗證失敗:", form.errors)
    else:
        form = ProfileEditForm(instance=request.user)

    return render(request, 'users/edit_profile.html', {'form': form})


@login_required
def change_password(request):
    """修改密碼"""
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, '密碼已成功更新')
            return redirect('users:user_profile')
        else:
            messages.error(request, '請修正以下錯誤')
    else:
        form = PasswordChangeForm(request.user)

    return render(request, 'users/change_password.html', {'form': form})


def login_view(request):
    """用戶登錄"""
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'歡迎回來，{username}！')
                return redirect('users:user_profile')
            else:
                form.add_error('password', '用戶名或密碼錯誤')
        else:
            messages.error(request, '請修正以下錯誤')
    else:
        form = AuthenticationForm()

    return render(request, 'users/login.html', {'form': form})


def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('users:login')
        else:
            print(form.errors)  # debug 印出所有表單錯誤
    else:
        form = CustomUserCreationForm()
    return render(request, 'users/register.html', {'form': form})


def guest_dashboard(request):
    # 視圖邏輯
    return render(request, 'users/guest_dashboard.html')


def logout_view(request):
    """用戶登出"""
    logout(request)
    messages.success(request, '您已成功登出')
    return redirect('users:login')


@login_required
def host_dashboard(request):
    # 檢查用戶是否為房東
    if request.user.role != 'HOST':
        messages.error(request, '只有房東才能訪問房東中心')
        return redirect('home')

    # 引入所需模型
    from properties.models import Property
    from bookings.models import Booking
    from reviews.models import Review
    from django.db.models import Avg, Sum, Count
    from django.utils import timezone
    import datetime

    # 獲取當前月份的起始和結束日期
    today = timezone.now().date()
    month_start = datetime.date(today.year, today.month, 1)
    if today.month == 12:
        month_end = datetime.date(today.year + 1, 1, 1) - \
            datetime.timedelta(days=1)
    else:
        month_end = datetime.date(
            today.year, today.month + 1, 1) - datetime.timedelta(days=1)

    # 獲取房東的房源
    properties = Property.objects.filter(owner=request.user)
    properties_count = properties.count()

    # 獲取活躍預訂
    active_bookings = Booking.objects.filter(
        rental_property__in=properties,
        status__in=['CONFIRMED', 'CHECKED_IN']
    )
    active_bookings_count = active_bookings.count()

    # 獲取最近預訂
    recent_bookings = Booking.objects.filter(
        rental_property__in=properties
    ).order_by('-created_at')[:5]

    # 計算平均評分
    avg_rating = Review.objects.filter(
        booking__rental_property__in=properties
    ).aggregate(Avg('rating'))['rating__avg'] or 0

    # 計算本月收入
    monthly_income = Booking.objects.filter(
        rental_property__in=properties,
        status__in=['CONFIRMED', 'CHECKED_IN', 'CHECKED_OUT'],
        created_at__range=[month_start, month_end]
    ).aggregate(Sum('total_price'))['total_price__sum'] or 0

    context = {
        'properties': properties,
        'properties_count': properties_count,
        'active_bookings_count': active_bookings_count,
        'recent_bookings': recent_bookings,
        'avg_rating': round(avg_rating, 1),
        'monthly_income': monthly_income
    }

    return render(request, 'users/host_dashboard.html', context)


@login_required
def verification_dashboard(request):
    """驗證儀表板視圖，顯示用戶的驗證狀態和申請房東選項"""
    context = {
        'user': request.user,
    }
    return render(request, 'users/verification_dashboard.html', context)


@login_required
def send_email_verification(request):
    """發送郵箱驗證郵件"""
    user = request.user
    if user.email_verified:
        messages.info(request, '您的郵箱已經驗證過了')
        return redirect('users:verification_dashboard')
    
    # 生成驗證令牌
    token = user.generate_email_verification_token()
    
    # 發送郵件（演示環境下僅打印到終端）
    verification_url = request.build_absolute_uri(
        reverse('users:verify_email') + f'?token={token}'
    )
    
    # 實際環境中應該使用郵件服務發送郵件
    print(f"[郵件發送] 驗證鏈接: {verification_url}")
    
    messages.success(request, '驗證郵件已發送，請檢查您的郵箱')
    return redirect('users:verification_dashboard')


@login_required
def send_phone_verification(request):
    """發送手機驗證碼"""
    user = request.user
    if user.phone_verified:
        messages.info(request, '您的手機號碼已經驗證過了')
        return redirect('users:verification_dashboard')
    
    if not user.phone:
        messages.error(request, '請先在個人資料中設置手機號碼')
        return redirect('users:edit_profile')
    
    # 生成驗證碼
    code = user.generate_phone_verification_code()
    
    # 實際環境中應該使用短信服務發送驗證碼
    print(f"[短信發送] 驗證碼: {code} 到手機號碼: {user.phone}")
    
    messages.success(request, '驗證碼已發送到您的手機')
    return redirect('users:verification_dashboard')


def verify_email(request):
    """驗證用戶郵箱"""
    token = request.GET.get('token')
    if not token:
        messages.error(request, '無效的驗證請求')
        return redirect('home')
    
    try:
        user = User.objects.get(email_verification_token=token)
        
        # 檢查令牌是否過期
        now = timezone.now()
        if user.verification_token_created_at:
            token_age = (now - user.verification_token_created_at).total_seconds()
            if token_age > 3600:  # 1小時過期
                messages.error(request, '驗證連結已過期，請重新發送')
                return redirect('users:verification_dashboard')
        
        user.email_verified = True
        user.email_verification_token = None
        
        # 如果手機也已驗證，則標記用戶為已驗證
        if user.phone_verified:
            user.is_verified = True
        
        user.save()
        
        if request.user.is_authenticated:
            messages.success(request, '您的電子郵件已成功驗證')
            return redirect('users:verification_dashboard')
        else:
            messages.success(request, '您的電子郵件已成功驗證，請登入')
            return redirect('users:login')
    
    except User.DoesNotExist:
        messages.error(request, '無效的驗證令牌')
        return redirect('home')


def verify_phone(request):
    """驗證用戶手機號碼"""
    if request.method == 'POST':
        code = request.POST.get('code')
        if not code:
            messages.error(request, '請輸入驗證碼')
            return redirect('users:verification_dashboard')
        
        user = request.user
        if user.phone_verification_code != code:
            messages.error(request, '驗證碼錯誤')
            return redirect('users:verification_dashboard')
        
        # 檢查驗證碼是否過期
        now = timezone.now()
        if user.verification_token_created_at:
            code_age = (now - user.verification_token_created_at).total_seconds()
            if code_age > 600:  # 10分鐘過期
                messages.error(request, '驗證碼已過期，請重新發送')
                return redirect('users:verification_dashboard')
        
        user.phone_verified = True
        user.phone_verification_code = None
        
        # 如果郵箱也已驗證，則標記用戶為已驗證
        if user.email_verified:
            user.is_verified = True
        
        user.save()
        
        messages.success(request, '您的手機號碼已成功驗證')
        return redirect('users:verification_dashboard')
    
    return render(request, 'users/verify_phone.html')


@login_required
def apply_to_be_host(request):
    """申請成為房東"""
    user = request.user
    
    # 檢查是否已經是房東
    if user.is_host():
        messages.info(request, '您已經是房東了')
        return redirect('users:host_dashboard')
    
    # 檢查是否已驗證郵箱和手機
    if not user.can_become_host():
        messages.warning(request, '您需要先驗證郵箱和手機號碼')
        return redirect('users:verification_dashboard')
    
    if request.method == 'POST':
        reason = request.POST.get('reason')
        experience = request.POST.get('experience')
        property_description = request.POST.get('property_description')
        
        # 更新用戶角色和申請狀態
        user.role = user.Role.HOST
        user.host_application_status = 'APPROVED'  # 自動批准
        user.host_application_date = timezone.now()
        user.host_application_note = f"申請理由: {reason}\n相關經驗: {experience}\n房源描述: {property_description}"
        user.save()
        
        # 自動切換到房東視角
        user.current_view = 'host'
        user.save(update_fields=['current_view'])
        
        messages.success(request, '恭喜！您已成功成為房東')
        return redirect('users:host_dashboard')
    
    return render(request, 'users/become_host.html')


@login_required
def switch_view(request, view_type):
    """切換用戶視角（房東/房客）"""
    user = request.user
    
    if view_type not in ['host', 'guest']:
        messages.error(request, '無效的視角類型')
        return redirect('home')
    
    if view_type == 'host' and not user.is_host():
        messages.error(request, '您不是房東，無法切換到房東視角')
        return redirect('home')
    
    user.current_view = view_type
    user.save(update_fields=['current_view'])
    
    if view_type == 'host':
        messages.info(request, '已切換到房東視角')
        return redirect('users:host_dashboard')
    else:
        messages.info(request, '已切換到房客視角')
        return redirect('users:guest_dashboard')


@login_required
def upload_avatar(request):
    """處理AJAX頭像上傳"""
    if request.method == 'POST' and request.FILES.get('avatar'):
        try:
            # 獲取上傳的頭像
            avatar = request.FILES['avatar']
            
            # 獲取濾鏡類型（如果有）
            filter_type = request.POST.get('filter', 'none')
            
            # 生成一個唯一檔名
            filename = f"{uuid.uuid4()}.jpg"
            
            # 將文件保存到用戶的avatar字段
            request.user.avatar.save(filename, avatar, save=True)
            
            # 儲存使用的濾鏡類型（可選功能，如果需要在資料庫中記錄）
            if hasattr(request.user, 'profile'):
                profile = request.user.profile
                profile.last_avatar_filter = filter_type
                profile.save()
            
            return JsonResponse({
                'success': True,
                'url': request.user.avatar.url,
                'filter': filter_type
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            })
    
    return JsonResponse({
        'success': False,
        'error': '無效的請求'
    })

# 添加 REST Framework 視圖集
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from oauth2_provider.contrib.rest_framework import TokenHasReadWriteScope
from django.utils import timezone
from django.contrib.auth import get_user_model
from .serializers import UserSerializer, UserLoginSerializer, PasswordChangeSerializer
from .serializers import EmailVerificationSerializer, PhoneVerificationSerializer
from .serializers import HostApplicationSerializer, TokenSerializer

User = get_user_model()

class UserViewSet(viewsets.ModelViewSet):
    """
    API 端點，允許用戶被查看或編輯。
    """
    queryset = User.objects.all()
    serializer_class = UserSerializer
    
    def get_permissions(self):
        """
        基於動作設置不同的權限。
        """
        if self.action in ['create', 'login', 'token']:
            permission_classes = [permissions.AllowAny]
        elif self.action in ['apply_to_be_host', 'switch_view']:
            permission_classes = [permissions.IsAuthenticated]
        elif self.action in ['update', 'partial_update', 'destroy']:
            permission_classes = [permissions.IsAuthenticated, TokenHasReadWriteScope]
        else:
            permission_classes = [permissions.IsAuthenticated]
        return [permission() for permission in permission_classes]
    
    def get_serializer_class(self):
        """
        基於動作使用不同的序列化器。
        """
        if self.action == 'login':
            return UserLoginSerializer
        elif self.action == 'change_password':
            return PasswordChangeSerializer
        elif self.action == 'verify_email':
            return EmailVerificationSerializer
        elif self.action == 'verify_phone':
            return PhoneVerificationSerializer
        elif self.action == 'apply_to_be_host':
            return HostApplicationSerializer
        elif self.action == 'token':
            return TokenSerializer
        return self.serializer_class
    
    def list(self, request, *args, **kwargs):
        """
        列出所有用戶（僅供管理員使用）
        """
        if not request.user.is_staff:
            return Response({
                'detail': '您沒有權限訪問此資源。'
            }, status=status.HTTP_403_FORBIDDEN)
        return super().list(request, *args, **kwargs)
    
    def retrieve(self, request, *args, **kwargs):
        """
        檢索特定用戶資訊
        """
        # 只允許用戶查看自己的信息或管理員查看任何用戶
        pk = kwargs.get('pk')
        if not (request.user.is_staff or str(request.user.pk) == pk):
            return Response({
                'detail': '您沒有權限訪問此資源。'
            }, status=status.HTTP_403_FORBIDDEN)
        return super().retrieve(request, *args, **kwargs)
    
    @action(detail=False, methods=['post'])
    def login(self, request):
        """
        用戶登入並獲取令牌
        """
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            username = serializer.validated_data['username']
            password = serializer.validated_data['password']
            
            try:
                user = User.objects.get(username=username)
                if not user.check_password(password):
                    raise User.DoesNotExist()
                
                # 生成或獲取令牌
                token, _ = Token.objects.get_or_create(user=user)
                
                return Response({
                    'token': token.key,
                    'user_id': user.pk,
                    'username': user.username,
                    'email': user.email,
                    'role': user.role,
                    'email_verified': user.email_verified,
                    'phone_verified': user.phone_verified
                })
            except User.DoesNotExist:
                return Response({
                    'detail': '無效的用戶名或密碼。'
                }, status=status.HTTP_401_UNAUTHORIZED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'])
    def token(self, request):
        """
        生成新的API令牌
        """
        if request.user.is_authenticated:
            api_token = request.user.generate_api_token()
            expiration_date = request.user.api_token_expires_at
            
            return Response({
                'token': api_token,
                'expires_at': expiration_date
            })
        
        return Response({
            'detail': '您需要先登入。'
        }, status=status.HTTP_401_UNAUTHORIZED)
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def change_password(self, request):
        """
        修改用戶密碼
        """
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            # 檢查舊密碼
            user = request.user
            if not user.check_password(serializer.validated_data['old_password']):
                return Response({
                    'detail': '舊密碼不正確。'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # 設置新密碼
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            
            return Response({
                'detail': '密碼修改成功。'
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'])
    def verify_email(self, request):
        """
        驗證用戶電子郵件
        """
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            token = serializer.validated_data['token']
            
            try:
                user = User.objects.get(email_verification_token=token)
                
                # 檢查令牌是否過期
                now = timezone.now()
                token_age = (now - user.verification_token_created_at).total_seconds()
                if token_age > 3600:  # 1小時過期
                    return Response({
                        'detail': '驗證令牌已過期，請重新發送。'
                    }, status=status.HTTP_400_BAD_REQUEST)
                
                user.email_verified = True
                user.email_verification_token = None
                user.save()
                
                # 如果同時手機也已驗證，標記用戶為已驗證
                if user.phone_verified:
                    user.is_verified = True
                    user.save()
                
                return Response({
                    'detail': '電子郵件驗證成功。',
                    'email_verified': True,
                    'is_verified': user.is_verified
                })
            except User.DoesNotExist:
                return Response({
                    'detail': '無效的驗證令牌。'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'])
    def verify_phone(self, request):
        """
        驗證用戶手機號碼
        """
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            code = serializer.validated_data['code']
            
            try:
                user = User.objects.get(phone_verification_code=code)
                
                # 檢查驗證碼是否過期
                now = timezone.now()
                code_age = (now - user.verification_token_created_at).total_seconds()
                if code_age > 600:  # 10分鐘過期
                    return Response({
                        'detail': '驗證碼已過期，請重新發送。'
                    }, status=status.HTTP_400_BAD_REQUEST)
                
                user.phone_verified = True
                user.phone_verification_code = None
                user.save()
                
                # 如果同時郵箱也已驗證，標記用戶為已驗證
                if user.email_verified:
                    user.is_verified = True
                    user.save()
                
                return Response({
                    'detail': '手機號碼驗證成功。',
                    'phone_verified': True,
                    'is_verified': user.is_verified
                })
            except User.DoesNotExist:
                return Response({
                    'detail': '無效的驗證碼。'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'])
    def apply_to_be_host(self, request):
        """
        申請成為房東
        """
        user = request.user
        
        # 檢查是否已經是房東
        if user.is_host():
            return Response({
                'detail': '您已經是房東了。'
            })
        
        # 檢查是否已驗證郵箱和手機
        if not user.can_become_host():
            return Response({
                'detail': '您需要先驗證郵箱和手機號碼。'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # 更新用戶角色和申請狀態
        user.role = User.Role.HOST
        user.host_application_status = 'APPROVED'  # 自動批准
        user.host_application_date = timezone.now()
        
        # 如果有附註，保存申請原因
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user.host_application_note = serializer.validated_data.get('reason', '')
        
        user.save()
        
        # 自動切換到房東視角
        user.current_view = 'host'
        user.save(update_fields=['current_view'])
        
        return Response({
            'detail': '恭喜！您已成功成為房東。',
            'role': user.role,
            'current_view': user.current_view
        })
    
    @action(detail=False, methods=['post'])
    def switch_view(self, request):
        """
        切換用戶視角（房東/房客）
        """
        user = request.user
        view_type = request.data.get('view_type')
        
        if view_type not in ['host', 'guest']:
            return Response({
                'detail': '無效的視角類型。'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if view_type == 'host' and not user.is_host():
            return Response({
                'detail': '您不是房東，無法切換到房東視角。'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        user.current_view = view_type
        user.save(update_fields=['current_view'])
        
        return Response({
            'detail': f'已切換到{view_type}視角。',
            'current_view': user.current_view
        })

    @action(detail=False, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def upload_avatar(self, request):
        """
        API端點：上傳和處理用戶頭像
        """
        if 'avatar' not in request.FILES:
            return Response({
                'detail': '沒有上傳頭像文件'
            }, status=status.HTTP_400_BAD_REQUEST)
            
        try:
            # 獲取上傳的頭像
            avatar = request.FILES['avatar']
            
            # 獲取濾鏡類型（如果有）
            filter_type = request.data.get('filter', 'none')
            
            # 生成一個唯一檔名
            filename = f"{uuid.uuid4()}.jpg"
            
            # 將文件保存到用戶的avatar字段
            request.user.avatar.save(filename, avatar, save=True)
            
            # 儲存使用的濾鏡類型（可選功能，如果需要在資料庫中記錄）
            if hasattr(request.user, 'profile'):
                profile = request.user.profile
                profile.last_avatar_filter = filter_type
                profile.save()
            
            return Response({
                'success': True,
                'detail': '頭像已成功更新',
                'url': request.user.avatar.url,
                'filter': filter_type
            })
        except Exception as e:
            return Response({
                'success': False,
                'detail': f'上傳過程中發生錯誤：{str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
