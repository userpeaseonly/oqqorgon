from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _

from .forms import CustomUserCreationForm, CustomUserChangeForm
from .models import CustomUser, Branch


class CustomUserAdmin(UserAdmin):
    add_form = CustomUserCreationForm
    form = CustomUserChangeForm
    model = CustomUser
    list_display = ("phone_number", "full_name", "is_student", "is_teacher", "is_staff", "is_active", "status")
    list_filter = ("is_staff", "is_active", "is_student", "is_teacher", "status", "gender", "created_at")
    fieldsets = (
        (None, {"fields": ("phone_number", "password")}),
        (_("Personal info"), {"fields": ("full_name", "gender", "profile_picture")}),
        (_("User Type"), {"fields": ("is_student", "is_teacher")}),
        (_("Permissions"), {"fields": ("is_staff", "is_active", "is_superuser", "status", "groups", "user_permissions")}),
        (_("Important dates"), {"fields": ("last_login", "date_joined", "created_at", "updated_at")}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": (
                "phone_number", "password1", "password2", "full_name", "gender",
                "is_student", "is_teacher", "is_staff", "is_active", "status",
                "groups", "user_permissions"
            )}
        ),
    )
    search_fields = ("phone_number", "full_name")
    ordering = ("-created_at",)
    readonly_fields = ("created_at", "updated_at", "last_login", "date_joined")


admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(Branch)