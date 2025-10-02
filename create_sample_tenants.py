"""
Script utilitaire pour créer des tenants d'exemple
Usage: python manage.py shell < create_sample_tenants.py
"""

from clients.models import Client, Domain


def create_sample_tenants():
    """Crée quelques tenants d'exemple pour tester l'interface"""

    # Données d'exemple
    sample_tenants = [
        {"name": "Entreprise ABC", "domain": "abc.localhost", "on_trial": True},
        {"name": "Société XYZ", "domain": "xyz.localhost", "on_trial": False},
        {
            "name": "Startup Innovation",
            "domain": "innovation.localhost",
            "on_trial": True,
        },
        {
            "name": "Corporate Solutions",
            "domain": "corporate.localhost",
            "on_trial": False,
        },
    ]

    created_count = 0

    for tenant_data in sample_tenants:
        # Vérifier si le tenant existe déjà
        if not Client.objects.filter(name=tenant_data["name"]).exists():
            # Créer le client
            client = Client.objects.create(
                name=tenant_data["name"], on_trial=tenant_data["on_trial"]
            )

            # Créer le domaine
            Domain.objects.create(
                domain=tenant_data["domain"], tenant=client, is_primary=True
            )

            created_count += 1
            print(f"✓ Tenant créé: {tenant_data['name']} -> {tenant_data['domain']}")
        else:
            print(f"⚠ Tenant existe déjà: {tenant_data['name']}")

    print(f"\n{created_count} nouveaux tenants créés.")


if __name__ == "__main__":
    create_sample_tenants()
