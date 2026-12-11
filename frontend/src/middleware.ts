import { NextResponse, type NextRequest } from "next/server";

import { ACCESS_COOKIE, REFRESH_COOKIE, cookieOptions } from "@/lib/auth/cookies";
import { isTokenExpired } from "@/lib/auth/jwt";
import { API_URL } from "@/lib/config";

const PROTECTED_PATHS = ["/dashboard", "/trips"];
const GUEST_PATHS = ["/login", "/register"];

function matches(pathname: string, paths: string[]) {
  return paths.some((path) => pathname === path || pathname.startsWith(`${path}/`));
}

function redirectToLogin(request: NextRequest, reason?: string) {
  const url = new URL("/login", request.url);
  url.searchParams.set("next", request.nextUrl.pathname + request.nextUrl.search);
  if (reason) url.searchParams.set("reason", reason);
  const response = NextResponse.redirect(url);
  response.cookies.delete(ACCESS_COOKIE);
  response.cookies.delete(REFRESH_COOKIE);
  return response;
}

async function refreshTokens(refresh: string) {
  try {
    const response = await fetch(`${API_URL}/api/auth/token/refresh/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh }),
      cache: "no-store",
    });
    if (!response.ok) return null;
    const data = (await response.json()) as { access: string; refresh?: string };
    return { access: data.access, refresh: data.refresh ?? refresh };
  } catch {
    return null;
  }
}

export async function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;
  const access = request.cookies.get(ACCESS_COOKIE)?.value;
  const refresh = request.cookies.get(REFRESH_COOKIE)?.value;
  const hasValidAccess = !isTokenExpired(access);

  if (matches(pathname, GUEST_PATHS)) {
    return hasValidAccess ? NextResponse.redirect(new URL("/dashboard", request.url)) : NextResponse.next();
  }

  if (!matches(pathname, PROTECTED_PATHS) || hasValidAccess) {
    return NextResponse.next();
  }

  if (!refresh || isTokenExpired(refresh, 0)) {
    return redirectToLogin(request, access || refresh ? "expired" : undefined);
  }

  const isPrefetch = request.headers.get("next-router-prefetch") === "1" || request.headers.get("purpose") === "prefetch";
  if (isPrefetch) {
    return new NextResponse(null, { status: 204 });
  }

  const tokens = await refreshTokens(refresh);
  if (!tokens) {
    return redirectToLogin(request, "expired");
  }

  request.cookies.set(ACCESS_COOKIE, tokens.access);
  request.cookies.set(REFRESH_COOKIE, tokens.refresh);
  const response = NextResponse.next({ request: { headers: request.headers } });
  response.cookies.set(ACCESS_COOKIE, tokens.access, cookieOptions(tokens.access));
  response.cookies.set(REFRESH_COOKIE, tokens.refresh, cookieOptions(tokens.refresh));
  return response;
}

export const config = {
  matcher: ["/dashboard/:path*", "/trips/:path*", "/login", "/register"],
};
