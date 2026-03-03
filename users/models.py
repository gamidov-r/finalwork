from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.db import models
from phonenumber_field.modelfields import PhoneNumberField
from string import digits, ascii_letters
from random import choices
from datetime import timedelta
from django.utils import timezone


def generate_invite_code():
    """Генерация уникального инвайта из 6 символов"""
    letters = ascii_letters + digits
    invite = "".join(choices(letters, k=6))
    return invite


def generate_auth_code():
    """Генерация 4-значного кода для авторизации"""
    code = "".join(choices(digits, k=4))
    return code


def expired_time():
    """Время жизни временного кода"""
    return timezone.now() + timedelta(minutes=5)


class UserManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, phone, password=None, **extra_fields):
        if not phone:
            raise ValueError("Регистрация строго по номеру телефона")
        user = self.model(phone=phone, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, phone, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(phone, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    phone = PhoneNumberField(
        unique=True,
        max_length=18,
        verbose_name="Номер телефона",
        help_text="Введите номер телефона",
        error_messages={"unique": "Данный номер телефона уже зарегистрирован"},
    )

    invite_code = models.CharField(
        max_length=6,
        unique=True,
        default=generate_invite_code,
        verbose_name="Инвайт код",
        help_text="Персональный инвайт код для приглашения других пользователей",
    )

    invited_by = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="invited_users",
        verbose_name="Пригласивший пользователь",
        help_text="Пользователь, чей инвайт-код был использован",
    )

    date_joined = models.DateTimeField(auto_now_add=True, verbose_name="Дата регистрации")

    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    USERNAME_FIELD = "phone"
    REQUIRED_FIELDS = []
    objects = UserManager()

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        return str(self.phone)

    @property
    def invited_users(self):
        """Список приглашенных пользователей по инвайту"""
        return self.invited_users.all()

    def get_invited_users_count(self):
        """Кол-во приглашенных пользователей"""
        return self.invited_users.count()


class AuthCode(models.Model):
    phone = PhoneNumberField()
    code = models.CharField(max_length=4, default=generate_auth_code)
    created_at = models.DateTimeField(auto_now_add=True)
    expired_at = models.DateTimeField(default=expired_time)
    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return f"код '{self.code}' для номера '{self.phone}'"

    class Meta:
        indexes = [models.Index(fields=["phone"])]
        verbose_name = "Код авторизации"
        verbose_name_plural = "Коды авторизации"

    @property
    def is_expired(self):
        return timezone.now() >= self.expired_at
