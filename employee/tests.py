from django.test import TestCase, Client as TestClient
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Employee
import json


class EmployeeViewsTestCase(TestCase):
    """Tests pour les vues de gestion des employés"""

    def setUp(self):
        """Configuration initiale pour les tests"""
        self.client = TestClient()

        # Créer quelques employés d'exemple
        self.employee1 = Employee.objects.create(name="Jean Dupont")
        self.employee2 = Employee.objects.create(name="Marie Martin")
        self.employee3 = Employee.objects.create(name="Pierre Durand")

    def test_index_view_get(self):
        """Test de la vue index en GET"""
        response = self.client.get(reverse("employee:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Jean Dupont")
        self.assertContains(response, "Marie Martin")
        self.assertContains(response, "Pierre Durand")
        self.assertContains(response, "Gestion des Employés")

    def test_index_view_post_valid(self):
        """Test d'ajout d'employé via POST avec données valides"""
        initial_count = Employee.objects.count()

        response = self.client.post(
            reverse("employee:index"), {"name": "Nouveau Employé"}
        )

        # Vérifier la redirection
        self.assertEqual(response.status_code, 302)

        # Vérifier que l'employé a été créé
        self.assertEqual(Employee.objects.count(), initial_count + 1)
        self.assertTrue(Employee.objects.filter(name="Nouveau Employé").exists())

    def test_index_view_post_invalid(self):
        """Test d'ajout d'employé avec données invalides"""
        initial_count = Employee.objects.count()

        # Nom trop court
        response = self.client.post(reverse("employee:index"), {"name": "A"})

        self.assertEqual(response.status_code, 302)  # Redirection avec message d'erreur
        self.assertEqual(
            Employee.objects.count(), initial_count
        )  # Pas de nouvel employé

        # Nom vide
        response = self.client.post(reverse("employee:index"), {"name": ""})

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Employee.objects.count(), initial_count)

    def test_index_view_post_duplicate(self):
        """Test d'ajout d'employé avec nom déjà existant"""
        initial_count = Employee.objects.count()

        response = self.client.post(
            reverse("employee:index"), {"name": "Jean Dupont"}  # Nom déjà existant
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            Employee.objects.count(), initial_count
        )  # Pas de nouvel employé

    def test_search_functionality(self):
        """Test de la fonctionnalité de recherche"""
        response = self.client.get(reverse("employee:index"), {"search": "Jean"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Jean Dupont")
        self.assertNotContains(response, "Marie Martin")

    def test_employee_detail_view(self):
        """Test de la vue détail d'un employé"""
        response = self.client.get(
            reverse("employee:employee_detail", args=[self.employee1.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.employee1.name)
        self.assertContains(response, "Informations Personnelles")

    def test_employee_detail_view_not_found(self):
        """Test avec un employé inexistant"""
        response = self.client.get(reverse("employee:employee_detail", args=[99999]))

        self.assertEqual(response.status_code, 404)

    def test_add_employee_ajax_valid(self):
        """Test de l'API d'ajout d'employé avec données valides"""
        initial_count = Employee.objects.count()

        data = {"name": "API Employé"}
        response = self.client.post(
            reverse("employee:add_employee_ajax"),
            data=json.dumps(data),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        response_data = json.loads(response.content)
        self.assertTrue(response_data["success"])
        self.assertEqual(response_data["employee"]["name"], "API Employé")

        # Vérifier que l'employé a été créé
        self.assertEqual(Employee.objects.count(), initial_count + 1)
        self.assertTrue(Employee.objects.filter(name="API Employé").exists())

    def test_add_employee_ajax_invalid(self):
        """Test de l'API d'ajout avec données invalides"""
        data = {"name": ""}  # Nom vide
        response = self.client.post(
            reverse("employee:add_employee_ajax"),
            data=json.dumps(data),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
        response_data = json.loads(response.content)
        self.assertFalse(response_data["success"])

    def test_update_employee_valid(self):
        """Test de mise à jour d'employé avec données valides"""
        data = {"name": "Jean Dupont Modifié"}
        response = self.client.post(
            reverse("employee:update_employee", args=[self.employee1.id]),
            data=json.dumps(data),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        response_data = json.loads(response.content)
        self.assertTrue(response_data["success"])

        # Vérifier que l'employé a été modifié
        self.employee1.refresh_from_db()
        self.assertEqual(self.employee1.name, "Jean Dupont Modifié")

    def test_update_employee_invalid(self):
        """Test de mise à jour avec données invalides"""
        data = {"name": "A"}  # Nom trop court
        response = self.client.post(
            reverse("employee:update_employee", args=[self.employee1.id]),
            data=json.dumps(data),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
        response_data = json.loads(response.content)
        self.assertFalse(response_data["success"])

    def test_delete_employee(self):
        """Test de suppression d'employé"""
        employee_id = self.employee1.id
        initial_count = Employee.objects.count()

        response = self.client.post(
            reverse("employee:delete_employee", args=[employee_id])
        )

        self.assertEqual(response.status_code, 200)
        response_data = json.loads(response.content)
        self.assertTrue(response_data["success"])

        # Vérifier que l'employé a été supprimé
        self.assertEqual(Employee.objects.count(), initial_count - 1)
        self.assertFalse(Employee.objects.filter(id=employee_id).exists())

    def test_search_employees_api(self):
        """Test de l'API de recherche"""
        response = self.client.get(reverse("employee:search_employees"), {"q": "Jean"})

        self.assertEqual(response.status_code, 200)
        response_data = json.loads(response.content)
        self.assertTrue(response_data["success"])
        self.assertEqual(len(response_data["results"]), 1)
        self.assertEqual(response_data["results"][0]["name"], "Jean Dupont")

    def test_search_employees_api_no_query(self):
        """Test de l'API de recherche sans paramètre"""
        response = self.client.get(reverse("employee:search_employees"))

        self.assertEqual(response.status_code, 400)
        response_data = json.loads(response.content)
        self.assertFalse(response_data["success"])

    def test_employee_stats_api(self):
        """Test de l'API des statistiques"""
        response = self.client.get(reverse("employee:employee_stats"))

        self.assertEqual(response.status_code, 200)
        response_data = json.loads(response.content)
        self.assertTrue(response_data["success"])
        self.assertEqual(response_data["stats"]["total_employees"], 3)


class EmployeeModelTestCase(TestCase):
    """Tests pour le modèle Employee"""

    def test_employee_creation(self):
        """Test de création d'un employé"""
        employee = Employee.objects.create(name="Test Employee")
        self.assertEqual(employee.name, "Test Employee")
        self.assertIsNotNone(employee.id)

    def test_employee_str_representation(self):
        """Test de la représentation string de l'employé"""
        employee = Employee.objects.create(name="Test Employee")
        self.assertEqual(str(employee), "Test Employee")

    def test_employee_name_max_length(self):
        """Test de la longueur maximale du nom"""
        # Créer un nom très long
        long_name = "A" * 200
        employee = Employee.objects.create(name=long_name)
        self.assertEqual(len(employee.name), 200)


class EmployeePaginationTestCase(TestCase):
    """Tests pour la pagination des employés"""

    def setUp(self):
        """Créer beaucoup d'employés pour tester la pagination"""
        for i in range(25):
            Employee.objects.create(name=f"Employé {i+1}")

    def test_pagination_first_page(self):
        """Test de la première page de pagination"""
        response = self.client.get(reverse("employee:index"))
        self.assertEqual(response.status_code, 200)

        # Vérifier qu'on a 12 employés par page (défini dans la vue)
        employees = response.context["employees"]
        self.assertEqual(len(employees), 12)

    def test_pagination_second_page(self):
        """Test de la deuxième page de pagination"""
        response = self.client.get(reverse("employee:index"), {"page": 2})
        self.assertEqual(response.status_code, 200)

        employees = response.context["employees"]
        self.assertEqual(len(employees), 12)

    def test_pagination_last_page(self):
        """Test de la dernière page de pagination"""
        response = self.client.get(reverse("employee:index"), {"page": 3})
        self.assertEqual(response.status_code, 200)

        employees = response.context["employees"]
        self.assertEqual(
            len(employees), 1
        )  # 25 total - 24 sur les 2 premières pages = 1
