import "server-only";

import { cookies } from "next/headers";

import { ACCESS_COOKIE, REFRESH_COOKIE, cookieOptions } from "./cookies";

export async function getAccessToken() {
  return (await cookies()).get(ACCESS_COOKIE)?.value;
}

export async function getRefreshToken() {
  return (await cookies()).get(REFRESH_COOKIE)?.value;
}

export async function setSession(access: string, refresh: string) {
  const store = await cookies();
  store.set(ACCESS_COOKIE, access, cookieOptions(access));
  store.set(REFRESH_COOKIE, refresh, cookieOptions(refresh));
}

export async function clearSession() {
  const store = await cookies();
  store.delete(ACCESS_COOKIE);
  store.delete(REFRESH_COOKIE);
}
