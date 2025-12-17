"""
Serializers for authentication app
"""
from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from .models import User, UserProfile


class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration
    """
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ('email', 'username', 'password', 'password_confirm', 'plan')
        extra_kwargs = {
            'email': {'required': True},
            'username': {'required': True},
        }
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords don't match")
        return attrs
    
    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("User with this email already exists")
        return value
    
    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("User with this username already exists")
        return value
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        # Create user profile
        UserProfile.objects.create(user=user)
        return user


class UserLoginSerializer(serializers.Serializer):
    """
    Serializer for user login
    """
    email = serializers.EmailField()
    password = serializers.CharField()
    
    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')
        
        if email and password:
            user = authenticate(username=email, password=password)
            if not user:
                raise serializers.ValidationError('Invalid credentials')
            if not user.is_active:
                raise serializers.ValidationError('User account is disabled')
            if user.is_suspended:
                raise serializers.ValidationError('User account is suspended')
            attrs['user'] = user
        else:
            raise serializers.ValidationError('Must include email and password')
        
        return attrs


class UserProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for user profile
    """
    email = serializers.EmailField(source='user.email', read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)
    plan = serializers.CharField(source='user.plan', read_only=True)
    is_verified = serializers.BooleanField(source='user.is_verified', read_only=True)
    
    class Meta:
        model = UserProfile
        fields = (
            'email', 'username', 'plan', 'is_verified',
            'company_name', 'phone_number', 'timezone',
            'notification_preferences', 'webhook_url'
        )
        read_only_fields = ('api_key',)


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for user data
    """
    profile = UserProfileSerializer(read_only=True)
    usage_stats = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = (
            'id', 'email', 'username', 'plan', 'is_verified',
            'is_suspended', 'created_at', 'profile', 'usage_stats'
        )
        read_only_fields = ('id', 'created_at', 'is_verified', 'is_suspended')
    
    def get_usage_stats(self, obj):
        """Get current month usage statistics"""
        limits = obj.get_plan_limits()
        return {
            'leads_imported': obj.leads_imported_this_month,
            'emails_sent': obj.emails_sent_this_month,
            'api_calls': obj.api_calls_this_month,
            'limits': limits,
            'leads_remaining': (
                limits['leads_per_month'] - obj.leads_imported_this_month
                if limits['leads_per_month'] != -1 else -1
            ),
            'emails_remaining': (
                limits['emails_per_month'] - obj.emails_sent_this_month
                if limits['emails_per_month'] != -1 else -1
            ),
            'api_calls_remaining': (
                limits['api_calls_per_month'] - obj.api_calls_this_month
                if limits['api_calls_per_month'] != -1 else -1
            ),
        }


class PasswordChangeSerializer(serializers.Serializer):
    """
    Serializer for password change
    """
    old_password = serializers.CharField()
    new_password = serializers.CharField(validators=[validate_password])
    new_password_confirm = serializers.CharField()
    
    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError('Old password is incorrect')
        return value
    
    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError("New passwords don't match")
        return attrs
    
    def save(self):
        user = self.context['request'].user
        user.set_password(self.validated_data['new_password'])
        user.save()
        return user
