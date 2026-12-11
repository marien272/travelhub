# TravelHub — Front-end (INF37407, TP2)

Interface Web de TravelHub : Next.js 15 (App Router), React 19, TypeScript, Tailwind CSS 4 et shadcn/ui.
Elle consomme l'API REST et l'API GraphQL du back-end Django (TP1) et stocke les images dans Supabase Storage.

## Démarrage local

Prérequis : Node.js 20+, le back-end Django lancé sur `http://127.0.0.1:8000`.

```bash
npm install
cp .env.example .env.local      # Windows : copy .env.example .env.local
# remplir TRAVELHUB_API_URL=http://127.0.0.1:8000 (+ Supabase pour les images)
npm run dev                      # http://localhost:3000
```

Comptes de démonstration (après `python manage.py seed_demo` côté Django) :
`alice`, `bob`, `carla` — mot de passe `TravelHub2026!`.

## Scripts

| Commande | Rôle |
|---|---|
| `npm run dev` | serveur de développement |
| `npm run build` | build de production |
| `npm start` | servir le build |
| `npm test` | tests Vitest + React Testing Library |
| `npm run lint` | ESLint |
| `npm run typecheck` | vérification TypeScript |

## Variables d'environnement

| Variable | Côté | Rôle |
|---|---|---|
| `TRAVELHUB_API_URL` | serveur | URL du back-end Django |
| `SUPABASE_URL` | serveur | URL du projet Supabase |
| `SUPABASE_SERVICE_ROLE_KEY` | serveur | clé service_role (jamais exposée au navigateur) |
| `SUPABASE_BUCKET` | serveur | nom du bucket (`travelhub-images`) |

Aucune variable n'est préfixée `NEXT_PUBLIC_` : le navigateur ne parle qu'au serveur Next.js.

## Structure

```
src/
  app/                     pages (App Router)
    (auth)/login, register  pages publiques de connexion
    (app)/dashboard         tableau de bord (protégé)
    (app)/trips/...         voyages, détail, édition, destinations
    countries/[code]        fiche pays publique (ISR)
    api/upload              route serveur : envoi d'image vers Supabase
    api/destinations/[id]/details  route serveur : météo + pays (CSR)
  actions/                 Server Actions (REST pour les voyages, GraphQL pour destinations/activités)
  components/              composants réutilisables (ui = shadcn/ui)
  hooks/                   hook de soumission de formulaire
  lib/api                  clients REST et GraphQL, gestion des erreurs
  lib/auth                 cookies httpOnly et décodage JWT
  lib/validation.ts        schémas Zod partagés client/serveur
  middleware.ts            protection des routes et renouvellement du jeton
  types/                   types TypeScript des données TravelHub
supabase/storage.sql       création du bucket
```

## Supabase

1. Créer un projet sur supabase.com.
2. SQL Editor → coller `supabase/storage.sql` → Run.
3. Project Settings → API : copier l'URL du projet et la clé `service_role` dans `.env.local`.
