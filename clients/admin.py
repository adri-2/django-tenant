from django.contrib import admin
from django_tenants.admin import TenantAdminMixin
from .models import Client, Domain


# Register your models here.
@admin.register(Client)
class ClientAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ("name", "on_trial", "created_on")
    search_fields = ("name",)


@admin.register(Domain)
class DomainAdmin(TenantAdminMixin, admin.ModelAdmin):
    list_display = ("domain", "tenant")
    search_fields = ("domain",)
