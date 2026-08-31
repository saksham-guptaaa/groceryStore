from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import *
from .forms import CustomUserCreationForm
from notifications.utils import notify_user

class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'phone_number', 'full_name', 'role', 'is_vendor_approved', 'is_staff')
    list_filter = ('role', 'is_vendor_approved')
    fieldsets = (
        (None, {'fields': ('email', 'phone_number', 'full_name', 'password')}),
        
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser')}),
        ('Role', {'fields': ('role', 'is_vendor_approved')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'phone_number', 'password1', 'password2', 'role', 'is_vendor_approved'),
        }),
    )
    search_fields = ('email', 'phone_number')
    ordering = ('email',)

    def save_model(self, request, obj, form, change):
        if change:
            previous = CustomUser.objects.get(pk=obj.pk)
            if previous.role == 'vendor' and not previous.is_vendor_approved and obj.is_vendor_approved:
                notify_user(
                    obj,
                    message="Your vendor account has been approved. You can now access the vendor dashboard."
                )
        super().save_model(request, obj, form, change)

admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(VendorProfile)
