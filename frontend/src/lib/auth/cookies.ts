import { secondsUntilExpiry } from "./jwt";

export const ACCESS_COOKIE = "th_access";
export const REFRESH_COOKIE = "th_refresh";

export function cookieOptions(token: string) {
  return {
    httpOnly: true,
    secure: process.env.NODE_ENV === "production",
    sameSite: "lax" as const,
    path: "/",
    maxAge: secondsUntilExpiry(token),
  };
}
