# LEONI — Gestion Projets

Application Django (web + API REST) pour piloter utilisateurs, sites LEONI, projets et tâches.

## Structure

```
gestion-projets/
├── manage.py
├── requirements.txt
├── .env / .env.example
├── core/                     # config projet
│   ├── settings.py
│   ├── urls.py               # routes web
│   └── api_urls.py           # agrégateur /api/v1/
├── apps/
│   ├── common/               # mixins partagés (AdminRequiredMixin…)
│   ├── accounts/             # auth, users, profil (web)
│   ├── organization/         # départements, postes, géographie
│   │   └── api/              # REST organization
│   └── projects/             # projets & tâches (web)
│       └── api/              # REST projects/tasks
├── templates/
│   ├── layouts/base.html
│   ├── accounts/ projects/ registration/
├── static/css|js/
└── docs/postman/             # collection Postman
```

## Démarrage

```powershell
cd c:\Users\salsa\gestion-projets
.\venv\Scripts\activate
python manage.py migrate
python manage.py seed_departments
python manage.py seed_locations
python manage.py seed_admin
python manage.py runserver
```

XAMPP : démarrer **MySQL** avant.

## Compte admin

- Email : `admin@leoni.com`
- Mot de passe : `Admin@LEONI2026` (voir `.env`)

Page d'accueil = login LEONI : http://127.0.0.1:8000/

## E-mails (Gmail SMTP)

Lorsqu'un projet passe au statut **Archived** (Achevé, 100 %), un e-mail est envoyé automatiquement à chaque membre affecté au projet.

Configurez `.env` (copie de `.env.example`) :

```env
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=salsabil.benammarr@gmail.com
EMAIL_HOST_PASSWORD=votre-mot-de-passe-application-gmail
DEFAULT_FROM_EMAIL=salsabil.benammarr@gmail.com
```

Utilisez un [mot de passe d'application Google](https://myaccount.google.com/apppasswords), pas le mot de passe du compte.

Pour les tests locaux sans envoi réel : `EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend`

## Rôles

| Rôle | Droits |
|------|--------|
| **Admin** | Sidebar : CRUD users, projets, tâches |
| **User** | Navbar : projets actifs (lecture), profil, % avancement sur ses tâches |

## API

Base : `http://127.0.0.1:8000/api/v1/`  
Alias compat : `/api/` → mêmes routes.

Auth : Basic Auth (admin) ou session navigateur.

Collection Postman : `docs/postman/LEONI_Gestion_Projets.postman_collection.json`

Exemples :
- `GET /api/v1/continents/`
- `GET /api/v1/countries/?continent=1`
- `GET /api/v1/locations/?country=1`
- `GET /api/v1/projects/`
- `GET /api/v1/tasks/?project=1`
