from django.shortcuts import render, redirect
from django.http import HttpResponse, JsonResponse
from django.contrib import messages
from django.urls import reverse
from django.views.generic import CreateView, ListView
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.db import transaction
from .models import Client, Domain
from .forms import ClientCreationForm, DomainCreationForm
from rest_framework.generics import CreateAPIView, ListCreateAPIView
import json
from .serializers import (
    ClientSerializer,
    ClientSerializerDetail,
    DomainSerializerDetail,
)


# Create your views here.
def index(request):
    """Page d'accueil qui redirige vers la liste des tenants"""
    return redirect("clients:tenant_list")


class ClientCreateAPIView(CreateAPIView):
    """API endpoint pour créer un nouveau tenant avec son domaine"""

    serializer_class = ClientSerializer
    queryset = Client.objects.all()


class ClientListAPIView(ListCreateAPIView):
    """API endpoint pour créer un nouveau tenant avec son domaine"""

    serializer_class = ClientSerializerDetail
    queryset = Client.objects.all()


class DomainDetail(ListCreateAPIView):
    """API endpoint pour créer un nouveau tenant avec son domaine"""

    serializer_class = DomainSerializerDetail
    queryset = Domain.objects.all()


class TenantCreateView(CreateView):
    """Vue pour créer un nouveau tenant avec son domaine"""

    model = Client
    form_class = ClientCreationForm
    template_name = "clients/create_tenant.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["domain_form"] = DomainCreationForm()
        return context

    def post(self, request):
        client_form = ClientCreationForm(request.POST)
        domain_form = DomainCreationForm(request.POST)

        if client_form.is_valid() and domain_form.is_valid():
            try:
                with transaction.atomic():
                    # Créer le client (tenant)
                    # Sanitize tenant name to avoid invalid schema name error
                    tenant_name = client_form.cleaned_data["name"]
                    # Replace spaces and special chars with underscores, lowercase
                    import re

                    sanitized_name = re.sub(r"\W+", "_", tenant_name).lower()
                    client = client_form.save(commit=False)
                    client.name = sanitized_name
                    client.save()

                    # Créer le domaine associé
                    domain = domain_form.save(commit=False)
                    domain.tenant = client
                    domain.is_primary = True
                    domain.save()

                    messages.success(
                        request, f'Tenant "{client.name}" créé avec succès!'
                    )
                    return redirect("clients:tenant_list")
            except Exception as e:
                messages.error(
                    request, f"Erreur lors de la création du tenant: {str(e)}"
                )

        return render(
            request,
            self.template_name,
            {"form": client_form, "domain_form": domain_form},
        )


class TenantListView(ListView):
    """Vue pour lister tous les tenants"""

    model = Client
    template_name = "clients/tenant_list.html"
    context_object_name = "tenants"
    paginate_by = 10

    def get_queryset(self):
        return Client.objects.select_related().prefetch_related("domains")


def create_tenant_api(request):
    """API endpoint pour créer un tenant via JSON"""
    if request.method == "POST":
        try:
            data = json.loads(request.body)

            # Validation des données requises
            required_fields = ["name", "domain"]
            with transaction.atomic():
                # Sanitize tenant name to avoid invalid schema name error
                import re

                tenant_name = data["name"]
                sanitized_name = re.sub(r"\W+", "_", tenant_name).lower()
                client = Client.objects.create(
                    name=sanitized_name, on_trial=data.get("on_trial", True)
                )

                # Créer le domaine
                domain = Domain.objects.create(
                    domain=data["domain"], tenant=client, is_primary=True
                )
                name = data["name"], on_trial = data.get("on_trial", True)

                # Créer le domaine
                domain = Domain.objects.create(
                    domain=data["domain"], tenant=client, is_primary=True
                )

                return JsonResponse(
                    {
                        "success": True,
                        "tenant_id": client.id,
                        "tenant_name": client.name,
                        "domain": domain.domain,
                        "message": "Tenant créé avec succès",
                    }
                )

        except json.JSONDecodeError:
            return JsonResponse(
                {"success": False, "error": "Format JSON invalide"}, status=400
            )
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=500)

    return JsonResponse(
        {"success": False, "error": "Méthode non autorisée"}, status=405
    )


def tenant_detail(request, tenant_id):
    """Vue pour afficher les détails d'un tenant"""
    try:
        tenant = Client.objects.get(id=tenant_id)
        domains = Domain.objects.filter(tenant=tenant)

        context = {
            "tenant": tenant,
            "domains": domains,
        }
        return render(request, "clients/tenant_detail.html", context)
    except Client.DoesNotExist:
        messages.error(request, "Tenant non trouvé")
        return redirect("clients:tenant_list")


def delete_tenant(request, tenant_id):
    """Vue pour supprimer un tenant"""
    if request.method == "POST":
        try:
            tenant = Client.objects.get(id=tenant_id)
            tenant_name = tenant.name
            tenant.delete()
            messages.success(request, f'Tenant "{tenant_name}" supprimé avec succès')
        except Client.DoesNotExist:
            messages.error(request, "Tenant non trouvé")
        except Exception as e:
            messages.error(request, f"Erreur lors de la suppression: {str(e)}")

    return redirect("clients:tenant_list")
