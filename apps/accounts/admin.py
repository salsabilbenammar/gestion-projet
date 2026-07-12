from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .forms import UserAdminCreationForm, UserAdminChangeForm
from .models import User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    add_form = UserAdminCreationForm
    form = UserAdminChangeForm
    model = User

    list_display = (
        'email',
        'first_name',
        'last_name',
        'role',
        'department',
        'poste',
        'continent',
        'country',
        'work_location',
        'is_active',
        'is_staff',
    )
    list_filter = ('role', 'department', 'continent', 'country', 'is_active', 'is_staff')
    search_fields = ('email', 'first_name', 'last_name', 'phone_number')
    ordering = ('email',)
    autocomplete_fields = ('department', 'poste', 'continent', 'country', 'work_location')

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        (
            'Informations personnelles',
            {
                'fields': (
                    'first_name',
                    'last_name',
                    'department',
                    'poste',
                    'continent',
                    'country',
                    'work_location',
                    'phone_number',
                    'role',
                )
            },
        ),
        (
            'Permissions',
            {
                'fields': (
                    'is_active',
                    'is_staff',
                    'is_superuser',
                    'groups',
                    'user_permissions',
                )
            },
        ),
    )
    add_fieldsets = (
        (
            None,
            {
                'classes': ('wide',),
                'fields': (
                    'email',
                    'first_name',
                    'last_name',
                    'department',
                    'poste',
                    'continent',
                    'country',
                    'work_location',
                    'phone_number',
                    'password1',
                    'password2',
                    'is_staff',
                    'is_superuser',
                ),
            },
        ),
    )

    def save_model(self, request, obj, form, change):
        from .models import Role

        if obj.is_superuser:
            obj.role = Role.ADMIN
        elif not change:
            obj.role = Role.USER
        super().save_model(request, obj, form, change)
