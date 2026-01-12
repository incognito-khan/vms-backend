from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, Organization

class UserSerializer(serializers.ModelSerializer):
    """Serializer for user profile information"""
    class Meta:
        model = User
        fields = ['id', 'email', 'full_name', 'role', 'organization', 'created_at', 'is_active']
        read_only_fields = ['id', 'created_at']

class SignUpSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    confirm_password = serializers.CharField(write_only=True)
    role = serializers.ChoiceField(choices=User.ROLE_CHOICES)

    class Meta:
        model = User
        fields = ['email', 'full_name', 'role', 'password', 'confirm_password']

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already registered")
        return value

    def validate(self, attrs):
        if attrs['password'] != attrs['confirm_password']:
            raise serializers.ValidationError(
                {"confirm_password": "Passwords do not match"}
            )
        return attrs

    def create(self, validated_data):
        validated_data.pop('confirm_password')

        user = User.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            full_name=validated_data.get('full_name', ''),
            role=validated_data.get("role"),
            is_active=True,
        )
        return user

class LoginSerializer(serializers.Serializer):
    """Serializer for user login"""
    email = serializers.EmailField(
        error_messages={'required': 'Email is required'}
    )
    password = serializers.CharField(
        write_only=True,
        error_messages={'required': 'Password is required'}
    )
    
    def validate(self, data):
        """Validate credentials"""
        email = data.get('email')
        password = data.get('password')
        
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError(
                'Invalid email or password'
            )
        
        if not user.check_password(password):
            raise serializers.ValidationError(
                'Invalid email or password'
            )
        
        data['user'] = user
        return data

class OrganizationSerializer(serializers.ModelSerializer):
    """Serializer for user profile information"""
    class Meta:
        model = Organization
        fields = ['id', 'name', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']