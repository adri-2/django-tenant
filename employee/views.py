from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Employee
import json


def index(request):
    """Vue principale pour la gestion des employés"""
    employees = Employee.objects.all().order_by("-id")

    # Traitement du formulaire d'ajout
    if request.method == "POST":
        name = request.POST.get("name", "").strip()

        if name:
            if len(name) >= 2:
                # Vérifier si l'employé existe déjà
                if not Employee.objects.filter(name__iexact=name).exists():
                    Employee.objects.create(name=name)
                    messages.success(request, f'Employé "{name}" ajouté avec succès!')
                else:
                    messages.warning(request, f'Un employé nommé "{name}" existe déjà.')
            else:
                messages.error(request, "Le nom doit contenir au moins 2 caractères.")
        else:
            messages.error(request, "Le nom est requis.")

        return redirect("employee:index")

    # Gestion de la recherche
    search_query = request.GET.get("search", "").strip()
    if search_query:
        employees = employees.filter(Q(name__icontains=search_query))

    # Pagination
    paginator = Paginator(employees, 12)  # 12 employés par page
    page_number = request.GET.get("page")
    employees = paginator.get_page(page_number)

    context = {
        "employees": employees,
        "search_query": search_query,
        "total_employees": Employee.objects.count(),
    }

    return render(request, "index.html", context)


@require_http_methods(["POST"])
def add_employee_ajax(request):
    """Ajout d'employé via AJAX"""
    try:
        data = json.loads(request.body)
        name = data.get("name", "").strip()

        if not name:
            return JsonResponse(
                {"success": False, "error": "Le nom est requis"}, status=400
            )

        if len(name) < 2:
            return JsonResponse(
                {
                    "success": False,
                    "error": "Le nom doit contenir au moins 2 caractères",
                },
                status=400,
            )

        # Vérifier l'unicité
        if Employee.objects.filter(name__iexact=name).exists():
            return JsonResponse(
                {"success": False, "error": f'Un employé nommé "{name}" existe déjà'},
                status=400,
            )

        # Créer l'employé
        employee = Employee.objects.create(name=name)

        return JsonResponse(
            {
                "success": True,
                "employee": {
                    "id": employee.id,
                    "name": employee.name,
                },
                "message": f'Employé "{name}" ajouté avec succès',
            }
        )

    except json.JSONDecodeError:
        return JsonResponse(
            {"success": False, "error": "Format JSON invalide"}, status=400
        )
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=500)


@require_http_methods(["POST"])
def update_employee(request, employee_id):
    """Mise à jour d'un employé"""
    employee = get_object_or_404(Employee, id=employee_id)

    try:
        data = json.loads(request.body)
        new_name = data.get("name", "").strip()

        if not new_name:
            return JsonResponse(
                {"success": False, "error": "Le nom est requis"}, status=400
            )

        if len(new_name) < 2:
            return JsonResponse(
                {
                    "success": False,
                    "error": "Le nom doit contenir au moins 2 caractères",
                },
                status=400,
            )

        # Vérifier l'unicité (exclure l'employé actuel)
        if (
            Employee.objects.filter(name__iexact=new_name)
            .exclude(id=employee_id)
            .exists()
        ):
            return JsonResponse(
                {
                    "success": False,
                    "error": f'Un autre employé nommé "{new_name}" existe déjà',
                },
                status=400,
            )

        old_name = employee.name
        employee.name = new_name
        employee.save()

        return JsonResponse(
            {
                "success": True,
                "employee": {
                    "id": employee.id,
                    "name": employee.name,
                },
                "message": f'Employé "{old_name}" renommé en "{new_name}"',
            }
        )

    except json.JSONDecodeError:
        return JsonResponse(
            {"success": False, "error": "Format JSON invalide"}, status=400
        )
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=500)


@require_http_methods(["POST"])
def delete_employee(request, employee_id):
    """Suppression d'un employé"""
    employee = get_object_or_404(Employee, id=employee_id)

    try:
        employee_name = employee.name
        employee.delete()

        return JsonResponse(
            {
                "success": True,
                "message": f'Employé "{employee_name}" supprimé avec succès',
            }
        )

    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=500)


def employee_detail(request, employee_id):
    """Vue détaillée d'un employé"""
    employee = get_object_or_404(Employee, id=employee_id)

    context = {
        "employee": employee,
    }

    return render(request, "employee_detail.html", context)


def search_employees(request):
    """API de recherche d'employés"""
    query = request.GET.get("q", "").strip()

    if not query:
        return JsonResponse(
            {"success": False, "error": "Paramètre de recherche requis"}, status=400
        )

    employees = Employee.objects.filter(Q(name__icontains=query)).order_by("name")[
        :10
    ]  # Limiter à 10 résultats

    results = [
        {
            "id": emp.id,
            "name": emp.name,
        }
        for emp in employees
    ]

    return JsonResponse({"success": True, "results": results, "count": len(results)})


def employee_stats(request):
    """API pour les statistiques des employés"""
    total_employees = Employee.objects.count()

    # Statistiques supplémentaires peuvent être ajoutées ici
    stats = {
        "total_employees": total_employees,
        "tenant_name": request.tenant.name if hasattr(request, "tenant") else "Unknown",
        "schema_name": (
            request.tenant.schema_name if hasattr(request, "tenant") else "public"
        ),
    }

    return JsonResponse({"success": True, "stats": stats})
