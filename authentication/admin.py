"""Gestão de usuários e grupos pelo Django Admin, restrita ao Administrador (RF-043).

O Django Admin já exige `is_staff`. A restrição extra vem da permissão de cada
modelo, concedida só ao grupo Administrador por `create_groups`.
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .forms import UserChangeForm, UserCreationForm
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    add_form = UserCreationForm
    form = UserChangeForm
    model = User

    list_display = ('name', 'email', 'is_active', 'is_staff', 'date_joined')
    list_filter = ('is_active', 'is_staff', 'is_superuser', 'groups')
    search_fields = ('name', 'email')
    ordering = ('name',)
    filter_horizontal = ('groups', 'user_permissions')
    readonly_fields = ('last_login', 'date_joined', 'created_at', 'updated_at')

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Dados pessoais', {'fields': ('name',)}),
        (
            'Acesso',
            {
                'fields': (
                    'is_active',
                    'is_staff',
                    'is_superuser',
                    'groups',
                    'user_permissions',
                ),
                'description': (
                    'Para administrar o sistema, a conta precisa do grupo '
                    '<strong>Administrador</strong> e de <strong>acessa o Django '
                    'Admin</strong> marcado.'
                ),
            },
        ),
        ('Datas', {'fields': ('last_login', 'date_joined', 'created_at', 'updated_at')}),
    )

    add_fieldsets = (
        (
            None,
            {
                'classes': ('wide',),
                'fields': ('email', 'name', 'usable_password', 'password1', 'password2'),
            },
        ),
    )
