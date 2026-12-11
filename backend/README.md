# TravelHub — Back-end (INF37407, TP1)

Plateforme côté serveur de planification et de gestion de voyages : Django 5.1, PostgreSQL,
Django REST Framework (JWT), Graphene-Django, Open-Meteo (REST) et Countries (GraphQL).

## Installation

Prérequis : Python 3.11+ et PostgreSQL 14+.

```bash
python -m venv venv
venv\Scripts\activate            # Windows
source venv/bin/activate         # macOS / Linux
pip install -r requirements.txt
```

Créer la base dans pgAdmin ou psql :

```sql
CREATE USER travelhub WITH PASSWORD 'travelhub' CREATEDB;
CREATE DATABASE travelhub OWNER travelhub;
```

Configurer l'environnement puis initialiser :

```bash
cp .env.example .env              # Windows : copy .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo        # alice, bob, carla — mot de passe TravelHub2026!
python manage.py runserver
```

`CREATEDB` est nécessaire pour que `python manage.py test` puisse créer la base de test.

## Points d'accès

| URL | Rôle |
|---|---|
| `/swagger/` | Documentation interactive OpenAPI (bouton **Authorize** : `Bearer <access>`) |
| `/redoc/` | Documentation ReDoc |
| `/graphql/` | API GraphQL + interface GraphiQL (en-tête `Authorization` dans l'onglet *Headers*) |
| `/admin/` | Interface d'administration Django |

### API REST

| Méthode | Route | Description |
|---|---|---|
| POST | `/api/auth/register/` | Inscription |
| POST | `/api/auth/token/` | Connexion → jetons `access` et `refresh` |
| POST | `/api/auth/token/refresh/` | Nouveau jeton d'accès (rotation du refresh) |
| POST | `/api/auth/logout/` | Révocation du refresh (liste noire) |
| GET/PATCH | `/api/auth/me/` | Profil |
| GET/POST | `/api/trips/` | Liste (filtres, recherche, tri, pagination) / création (avec `itinerary` optionnel) |
| GET/PUT/PATCH/DELETE | `/api/trips/{id}/` | Détail (destinations, activités, participants) |
| GET | `/api/trips/{id}/summary/` | Coûts par catégorie et par destination, budget restant |
| GET | `/api/trips/stats/` | Statistiques de l'utilisateur |
| POST | `/api/trips/{id}/duplicate/` | Copie complète avec décalage des dates (transaction) |
| POST | `/api/trips/{id}/transfer-ownership/` | Transfert de propriété (transaction) |
| CRUD | `/api/destinations/` | Destinations |
| GET | `/api/destinations/{id}/details/` | **Agrégation** PostgreSQL + Open-Meteo + Countries |
| CRUD | `/api/activities/` | Activités |
| CRUD | `/api/participations/` | Participants et rôles |
| GET | `/api/integrations/geocode/?city=&country=` | Géocodage Open-Meteo |
| GET | `/api/integrations/weather/?latitude=&longitude=` | Météo Open-Meteo |
| GET | `/api/integrations/countries/{code}/` | Pays (Countries GraphQL) |

Exemples de filtres : `?status=planned&status=ongoing`, `?country=france`, `?start_after=2027-01-01`,
`?min_budget=1000`, `?owned=true`, `?search=paris`, `?ordering=-total_cost`.

### Rôles

| Action | Propriétaire | Éditeur | Lecteur | Autre utilisateur |
|---|---|---|---|---|
| Consulter le voyage | oui | oui | oui | 404 |
| Modifier voyage, destinations, activités | oui | oui | 403 | 404 |
| Supprimer le voyage | oui | 403 | 403 | 404 |
| Gérer les participants | oui | 403 | 403 | 404 |
| Quitter le voyage | — | oui | oui | — |

Un utilisateur externe reçoit 404 plutôt que 403 : l'existence d'un voyage n'est pas divulguée.

## Structure

```
config/         paramètres, routes racine, Swagger
accounts/       modèle User personnalisé, inscription, JWT
trips/          modèles, sérialiseurs, ViewSets, filtres, permissions, services (transactions), admin
integrations/   clients Open-Meteo et Countries GraphQL, agrégation, gestion des erreurs
graphql_api/    schéma Graphene : types, requêtes, mutations, vue JWT
docs/           collection Postman
schema.graphql  schéma GraphQL exporté
```

## Tests

```bash
python manage.py test
```

80 tests : modèles et contraintes, CRUD, validation, filtres, permissions (Broken Access Control),
rollback des transactions, services externes simulés (succès, introuvable, panne, erreur GraphQL),
agrégation et API GraphQL.

Postman : importer `docs/TravelHub.postman_collection.json`, exécuter `seed_demo`,
puis lancer la collection dans l'ordre avec le *Collection Runner*.

## Déploiement (bonus)

```bash
cp .env.example .env    # DJANGO_DEBUG=False, nouvelle DJANGO_SECRET_KEY
docker compose up --build
```

Le conteneur applique les migrations, collecte les fichiers statiques et lance Gunicorn.
Sur Render/Railway : base PostgreSQL gérée, variables `DB_*`, `DJANGO_SECRET_KEY`,
`DJANGO_ALLOWED_HOSTS` et `CSRF_TRUSTED_ORIGINS` définies dans le tableau de bord.
