"""
Script pour créer des employés d'exemple dans l'application employee
Usage: python manage.py shell < create_sample_employees.py
"""

from employee.models import Employee
from datetime import date, timedelta
import random


def create_sample_employees():
    """Crée des employés d'exemple pour tester l'interface"""

    # Données d'exemple
    sample_employees = [
        {
            "name": "Jean Dupont",
            "email": "jean.dupont@company.com",
            "position": "Développeur Senior",
            "phone": "+33 1 23 45 67 89",
            "hire_date": date.today() - timedelta(days=365),
            "is_active": True,
        },
        {
            "name": "Marie Martin",
            "email": "marie.martin@company.com",
            "position": "Chef de Projet",
            "phone": "+33 1 23 45 67 90",
            "hire_date": date.today() - timedelta(days=730),
            "is_active": True,
        },
        {
            "name": "Pierre Durand",
            "email": "pierre.durand@company.com",
            "position": "Designer UX/UI",
            "phone": "+33 1 23 45 67 91",
            "hire_date": date.today() - timedelta(days=180),
            "is_active": True,
        },
        {
            "name": "Sophie Bernard",
            "email": "sophie.bernard@company.com",
            "position": "Développeuse Frontend",
            "phone": "+33 1 23 45 67 92",
            "hire_date": date.today() - timedelta(days=90),
            "is_active": True,
        },
        {
            "name": "Alexandre Moreau",
            "email": "alexandre.moreau@company.com",
            "position": "DevOps Engineer",
            "phone": "+33 1 23 45 67 93",
            "hire_date": date.today() - timedelta(days=450),
            "is_active": True,
        },
        {
            "name": "Claire Dubois",
            "email": "claire.dubois@company.com",
            "position": "Product Manager",
            "phone": "+33 1 23 45 67 94",
            "hire_date": date.today() - timedelta(days=600),
            "is_active": False,  # Employée inactive pour tester les filtres
        },
        {
            "name": "Thomas Lefebvre",
            "email": "thomas.lefebvre@company.com",
            "position": "Développeur Backend",
            "phone": "+33 1 23 45 67 95",
            "hire_date": date.today() - timedelta(days=30),
            "is_active": True,
        },
        {
            "name": "Amélie Rousseau",
            "email": "amelie.rousseau@company.com",
            "position": "QA Engineer",
            "phone": "+33 1 23 45 67 96",
            "hire_date": date.today() - timedelta(days=210),
            "is_active": True,
        },
    ]

    created_count = 0
    updated_count = 0

    for emp_data in sample_employees:
        # Vérifier si l'employé existe déjà (par nom)
        employee, created = Employee.objects.get_or_create(
            name=emp_data["name"], defaults=emp_data
        )

        if created:
            created_count += 1
            print(f"✓ Employé créé: {emp_data['name']} - {emp_data['position']}")
        else:
            # Mettre à jour les informations si l'employé existe déjà
            for field, value in emp_data.items():
                if field != "name":  # Ne pas mettre à jour le nom
                    setattr(employee, field, value)
            employee.save()
            updated_count += 1
            print(f"⚠ Employé mis à jour: {emp_data['name']}")

    print(f"\n{created_count} nouveaux employés créés.")
    print(f"{updated_count} employés mis à jour.")
    print(f"Total d'employés dans la base: {Employee.objects.count()}")

    # Statistiques
    active_count = Employee.objects.filter(is_active=True).count()
    inactive_count = Employee.objects.filter(is_active=False).count()

    print(f"\nStatistiques:")
    print(f"- Employés actifs: {active_count}")
    print(f"- Employés inactifs: {inactive_count}")

    # Afficher les postes uniques
    positions = Employee.objects.values_list("position", flat=True).distinct()
    positions = [p for p in positions if p]  # Exclure les valeurs nulles
    print(f"- Postes différents: {len(positions)}")
    for position in sorted(positions):
        count = Employee.objects.filter(position=position).count()
        print(f"  • {position}: {count} employé(s)")


if __name__ == "__main__":
    create_sample_employees()
