from django.contrib import admin
from .models import User, AuthCode


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ["id", "phone", "invite_code", "get_inviter", "get_invited_users"]
    search_fields = ["id", "phone", "invite_code"]

    def get_inviter(self, obj):
        return obj.invited_by.phone if obj.invited_by else "Нет приглашений"

    get_inviter.short_description = "Чей инвайт применен"

    def get_invited_users(self, obj):
        return ", ".join([str(u.phone) for u in obj.invited_users.all()]) or "Нет приглашенных"

    get_invited_users.short_description = "Применили инвайт"


@admin.register(AuthCode)
class AuthCodeAdmin(admin.ModelAdmin):
    list_display = ["phone", "code", "created_at", "is_verified"]
    list_filter = ["is_verified"]
