export interface JwtPayload {
  exp?: number;
  user_id?: string | number;
  token_type?: string;
}

export function decodeJwt(token: string): JwtPayload | null {
  const parts = token.split(".");
  if (parts.length !== 3) return null;
  try {
    const base64 = parts[1].replace(/-/g, "+").replace(/_/g, "/");
    const padded = base64 + "=".repeat((4 - (base64.length % 4)) % 4);
    return JSON.parse(atob(padded)) as JwtPayload;
  } catch {
    return null;
  }
}

export function isTokenExpired(token: string | undefined, marginSeconds = 30) {
  if (!token) return true;
  const payload = decodeJwt(token);
  if (!payload?.exp) return true;
  return payload.exp - marginSeconds <= Date.now() / 1000;
}

export function secondsUntilExpiry(token: string) {
  const exp = decodeJwt(token)?.exp ?? 0;
  return Math.max(Math.floor(exp - Date.now() / 1000), 0);
}
