from django import forms
from django.core.validators import RegexValidator
from .models import Client, Domain


class ClientCreationForm(forms.ModelForm):
    """Formulaire pour créer un nouveau client (tenant)"""

    class Meta:
        model = Client
        fields = ["name", "on_trial"]
        widgets = {
            "name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Nom du tenant",
                    "required": True,
                }
            ),
            "on_trial": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
        labels = {"name": "Nom du tenant", "on_trial": "En période d'essai"}

    def clean_name(self):
        name = self.cleaned_data.get("name")
        if name:
            # Vérifier que le nom n'existe pas déjà
            if Client.objects.filter(name__iexact=name).exists():
                raise forms.ValidationError("Un tenant avec ce nom existe déjà.")

            # Validation supplémentaire du nom
            if len(name) < 3:
                raise forms.ValidationError(
                    "Le nom doit contenir au moins 3 caractères."
                )

        return name


class DomainCreationForm(forms.ModelForm):
    """Formulaire pour créer un nouveau domaine"""

    # Validator pour le format du domaine
    domain_validator = RegexValidator(
        regex=r"^[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?)*$",
        message="Format de domaine invalide. Exemple: monsite.com ou sous-domaine.monsite.com",
    )

    domain = forms.CharField(
        validators=[domain_validator],
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "exemple.com ou tenant.monsite.com",
                "required": True,
            }
        ),
        label="Domaine",
        help_text="Entrez le domaine qui sera utilisé pour accéder à ce tenant",
    )

    class Meta:
        model = Domain
        fields = ["domain"]

    def clean_domain(self):
        domain = self.cleaned_data.get("domain")
        if domain:
            # Normaliser le domaine (en minuscules)
            domain = domain.lower().strip()

            # Vérifier que le domaine n'existe pas déjà
            if Domain.objects.filter(domain__iexact=domain).exists():
                raise forms.ValidationError(
                    "Ce domaine est déjà utilisé par un autre tenant."
                )

            # Vérifications supplémentaires
            if domain.startswith(".") or domain.endswith("."):
                raise forms.ValidationError(
                    "Le domaine ne peut pas commencer ou se terminer par un point."
                )

            if ".." in domain:
                raise forms.ValidationError(
                    "Le domaine ne peut pas contenir deux points consécutifs."
                )

        return domain


class TenantSearchForm(forms.Form):
    """Formulaire de recherche pour les tenants"""

    search = forms.CharField(
        required=False,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Rechercher par nom ou domaine...",
            }
        ),
        label="Recherche",
    )

    on_trial = forms.ChoiceField(
        required=False,
        choices=[("", "Tous"), ("True", "En essai"), ("False", "Payant")],
        widget=forms.Select(attrs={"class": "form-select"}),
        label="Statut",
    )
