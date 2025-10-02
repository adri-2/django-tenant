from django.db import models
from django.urls import reverse
from django.core.validators import MinLengthValidator


class Employee(models.Model):
    """Modèle représentant un employé dans un tenant spécifique"""

    name = models.CharField(
        max_length=200,
        validators=[
            MinLengthValidator(2, "Le nom doit contenir au moins 2 caractères.")
        ],
        help_text="Nom complet de l'employé",
        verbose_name="Nom complet",
    )

    email = models.EmailField(
        blank=True,
        null=True,
        help_text="Adresse email professionnelle",
        verbose_name="Email",
    )

    position = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Poste ou fonction occupée",
        verbose_name="Poste",
    )

    phone = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        help_text="Numéro de téléphone",
        verbose_name="Téléphone",
    )

    hire_date = models.DateField(
        blank=True,
        null=True,
        help_text="Date d'embauche",
        verbose_name="Date d'embauche",
    )

    is_active = models.BooleanField(
        default=True, help_text="Indique si l'employé est actif", verbose_name="Actif"
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Créé le")

    updated_at = models.DateTimeField(auto_now=True, verbose_name="Modifié le")

    class Meta:
        verbose_name = "Employé"
        verbose_name_plural = "Employés"
        ordering = ["-created_at", "name"]
        indexes = [
            models.Index(fields=["name"]),
            models.Index(fields=["email"]),
            models.Index(fields=["is_active"]),
        ]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        """Retourne l'URL de détail de l'employé"""
        return reverse("employee:employee_detail", kwargs={"employee_id": self.pk})

    def get_initials(self):
        """Retourne les initiales de l'employé"""
        names = self.name.split()
        if len(names) >= 2:
            return f"{names[0][0]}{names[-1][0]}".upper()
        elif len(names) == 1:
            return names[0][:2].upper()
        return "??"

    def get_display_name(self):
        """Retourne le nom d'affichage avec le poste si disponible"""
        if self.position:
            return f"{self.name} - {self.position}"
        return self.name

    @property
    def status_display(self):
        """Retourne l'affichage du statut"""
        return "Actif" if self.is_active else "Inactif"

    @property
    def status_class(self):
        """Retourne la classe CSS pour le statut"""
        return "success" if self.is_active else "secondary"

    def activate(self):
        """Active l'employé"""
        self.is_active = True
        self.save(update_fields=["is_active", "updated_at"])

    def deactivate(self):
        """Désactive l'employé"""
        self.is_active = False
        self.save(update_fields=["is_active", "updated_at"])
