from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from .models import User, UserProfile

User = get_user_model()


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['bio', 'location']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4}),
        }


class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2', 'role']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 只允許房東與房客註冊
        allowed_roles = [User.Role.HOST, User.Role.GUEST]
        self.fields['role'].choices = [
            (k, v) for k, v in self.fields['role'].choices if k in allowed_roles
        ]

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.is_active = True  # 註冊後預設啟用
        if commit:
            user.save()
        return user

    def clean_role(self):
        role = self.cleaned_data['role']
        allowed_roles = [User.Role.HOST, User.Role.GUEST]
        if role not in allowed_roles:
            raise forms.ValidationError("只能選擇房東或房客")
        return role


class ProfileEditForm(forms.ModelForm):
    """用戶個人資料編輯表單，包含頭像裁剪功能"""
    
    # 新增兩個隱藏欄位，用於標記頭像狀態
    avatar_changed = forms.CharField(widget=forms.HiddenInput(), required=False, initial='0')
    filter_applied = forms.CharField(widget=forms.HiddenInput(), required=False, initial='none')
    
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'phone', 'address', 'avatar']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'avatar': forms.HiddenInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # 確保avatar欄位存在，並設置為隱藏
        if 'avatar' in self.fields:
            self.fields['avatar'].required = False
        
        # 設置選填欄位
        for field_name in ['first_name', 'last_name', 'phone', 'address']:
            if field_name in self.fields:
                self.fields[field_name].required = False
