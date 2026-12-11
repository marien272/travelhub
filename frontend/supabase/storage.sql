-- À exécuter une fois dans Supabase : SQL Editor > New query > Run
-- Crée le bucket public « travelhub-images » (lecture publique, 5 Mo max, images seulement).
-- L'écriture passe uniquement par la route serveur Next.js /api/upload avec la clé service_role.
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values (
  'travelhub-images',
  'travelhub-images',
  true,
  5242880,
  array['image/jpeg', 'image/png', 'image/webp']
)
on conflict (id) do update
set public = excluded.public,
    file_size_limit = excluded.file_size_limit,
    allowed_mime_types = excluded.allowed_mime_types;
