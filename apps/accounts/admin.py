# --- Django ---
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

# --- Local ---
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'first_name', 'last_name', 'role', 'points', 'ratio')
    list_filter = ('role',)
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Ménage', {'fields': ('role', 'points', 'ratio')}),
    )
