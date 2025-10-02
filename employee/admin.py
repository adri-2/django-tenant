from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from .models import Employee


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    """Administration des employés"""

    list_display = [
        "name_with_initials",
        "email",
        "position",
        "status_badge",
        "hire_date",
        "created_at",
    ]

    list_filter = ["is_active", "position", "hire_date", "created_at"]

    search_fields = ["name", "email", "position"]

    readonly_fields = ["created_at", "updated_at", "get_initials"]

    fieldsets = (
        ("Informations personnelles", {"fields": ("name", "email", "phone")}),
        (
            "Informations professionnelles",
            {"fields": ("position", "hire_date", "is_active")},
        ),
        (
            "Métadonnées",
            {
                "fields": ("created_at", "updated_at", "get_initials"),
                "classes": ("collapse",),
            },
        ),
    )

    list_per_page = 25
    date_hierarchy = "created_at"
    ordering = ["-created_at"]

    actions = ["activate_employees", "deactivate_employees"]

    def name_with_initials(self, obj):
        """Affiche le nom avec les initiales"""
        initials = obj.get_initials()
        return format_html(
            '<span class="initials-badge">{}</span> {}', initials, obj.name
        )

    name_with_initials.short_description = "Nom"
    name_with_initials.admin_order_field = "name"

    def status_badge(self, obj):
        """Affiche le statut avec un badge coloré"""
        if obj.is_active:
            return format_html(
                '<span style="color: green; font-weight: bold;">✓ Actif</span>'
            )
        else:
            return format_html(
                '<span style="color: red; font-weight: bold;">✗ Inactif</span>'
            )

    status_badge.short_description = "Statut"
    status_badge.admin_order_field = "is_active"

    def activate_employees(self, request, queryset):
        """Action pour activer des employés"""
        count = queryset.update(is_active=True)
        self.message_user(request, f"{count} employé(s) activé(s) avec succès.")

    activate_employees.short_description = "Activer les employés sélectionnés"

    def deactivate_employees(self, request, queryset):
        """Action pour désactiver des employés"""
        count = queryset.update(is_active=False)
        self.message_user(request, f"{count} employé(s) désactivé(s) avec succès.")

    deactivate_employees.short_description = "Désactiver les employés sélectionnés"

    def get_queryset(self, request):
        """Optimise les requêtes"""
        return super().get_queryset(request).select_related()

    class Media:
        css = {"all": ("admin/css/employee_admin.css",)}
        js = ("admin/js/employee_admin.js",)
