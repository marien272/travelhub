import "server-only";

import { createClient } from "@supabase/supabase-js";

export const IMAGE_BUCKET = process.env.SUPABASE_BUCKET ?? "travelhub-images";
export const MAX_IMAGE_SIZE = 5 * 1024 * 1024;
export const IMAGE_TYPES: Record<string, string> = {
  "image/jpeg": "jpg",
  "image/png": "png",
  "image/webp": "webp",
};

export function getSupabaseAdmin() {
  const url = process.env.SUPABASE_URL;
  const key = process.env.SUPABASE_SERVICE_ROLE_KEY;
  if (!url || !key) {
    throw new Error("Supabase n'est pas configuré (SUPABASE_URL et SUPABASE_SERVICE_ROLE_KEY).");
  }
  return createClient(url, key, { auth: { persistSession: false, autoRefreshToken: false } });
}
