from django.urls import path
from .views import (
    index,
    TenantCreateView,
    TenantListView,
    create_tenant_api,
    tenant_detail,
    delete_tenant,
    ClientCreateAPIView,
    ClientListAPIView,
    DomainDetail,
)

app_name = "clients"

urlpatterns = [
    path("", index, name="index"),
    # Vues pour la gestion des tenants
    path("tenants/", TenantListView.as_view(), name="tenant_list"),
    path("tenants/create/", TenantCreateView.as_view(), name="create_tenant"),
    path("tenants/<int:tenant_id>/", tenant_detail, name="tenant_detail"),
    path("tenants/<int:tenant_id>/delete/", delete_tenant, name="delete_tenant"),
    # API endpoints
    path("api/tenants/create/", create_tenant_api, name="api_create_tenant"),
    path("api/create/", ClientCreateAPIView.as_view(), name="create_api"),
    path("api/list/", ClientListAPIView.as_view(), name="list_api"),
    path("api/domain/", DomainDetail.as_view(), name="domain_api"),
]
