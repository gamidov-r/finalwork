from django.contrib import admin
from django.urls import include, path  # , re_path
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions

# from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView


schema_view = get_schema_view(
    openapi.Info(
        title="Дипломная работа TB4: Сервис авторизации по номеру телефона. ",
        default_version="v.0.0.1.early.alpha",
        description="""Комплексное решение для регистрации и авторизации пользователей.
        Аутентификация осуществляется по номеру телефона с подтверждением кода, отправленного по смс.
        Так же предусмотрен функционал по приглашению других пользователей по инвайт коду""",
        terms_of_service="https://www.google.com/policies/terms/",
        contact=openapi.Contact(email="example@email.local"),
        license=openapi.License(name="BSD License"),
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
)
urlpatterns = [
    path("admin/", admin.site.urls),
    path("users/", include("users.urls", namespace="users")),
    path("swagger<format>/", schema_view.without_ui(cache_timeout=0), name="schema-json"),
    path("swagger/", schema_view.with_ui("swagger", cache_timeout=0), name="schema-swagger-ui"),
    path("redoc/", schema_view.with_ui("redoc", cache_timeout=0), name="schema-redoc"),
    # Схема API (YAML/JSON)
    # path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    # Swagger UI
    # path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
]
