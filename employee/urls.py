from django.urls import path
from .views import (
    index,
    add_employee_ajax,
    update_employee,
    delete_employee,
    employee_detail,
    search_employees,
    employee_stats,
)

app_name = "employee"

urlpatterns = [
    path("", index, name="index"),
    # Vues de gestion des employés
    path("employee/<int:employee_id>/", employee_detail, name="employee_detail"),
    # API endpoints
    path("api/add/", add_employee_ajax, name="add_employee_ajax"),
    path("api/update/<int:employee_id>/", update_employee, name="update_employee"),
    path("api/delete/<int:employee_id>/", delete_employee, name="delete_employee"),
    path("api/search/", search_employees, name="search_employees"),
    path("api/stats/", employee_stats, name="employee_stats"),
]
