from rest_framework import serializers
from .models import User
from phonenumber_field.serializerfields import PhoneNumberField


class RequestCodeSerializer(serializers.Serializer):
    """Сериализатор для запроса кода подтверждения"""

    phone = PhoneNumberField()
    invite_code = serializers.CharField(max_length=6, required=False, allow_blank=True)


class VerifyCodeSerializer(serializers.Serializer):
    """Сериализатор для проверки кода подтверждения"""

    phone = PhoneNumberField()
    code = serializers.CharField(max_length=4)


class UserProfileSerializer(serializers.ModelSerializer):
    """Сериализатор профиля пользователя"""

    invited_users = serializers.SerializerMethodField()
    invited_users_count = serializers.SerializerMethodField()
    inviter_phone = serializers.SerializerMethodField()
    is_moderator = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "phone",
            "invite_code",
            "invited_by",
            "inviter_phone",
            "invited_users",
            "invited_users_count",
            "is_moderator",
            "is_staff",
        ]
        read_only_fields = ["id", "phone", "invite_code", "date_joined", "is_moderator", "is_staff"]

    def get_invited_users(self, obj):
        """Список приглашенных пользователей"""
        return [str(user.phone) for user in obj.invited_users.all()]

    def get_invited_users_count(self, obj):
        """Количество приглашенных пользователей"""
        return obj.invited_users.count()

    def get_inviter_phone(self, obj):
        """Телефон пригласившего пользователя"""
        if obj.invited_by:
            return str(obj.invited_by.phone)
        return None

    def get_is_moderator(self, obj):
        return obj.is_staff
