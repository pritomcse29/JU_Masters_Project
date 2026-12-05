from rest_framework import serializers
from .models import User


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)

class ProfileSerializer(serializers.Serializer):
    phone = serializers.RegexField(r'^01\d{9}$', required=False)
    nid = serializers.CharField(min_length=10, max_length=17, required=False)
    emergency = serializers.RegexField(r'^01\d{9}$', required=False)