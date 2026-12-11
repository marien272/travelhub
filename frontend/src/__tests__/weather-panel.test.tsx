import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { WeatherPanel } from "@/components/destinations/weather-panel";

const details = {
  location: { latitude: 48.85, longitude: 2.35 },
  weather: {
    timezone: "Europe/Paris",
    period: "sejour",
    note: null,
    current: { time: "", temperature: 12.4, feels_like: 10, humidity: 70, precipitation: 0, wind_speed: 14, conditions: "Couvert" },
    daily: [
      { date: "2027-05-02", conditions: "Pluie faible", temperature_max: 16, temperature_min: 9, precipitation: 2, precipitation_probability: 60, wind_speed_max: 20 },
    ],
  },
  country: {
    code: "FR", name: "France", native_name: "France", capital: "Paris", emoji: "🇫🇷", phone_prefix: "33",
    continent: { name: "Europe" }, currency: "EUR", currencies: ["EUR"], languages: [{ code: "fr", name: "French" }],
  },
  summary: { city: "Paris", country: "France", flag: "🇫🇷", capital: "Paris", continent: "Europe", currency: "EUR", languages: ["French"], timezone: "Europe/Paris", current_temperature: 12.4, current_conditions: "Couvert", stay_days: 6 },
  sources: {},
  errors: {},
};

describe("WeatherPanel (rendu côté client)", () => {
  it("charge puis affiche la météo et le pays", async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response(JSON.stringify(details), { status: 200 }));
    vi.stubGlobal("fetch", fetchMock);

    render(<WeatherPanel destinationId="12" />);

    expect(screen.getByLabelText("Chargement des informations enrichies")).toBeInTheDocument();
    expect(await screen.findByText("12 °C")).toBeInTheDocument();
    expect(screen.getByText("Couvert")).toBeInTheDocument();
    expect(screen.getByText("Paris")).toBeInTheDocument();
    expect(screen.getByText("French")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith("/api/destinations/12/details", { cache: "no-store" });
  });

  it("affiche l'erreur du serveur et permet de réessayer", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(new Response(JSON.stringify({ message: "Le service Open-Meteo est temporairement inaccessible." }), { status: 503 }))
      .mockResolvedValueOnce(new Response(JSON.stringify(details), { status: 200 }));
    vi.stubGlobal("fetch", fetchMock);
    const user = userEvent.setup();

    render(<WeatherPanel destinationId="12" />);

    expect(await screen.findByRole("alert")).toHaveTextContent("Le service Open-Meteo est temporairement inaccessible.");
    await user.click(screen.getByRole("button", { name: /Réessayer/ }));
    expect(await screen.findByText("12 °C")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledTimes(2);
  });
});
