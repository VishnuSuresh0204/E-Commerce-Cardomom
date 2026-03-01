from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import *

# Register your models here.
@admin.register(Login)
class LoginAdmin(UserAdmin):
    list_display = ('username', 'email', 'user_type', 'view_password')
    list_filter = ('user_type',)
    fieldsets = UserAdmin.fieldsets + (
        (None, {'fields': ('user_type', 'view_password')}),
    )

admin.site.register(Customer)
admin.site.register(Farmer)
admin.site.register(Category)
admin.site.register(Product)
admin.site.register(Order)
admin.site.register(Cart)
admin.site.register(Wishlist)

