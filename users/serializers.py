from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import UserProfile

User = get_user_model()

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['bio', 'location', 'preferred_language', 'preferred_currency']

class UserSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(read_only=True)
    password = serializers.CharField(write_only=True, required=False)
    confirm_password = serializers.CharField(write_only=True, required=False)
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name', 
            'phone', 'address', 'role', 'avatar', 'credit_score', 
            'is_verified', 'email_verified', 'phone_verified',
            'oauth_provider', 'api_token', 'created_at', 'profile',
            'password', 'confirm_password', 'host_application_status'
        ]
        read_only_fields = [
            'id', 'credit_score', 'is_verified', 'email_verified', 
            'phone_verified', 'api_token', 'created_at', 
            'host_application_status'
        ]
    
    def validate(self, data):
        if 'password' in data and 'confirm_password' in data:
            if data['password'] != data['confirm_password']:
                raise serializers.ValidationError({"password": "兩次輸入的密碼不一致"})
            data.pop('confirm_password')
        return data
    
    def create(self, validated_data):
        password = validated_data.pop('password', None)
        user = User.objects.create(**validated_data)
        if password:
            user.set_password(password)
            user.save()
        # 創建關聯的用戶資料
        UserProfile.objects.create(user=user)
        return user
    
    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance

class UserLoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(style={'input_type': 'password'})

class PasswordChangeSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True)
    confirm_password = serializers.CharField(required=True)
    
    def validate(self, data):
        if data['new_password'] != data['confirm_password']:
            raise serializers.ValidationError({"new_password": "兩次輸入的新密碼不一致"})
        return data

class EmailVerificationSerializer(serializers.Serializer):
    token = serializers.UUIDField(required=True)

class PhoneVerificationSerializer(serializers.Serializer):
    code = serializers.CharField(required=True, max_length=6)

class HostApplicationSerializer(serializers.Serializer):
    reason = serializers.CharField(required=True)
    experience = serializers.CharField(required=True)
    property_description = serializers.CharField(required=True)

class TokenSerializer(serializers.Serializer):
    token = serializers.UUIDField(read_only=True)
    expires_at = serializers.DateTimeField(read_only=True) 