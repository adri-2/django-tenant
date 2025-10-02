from django.test import TestCase, Client as TestClient
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Client, Domain
import json


class TenantViewsTestCase(TestCase):
    """Tests pour les vues de gestion des tenants"""

    def setUp(self):
        """Configuration initiale pour les tests"""
        self.client = TestClient()
        self.user = User.objects.create_user(
            username="testuser", email="test@example.com", password="testpass123"
        )

        # Créer un tenant d'exemple
        self.test_tenant = Client.objects.create(name="Test Tenant", on_trial=True)
        self.test_domain = Domain.objects.create(
            domain="test.localhost", tenant=self.test_tenant, is_primary=True
        )

    def test_tenant_list_view(self):
        """Test de la vue liste des tenants"""
        response = self.client.get(reverse("clients:tenant_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Tenant")
        self.assertContains(response, "test.localhost")

    def test_tenant_create_view_get(self):
        """Test de l'affichage du formulaire de création"""
        response = self.client.get(reverse("clients:create_tenant"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Créer un nouveau Tenant")

    def test_tenant_create_view_post_valid(self):
        """Test de création d'un tenant avec des données valides"""
        data = {
            "name": "Nouveau Tenant",
            "on_trial": True,
            "domain": "nouveau.localhost",
        }
        response = self.client.post(reverse("clients:create_tenant"), data)

        # Vérifier la redirection après création
        self.assertEqual(response.status_code, 302)

        # Vérifier que le tenant a été créé
        self.assertTrue(Client.objects.filter(name="Nouveau Tenant").exists())

        # Vérifier que le domaine a été créé
        tenant = Client.objects.get(name="Nouveau Tenant")
        self.assertTrue(
            Domain.objects.filter(domain="nouveau.localhost", tenant=tenant).exists()
        )

    def test_tenant_create_view_post_invalid(self):
        """Test de création avec des données invalides"""
        data = {"name": "", "domain": "invalid..domain"}  # Nom vide  # Domaine invalide
        response = self.client.post(reverse("clients:create_tenant"), data)

        # Doit rester sur la même page avec des erreurs
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response, "form", "name", "This field is required.")

    def test_tenant_detail_view(self):
        """Test de la vue détail d'un tenant"""
        response = self.client.get(
            reverse("clients:tenant_detail", args=[self.test_tenant.id])
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.test_tenant.name)
        self.assertContains(response, self.test_domain.domain)

    def test_tenant_detail_view_not_found(self):
        """Test avec un tenant inexistant"""
        response = self.client.get(reverse("clients:tenant_detail", args=[99999]))
        self.assertEqual(response.status_code, 302)  # Redirection

    def test_delete_tenant_view(self):
        """Test de suppression d'un tenant"""
        tenant_id = self.test_tenant.id
        response = self.client.post(reverse("clients:delete_tenant", args=[tenant_id]))

        # Vérifier la redirection
        self.assertEqual(response.status_code, 302)

        # Vérifier que le tenant a été supprimé
        self.assertFalse(Client.objects.filter(id=tenant_id).exists())

    def test_api_create_tenant_valid(self):
        """Test de l'API de création de tenant avec des données valides"""
        data = {"name": "API Tenant", "domain": "api.localhost", "on_trial": False}
        response = self.client.post(
            reverse("clients:api_create_tenant"),
            data=json.dumps(data),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        response_data = json.loads(response.content)
        self.assertTrue(response_data["success"])
        self.assertEqual(response_data["tenant_name"], "API Tenant")

        # Vérifier que le tenant a été créé
        self.assertTrue(Client.objects.filter(name="API Tenant").exists())

    def test_api_create_tenant_invalid(self):
        """Test de l'API avec des données invalides"""
        data = {"name": "", "domain": "api.localhost"}  # Nom manquant
        response = self.client.post(
            reverse("clients:api_create_tenant"),
            data=json.dumps(data),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
        response_data = json.loads(response.content)
        self.assertFalse(response_data["success"])

    def test_api_create_tenant_duplicate_domain(self):
        """Test avec un domaine déjà existant"""
        data = {
            "name": "Duplicate Tenant",
            "domain": "test.localhost",  # Domaine déjà utilisé
        }
        response = self.client.post(
            reverse("clients:api_create_tenant"),
            data=json.dumps(data),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 500)
        response_data = json.loads(response.content)
        self.assertFalse(response_data["success"])


class TenantModelTestCase(TestCase):
    """Tests pour les modèles Client et Domain"""

    def test_client_creation(self):
        """Test de création d'un client"""
        client = Client.objects.create(name="Test Client", on_trial=True)
        self.assertEqual(client.name, "Test Client")
        self.assertTrue(client.on_trial)
        self.assertIsNotNone(client.created_on)

    def test_domain_creation(self):
        """Test de création d'un domaine"""
        client = Client.objects.create(name="Test Client")
        domain = Domain.objects.create(
            domain="test.example.com", tenant=client, is_primary=True
        )
        self.assertEqual(domain.domain, "test.example.com")
        self.assertEqual(domain.tenant, client)
        self.assertTrue(domain.is_primary)

    def test_client_str_representation(self):
        """Test de la représentation string du client"""
        client = Client.objects.create(name="Test Client")
        # Le modèle TenantMixin devrait avoir une méthode __str__
        self.assertIsNotNone(str(client))
