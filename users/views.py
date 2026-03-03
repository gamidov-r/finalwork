from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.pagination import PageNumberPagination
from django.db import transaction
from .models import User, AuthCode
from .serializers import RequestCodeSerializer, VerifyCodeSerializer, UserProfileSerializer
from smsapi.sendmessages import send_sms
from .permissions import IsOwner, IsModer


def get_tokens_for_user(user):
    """Генерация токена для пользователя"""
    refresh = RefreshToken.for_user(user)
    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
    }


class UserPagination(PageNumberPagination):
    """Пагинация для списка пользователей"""

    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100


class RequestAuthCodeView(APIView):
    """
    Запрос кода авторизации\n
    Эндпоинт ожидает параметр phone с указанием номера телефона
    ---
        phone: +79001111111
    """

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RequestCodeSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        phone = serializer.validated_data["phone"]
        invite_code = serializer.validated_data.get("invite_code")

        AuthCode.objects.filter(phone=phone, is_verified=False).update(is_verified=True)

        auth_code = AuthCode.objects.create(phone=phone)

        send_sms(phone=phone, message=f"Ваш код подтверждения: {auth_code.code}")

        if invite_code:
            try:
                request.session["pending_invite_code"] = invite_code
                request.session["pending_invite_phone"] = str(phone)
            except User.DoesNotExist:
                return Response(
                    {"invite_code": "Указанный инвайт-код не существует"}, status=status.HTTP_400_BAD_REQUEST
                )

        return Response(
            {
                "message": "Код подтверждения отправлен",
                "phone": str(phone),
                "code": auth_code.code,  # Убрать в продакшене
            },
            status=status.HTTP_200_OK,
        )


class VerifyAuthCodeView(APIView):
    """
    Вход/регистрация с применением одноразового кода.\n
    Эндпоинт ожидает параметры phone с номером телефона; code с одноразовым 4-х значным кодом.
    ---
        phone: +79001111111
        code: 0123
    """

    permission_classes = [AllowAny]

    @transaction.atomic
    def post(self, request):
        serializer = VerifyCodeSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        phone = serializer.validated_data["phone"]
        code = serializer.validated_data["code"]

        try:
            auth_code = AuthCode.objects.get(phone=phone, code=code, is_verified=False)
        except AuthCode.DoesNotExist:
            return Response({"code": "Неверный код подтверждения"}, status=status.HTTP_400_BAD_REQUEST)

        if auth_code.is_expired:
            return Response({"code": "Код подтверждения истек"}, status=status.HTTP_400_BAD_REQUEST)

        auth_code.is_verified = True
        auth_code.save()

        user, created = User.objects.get_or_create(phone=phone)

        if created:
            pending_invite_code = request.session.get("pending_invite_code")
            pending_phone = request.session.get("pending_invite_phone")

            if pending_invite_code and pending_phone == str(phone):
                try:
                    inviter = User.objects.get(invite_code=pending_invite_code)
                    user.invited_by = inviter
                    user.save()

                    del request.session["pending_invite_code"]
                    del request.session["pending_invite_phone"]
                except User.DoesNotExist:
                    pass

        tokens = get_tokens_for_user(user)

        return Response(
            {"message": "Успешная авторизация", "user": UserProfileSerializer(user).data, "tokens": tokens},
            status=status.HTTP_200_OK,
        )


class LogoutView(APIView):
    """
    Выход из системы\n
    Требуется access токен
    ---
        access: ey*********
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):
        return Response({"message": "Успешный выход из системы"}, status=status.HTTP_200_OK)


class RefreshTokenView(APIView):
    """
    Обновление access токена по refresh токену.\n
    Эндпоинт ожидает переменную refresh с указанием токена
    ---
        refresh: ey*************
    """

    permission_classes = [AllowAny]

    def post(self, request):
        refresh_token = request.data.get("refresh")

        if not refresh_token:
            return Response({"refresh": "Обязательное поле"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            refresh = RefreshToken(refresh_token)
            new_access_token = str(refresh.access_token)

            return Response({"access": new_access_token})
        except Exception:
            return Response({"error": "Недействительный refresh токен"}, status=status.HTTP_400_BAD_REQUEST)


class UserProfileView(APIView):
    """
    Профиль текущего пользователя со всеми доступными полями:\n
    Возвращает следующие поля:
    ---
        "id": id пользователя,\n
        "phone": телефон пользователя,\n
        "invite_code": персональный инвайт код,\n
        "invited_by": id пользователя, который пригласил,\n
        "inviter_phone": телефон пользователя, который пригласил,\n
        "invited_users": список пользователей, применивших инвайт код,\n
        "invited_users_count": кол-во пользователей, применивших инвайт код
    """

    permission_classes = [IsAuthenticated, IsOwner]

    def get(self, request):
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)


class UserProfileDetailView(APIView):
    """
    Профиль другого пользователя по id (для модераторов):\n
    Возвращает следующие поля:
    ---
        "id": id пользователя,\n
        "phone": телефон пользователя,\n
        "invite_code": персональный инвайт код,\n
        "invited_by": id пользователя, который пригласил,\n
        "inviter_phone": телефон пользователя, который пригласил,\n
        "invited_users": список пользователей, применивших инвайт код,\n
        "invited_users_count": кол-во пользователей, применивших инвайт код
    """

    permission_classes = [IsModer]

    def get(self, request, pk=None):
        if pk is None:
            serializer = UserProfileSerializer(request.user)
            return Response(serializer.data, status=status.HTTP_200_OK)

        if not request.user.is_staff:
            return Response(
                {"error": "Доступ запрещен. Только модераторы могут просматривать других пользователей"},
                status=status.HTTP_403_FORBIDDEN,
            )

        try:
            user = User.objects.get(pk=pk)
            serializer = UserProfileSerializer(user)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except User.DoesNotExist:
            return Response({"error": "Пользователь не найден"}, status=status.HTTP_404_NOT_FOUND)


class UserListView(APIView):
    """
    Список всех пользователей (только для модераторов)
    """

    permission_classes = [IsAuthenticated, IsModer]
    pagination_class = PageNumberPagination

    def get(self, request):
        users = User.objects.all().order_by("-date_joined")
        paginator = self.pagination_class()
        paginated_users = paginator.paginate_queryset(users, request)
        serializer = UserProfileSerializer(paginated_users, many=True)
        return paginator.get_paginated_response(serializer.data)


class ActivateInviteCodeView(APIView):
    """
    Активация инвайт-кода.\n
    Эндпоинт ожидает переменную invite_code с указанием инвайт-кода
    ---

        invite-code: qwe123
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):
        invite_code = request.data.get("invite_code")

        if not invite_code:
            return Response({"invite_code": "Обязательное поле"}, status=status.HTTP_400_BAD_REQUEST)

        if request.user.invited_by:
            return Response({"error": "Вы уже активировали инвайт-код"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            inviter = User.objects.get(invite_code=invite_code)
        except User.DoesNotExist:
            return Response({"invite_code": "Инвайт-код не существует"}, status=status.HTTP_400_BAD_REQUEST)

        if inviter == request.user:
            return Response(
                {"invite_code": "Нельзя активировать свой собственный код"}, status=status.HTTP_400_BAD_REQUEST
            )

        request.user.invited_by = inviter
        request.user.save()

        return Response(
            {"message": "Инвайт-код успешно активирован", "inviter_phone": str(inviter.phone)},
            status=status.HTTP_200_OK,
        )


"""
HTML страницы
"""

from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required


def home(request):
    """Главная страница"""
    return render(request, "users/home.html")


def get_code(request):
    if request.method == "POST":
        phone = request.POST.get("phone")
        invite = request.POST.get("invite_code")

        if not phone:
            messages.error(request, "Введите номер телефона")
            return redirect("users:home")

        AuthCode.objects.filter(phone=phone, is_verified=False).delete()

        auth_code = AuthCode.objects.create(phone=phone)
        send_sms(phone=phone, message=f"Ваш код подтверждения: {auth_code.code}")

        request.session["auth_phone"] = phone
        if invite:
            request.session["pending_invite"] = invite

        messages.success(request, "Код отправлен")
        return redirect("users:enter_code")

    return redirect("users:home")


def enter_code(request):
    """Ввод код подтверждения"""
    phone = request.session.get("auth_phone")

    if not phone:
        messages.error(request, "Сначала запросите код")
        return redirect("users:home")

    if request.method == "POST":
        code = request.POST.get("code")

        try:
            auth_code = AuthCode.objects.get(phone=phone, code=code, is_verified=False)

            if auth_code.is_expired:
                messages.error(request, "Код истек, запросите новый")
                return redirect("users:home")

            auth_code.is_verified = True
            auth_code.save()

            user, created = User.objects.get_or_create(phone=phone)

            if created and "pending_invite" in request.session:
                try:
                    inviter = User.objects.get(invite_code=request.session["pending_invite"])
                    user.invited_by = inviter
                    user.save()
                    messages.success(request, f"Вас пригласил {inviter.phone}")
                except User.DoesNotExist:
                    pass

            login(request, user)

            request.session.pop("auth_phone", None)
            request.session.pop("pending_invite", None)

            return redirect("users:my_account")

        except AuthCode.DoesNotExist:
            messages.error(request, "Неверный код")

    return render(request, "users/enter_code.html", {"phone": phone})


@login_required
def my_account(request):
    """Личный кабинет"""
    if request.method == "POST":
        invite_code = request.POST.get("activate_code")

        if not request.user.invited_by:
            if invite_code == request.user.invite_code:
                messages.error(request, "Нельзя активировать свой код")
            else:
                try:
                    inviter = User.objects.get(invite_code=invite_code)
                    request.user.invited_by = inviter
                    request.user.save()
                    messages.success(request, "Инвайт активирован!")
                except User.DoesNotExist:
                    messages.error(request, "Код не существует")

        return redirect("users:my_account")

    context = {
        "user": request.user,
        "invited_list": request.user.invited_users.all(),
    }
    return render(request, "users/my_account.html", context)


def sign_out(request):
    """Выход"""
    logout(request)
    messages.success(request, "Вы вышли из системы")
    return redirect("users:home")
