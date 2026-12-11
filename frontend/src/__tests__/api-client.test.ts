import { describe, expect, it, vi } from "vitest";

import { apiRequest, graphqlRequest, mutationErrors } from "@/lib/api/client";
import { ApiError, parseFieldErrors } from "@/lib/api/errors";

function jsonResponse(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });
}

describe("client de l'API REST", () => {
  it("envoie le jeton JWT et renvoie les données (appel d'API simulé)", async () => {
    const fetchMock = vi.fn().mockResolvedValue(jsonResponse({ count: 1, results: [{ id: 7, title: "Japon" }] }));
    vi.stubGlobal("fetch", fetchMock);

    const data = await apiRequest<{ count: number }>("http://api.test", "/api/trips/?status=planned", { token: "abc" });

    expect(data.count).toBe(1);
    const [url, init] = fetchMock.mock.calls[0];
    expect(url).toBe("http://api.test/api/trips/?status=planned");
    expect(init.method).toBe("GET");
    expect(init.headers.Authorization).toBe("Bearer abc");
  });

  it("transforme une réponse 403 en ApiError lisible (cas d'erreur)", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(jsonResponse({ detail: "Vous n'avez pas les droits nécessaires sur ce voyage." }, 403)));

    const error = (await apiRequest("http://api.test", "/api/trips/1/", { method: "DELETE", token: "abc" }).catch((e) => e)) as ApiError;

    expect(error).toBeInstanceOf(ApiError);
    expect(error.status).toBe(403);
    expect(error.message).toBe("Vous n'avez pas les droits nécessaires sur ce voyage.");
  });

  it("récupère les erreurs de champs d'une réponse 400", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(jsonResponse({ end_date: ["Date invalide."] }, 400)));

    const error = (await apiRequest("http://api.test", "/api/trips/", { method: "POST", body: {} }).catch((e) => e)) as ApiError;

    expect(error.status).toBe(400);
    expect(error.fieldErrors).toEqual({ end_date: ["Date invalide."] });
  });

  it("signale un serveur injoignable", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("fetch failed")));

    const error = (await apiRequest("http://api.test", "/api/trips/").catch((e) => e)) as ApiError;

    expect(error.status).toBe(0);
    expect(error.message).toMatch(/Impossible de joindre le serveur/);
  });

  it("aplatit les erreurs imbriquées de Django REST Framework", () => {
    expect(parseFieldErrors({ "itinerary[0]": { arrival_date: ["Hors du voyage."] }, detail: "x" })).toEqual({
      "itinerary[0].arrival_date": ["Hors du voyage."],
    });
  });
});

describe("client de l'API GraphQL", () => {
  it("envoie la requête et ses variables", async () => {
    const fetchMock = vi.fn().mockResolvedValue(jsonResponse({ data: { destinations: [{ id: "1", city: "Paris" }] } }));
    vi.stubGlobal("fetch", fetchMock);

    const data = await graphqlRequest<{ destinations: { city: string }[] }>(
      "http://api.test",
      "query($tripId: ID) { destinations(tripId: $tripId) { id city } }",
      { tripId: "4" },
      "abc",
    );

    expect(data.destinations[0].city).toBe("Paris");
    const body = JSON.parse(fetchMock.mock.calls[0][1].body);
    expect(body.variables).toEqual({ tripId: "4" });
    expect(fetchMock.mock.calls[0][0]).toBe("http://api.test/graphql/");
  });

  it("convertit une erreur GraphQL de permission en 403", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(jsonResponse({ data: null, errors: [{ message: "Vous n'avez pas le droit de modifier ce voyage." }] })),
    );

    const error = (await graphqlRequest("http://api.test", "mutation { x }").catch((e) => e)) as ApiError;

    expect(error.status).toBe(403);
    expect(error.message).toBe("Vous n'avez pas le droit de modifier ce voyage.");
  });

  it("convertit la liste errors d'une mutation en erreurs de champs", () => {
    expect(mutationErrors([{ field: "date", messages: ["Hors des dates."] }])).toEqual({ date: ["Hors des dates."] });
  });
});
