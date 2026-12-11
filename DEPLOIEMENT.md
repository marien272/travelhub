# Guide de déploiement et de collaboration — TravelHub TP2

Ordre à suivre : **1. GitHub → 2. Supabase → 3. Render (back-end) → 4. Vercel (front-end) → 5. Vérification.**
Compter environ 45 minutes la première fois.

---

## 1. GitHub : dépôt commun et pull requests

L'énoncé demande des commits des **deux** membres, des branches et quelques pull requests.

### Marien : créer le dépôt

```bash
cd travelhub                      # dossier qui contient backend/ et frontend/
git init -b main
git add .
git commit -m "Initialisation : back-end TP1 et structure du front-end"
```

Sur github.com : **New repository** → `travelhub` → *Private* → **Create**, puis :

```bash
git remote add origin https://github.com/marien272/travelhub.git
git push -u origin main
```

Inviter Léa : **Settings → Collaborators → Add people**.

Protéger `main` (recommandé) : **Settings → Branches → Add rule** → `main` → cocher *Require a pull request before merging*.

### Léa : récupérer le dépôt

```bash
git clone https://github.com/marien272/travelhub.git
cd travelhub
```

### Travailler avec des branches (les deux)

Une branche par fonctionnalité, puis une pull request :

```bash
git switch main && git pull
git switch -c feature/destinations      # nom de la fonctionnalité
# … modifier les fichiers …
git add .
git commit -m "Ajout du formulaire de destination (GraphQL)"
git push -u origin feature/destinations
```

Sur GitHub : **Compare & pull request** → l'autre membre relit → **Merge**.
Le workflow `.github/workflows/ci.yml` lance automatiquement les tests du back-end et du front-end sur chaque PR.

Répartition suggérée des PR (chacun en ouvre au moins deux) :

| Branche | Responsable | Contenu |
|---|---|---|
| `feature/auth` | Marien | middleware, connexion, inscription |
| `feature/trips` | Léa | liste, détail, formulaire de voyage (REST) |
| `feature/destinations-graphql` | Marien | destinations et activités (GraphQL) |
| `feature/supabase-images` | Léa | route `/api/upload`, composant d'envoi d'image |
| `feature/tests` | les deux | tests Vitest |
| `docs/rapport` | les deux | rapport et captures |

> Chacun configure son nom avant son premier commit :
> `git config --global user.name "Léa Bikassa"` et `git config --global user.email "adresse@exemple.com"`.

---

## 2. Supabase : bucket d'images

1. https://supabase.com → **New project** → nom `travelhub`, région *Canada (Central)* ou *US East*, mot de passe au choix → **Create**.
2. **SQL Editor → New query** → coller le contenu de `frontend/supabase/storage.sql` → **Run**.
   Vérifier dans **Storage** que le bucket `travelhub-images` existe et qu'il est *Public*.
3. **Project Settings → API Keys** :
   - *Project URL* → `SUPABASE_URL`
   - clé `service_role` (ou *secret key*) → `SUPABASE_SERVICE_ROLE_KEY`

⚠️ La clé `service_role` donne tous les droits : elle va **uniquement** dans `.env.local` et dans Vercel, jamais dans le code ni dans une variable `NEXT_PUBLIC_`.

Test en local : remplir ces deux variables dans `frontend/.env.local`, relancer `npm run dev`, ouvrir un voyage → **Image de couverture**.

---

## 3. Render : back-end Django + PostgreSQL

Le fichier `render.yaml` (racine du dépôt) décrit la base et le service web.

1. https://render.com → se connecter avec GitHub.
2. **New → Blueprint** → choisir le dépôt `travelhub` → Render lit `render.yaml`.
3. Remplir les variables demandées :

| Variable | Valeur |
|---|---|
| `CORS_ALLOWED_ORIGINS` | `https://travelhub-xxx.vercel.app` (à compléter après l'étape 4) |
| `CORS_ALLOWED_ORIGIN_REGEXES` | `^https://travelhub-.*\.vercel\.app$` (prévisualisations Vercel) |
| `CSRF_TRUSTED_ORIGINS` | `https://travelhub-api.onrender.com` |
| `DJANGO_SUPERUSER_USERNAME` | `admin` |
| `DJANGO_SUPERUSER_EMAIL` | votre courriel |
| `DJANGO_SUPERUSER_PASSWORD` | un mot de passe solide |

4. **Apply**. Le script `backend/build.sh` installe les dépendances, applique les migrations, crée les données de démonstration (`SEED_DEMO=1`) et le compte admin.
5. Vérifier : `https://travelhub-api.onrender.com/swagger/` doit s'afficher.

> Le plan gratuit met le service en veille après 15 minutes sans visite : la première requête peut prendre ~50 secondes. Ouvrez l'URL Swagger une minute avant d'enregistrer la vidéo.

---

## 4. Vercel : front-end Next.js

1. https://vercel.com → **Add New → Project** → importer le dépôt `travelhub`.
2. **Root Directory** : `frontend` (Framework : Next.js, détecté automatiquement).
3. **Environment Variables** :

| Variable | Valeur |
|---|---|
| `TRAVELHUB_API_URL` | `https://travelhub-api.onrender.com` |
| `SUPABASE_URL` | URL du projet Supabase |
| `SUPABASE_SERVICE_ROLE_KEY` | clé service_role |
| `SUPABASE_BUCKET` | `travelhub-images` |

4. **Deploy**. Noter l'URL obtenue (ex. `https://travelhub-xxx.vercel.app`).
5. Retourner sur Render → service `travelhub-api` → **Environment** → mettre cette URL dans `CORS_ALLOWED_ORIGINS` → **Save** (redéploiement automatique).

Chaque `git push` sur `main` redéploie automatiquement Vercel et Render ; chaque PR obtient une URL de prévisualisation Vercel.

---

## 5. Vérification de la version déployée

- [ ] `https://…vercel.app` affiche la page d'accueil.
- [ ] Connexion avec `alice` / `TravelHub2026!` → tableau de bord.
- [ ] Création, modification et suppression d'un voyage.
- [ ] Ajout d'une destination et d'une activité.
- [ ] Page d'une destination : météo et pays s'affichent.
- [ ] Envoi d'une image → visible dans la page et dans Supabase → Storage.
- [ ] `https://…vercel.app/countries/FR` affiche la fiche pays.
- [ ] Déconnexion → `/dashboard` redirige vers `/login`.

Mettre les deux URL (Vercel et Render) dans le rapport et dans la vidéo.

---

## Remise (15 décembre 2026, 23 h)

- ZIP du code **sans** `.env`, `.env.local`, `node_modules`, `.next` ni `venv` (le `.env.example` est inclus).
- Rapport PDF (modèle LaTeX).
- Vidéo de 5 à 10 minutes (OBS) montrant les fonctionnalités **et** la version déployée.
