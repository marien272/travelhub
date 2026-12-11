import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { TripForm } from "@/components/trips/trip-form";
import type { FormState } from "@/types/travelhub";

function setup(action = vi.fn<(formData: FormData) => Promise<FormState>>().mockResolvedValue({ ok: true })) {
  const user = userEvent.setup();
  render(<TripForm action={action} submitLabel="Créer le voyage" cancelHref="/trips" />);
  return { user, action };
}

describe("TripForm", () => {
  it("bloque l'envoi si la date de fin précède la date de début (validation)", async () => {
    const { user, action } = setup();

    await user.type(screen.getByLabelText("Titre"), "Voyage test");
    await user.type(screen.getByLabelText("Date de début"), "2027-06-10");
    await user.type(screen.getByLabelText("Date de fin"), "2027-06-01");
    await user.click(screen.getByRole("button", { name: "Créer le voyage" }));

    expect(
      await screen.findByText("La date de fin doit être postérieure ou égale à la date de début."),
    ).toBeInTheDocument();
    expect(screen.getByLabelText("Date de fin")).toHaveAttribute("aria-invalid", "true");
    expect(action).not.toHaveBeenCalled();
  });

  it("affiche les champs obligatoires manquants", async () => {
    const { user, action } = setup();

    await user.click(screen.getByRole("button", { name: "Créer le voyage" }));

    expect(await screen.findByText("Le titre est obligatoire.")).toBeInTheDocument();
    expect(screen.getByText("La date de début est obligatoire.")).toBeInTheDocument();
    expect(action).not.toHaveBeenCalled();
  });

  it("envoie les données saisies au serveur (interaction utilisateur)", async () => {
    const { user, action } = setup();

    await user.type(screen.getByLabelText("Titre"), "Escapade à Québec");
    await user.type(screen.getByLabelText("Date de début"), "2027-07-01");
    await user.type(screen.getByLabelText("Date de fin"), "2027-07-05");
    await user.selectOptions(screen.getByLabelText("Statut"), "planned");
    await user.type(screen.getByLabelText("Budget ($)"), "800");
    await user.click(screen.getByRole("button", { name: "Créer le voyage" }));

    await waitFor(() => expect(action).toHaveBeenCalledTimes(1));
    const formData = action.mock.calls[0][0];
    expect(formData.get("title")).toBe("Escapade à Québec");
    expect(formData.get("status")).toBe("planned");
    expect(formData.get("budget")).toBe("800");
  });

  it("affiche les erreurs renvoyées par le back-end Django", async () => {
    const action = vi.fn<(formData: FormData) => Promise<FormState>>().mockResolvedValue({
      ok: false,
      message: "Veuillez corriger les champs indiqués.",
      fieldErrors: { start_date: ["Ces destinations sortiraient des dates du voyage : Paris."] },
    });
    const { user } = setup(action);

    await user.type(screen.getByLabelText("Titre"), "Escapade");
    await user.type(screen.getByLabelText("Date de début"), "2027-07-01");
    await user.type(screen.getByLabelText("Date de fin"), "2027-07-05");
    await user.click(screen.getByRole("button", { name: "Créer le voyage" }));

    expect(await screen.findByText("Ces destinations sortiraient des dates du voyage : Paris.")).toBeInTheDocument();
    expect(screen.getByRole("alert")).toHaveTextContent("Veuillez corriger les champs indiqués.");
  });
});
