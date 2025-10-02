# Gestion des Tenants - Documentation

Ce module fournit une interface complète pour créer et gérer des tenants dans une application Django multi-tenant utilisant `django-tenants`.

## Fonctionnalités

### 1. Interface Web

#### Liste des Tenants (`/tenants/`)

- Affiche tous les tenants existants avec leurs informations
- Permet de rechercher par nom ou domaine
- Filtrage par statut (essai/payant)
- Statistiques en temps réel
- Pagination automatique

#### Création de Tenant (`/tenants/create/`)

- Formulaire pour créer un nouveau tenant
- Validation des données côté client et serveur
- Création automatique du domaine associé
- Gestion des erreurs avec messages utilisateur

#### Détails du Tenant (`/tenants/<id>/`)

- Affichage détaillé d'un tenant spécifique
- Liste des domaines associés
- Actions disponibles (modification, suppression)

### 2. API REST

#### Création via API (`/api/tenants/create/`)

```json
POST /api/tenants/create/
Content-Type: application/json

{
    "name": "Mon Tenant",
    "domain": "montenant.localhost",
    "on_trial": true
}
```

Réponse succès :

```json
{
  "success": true,
  "tenant_id": 1,
  "tenant_name": "Mon Tenant",
  "domain": "montenant.localhost",
  "message": "Tenant créé avec succès"
}
```

## Installation et Configuration

### 1. URLs

Les URLs sont déjà configurées dans `clients/urls.py` et incluses dans `urls_public.py`.

### 2. Templates

Les templates Bootstrap sont fournis dans `clients/templates/clients/` :

- `base.html` : Template de base
- `tenant_list.html` : Liste des tenants
- `create_tenant.html` : Formulaire de création
- `tenant_detail.html` : Détails d'un tenant

### 3. Formulaires

Deux formulaires sont disponibles dans `clients/forms.py` :

- `ClientCreationForm` : Création d'un client/tenant
- `DomainCreationForm` : Création d'un domaine
- `TenantSearchForm` : Recherche et filtrage

## Utilisation

### Créer des tenants d'exemple

```bash
python manage.py shell < create_sample_tenants.py
```

### Accéder à l'interface

1. Démarrer le serveur : `python manage.py runserver`
2. Aller sur `http://localhost:8000/tenants/`
3. Utiliser l'interface pour créer et gérer les tenants

### Tests

Exécuter les tests :

```bash
python manage.py test clients
```

## Vues Disponibles

### Classes-Based Views

#### `TenantCreateView`

- **Type** : `CreateView`
- **Template** : `clients/create_tenant.html`
- **Fonction** : Création de tenants avec validation
- **Redirect** : `clients:tenant_list` après succès

#### `TenantListView`

- **Type** : `ListView`
- **Template** : `clients/tenant_list.html`
- **Fonction** : Liste paginée des tenants
- **Context** : `tenants` (QuerySet des tenants)

### Function-Based Views

#### `tenant_detail(request, tenant_id)`

- **Template** : `clients/tenant_detail.html`
- **Fonction** : Affichage détaillé d'un tenant
- **Context** : `tenant`, `domains`

#### `delete_tenant(request, tenant_id)`

- **Méthode** : POST uniquement
- **Fonction** : Suppression d'un tenant
- **Redirect** : `clients:tenant_list`

#### `create_tenant_api(request)`

- **Méthode** : POST uniquement
- **Content-Type** : `application/json`
- **Fonction** : API de création de tenant
- **Response** : JSON avec statut et données

## Validation et Sécurité

### Validation des Formulaires

- **Nom du tenant** : Minimum 3 caractères, unicité
- **Domaine** : Format valide, unicité, normalisation

### Gestion des Erreurs

- Messages d'erreur contextuels
- Validation côté client avec JavaScript
- Gestion des exceptions dans les vues
- Retour JSON structuré pour l'API

### Sécurité

- Protection CSRF sur tous les formulaires
- Validation des données d'entrée
- Sanitisation des domaines
- Gestion sécurisée des suppressions

## Personnalisation

### Ajouter des champs

1. Modifier le modèle `Client` dans `models.py`
2. Créer une migration : `python manage.py makemigrations`
3. Mettre à jour les formulaires dans `forms.py`
4. Adapter les templates

### Modifier l'interface

- Les templates utilisent Bootstrap 5
- Les classes CSS peuvent être personnalisées
- JavaScript pour les interactions dynamiques

### Étendre l'API

- Ajouter de nouvelles vues API dans `views.py`
- Configurer les URLs correspondantes
- Utiliser Django REST Framework pour plus de fonctionnalités

## Dépannage

### Erreurs communes

1. **Erreur de migration** : Vérifier la configuration de la base de données
2. **Template non trouvé** : Vérifier `TEMPLATES` dans `settings.py`
3. **URL non résolue** : Vérifier la configuration des URLs

### Logs et Debug

- Activer `DEBUG = True` en développement
- Utiliser les logs Django pour traquer les erreurs
- Vérifier les permissions de base de données

## Performance

### Optimisations

- Utilisation de `select_related()` et `prefetch_related()`
- Pagination automatique des listes
- Indexation des champs de recherche

### Monitoring

- Statistiques en temps réel sur le dashboard
- Possibilité d'ajouter des métriques personnalisées
