import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { EmptyState } from "@/components/common/empty-state";

describe("EmptyState", () => {
  it("affiche le titre, la description et l'action", () => {
    render(<EmptyState title="Aucun voyage" description="Créez votre premier voyage." action={<button>Créer</button>} />);

    expect(screen.getByRole("heading", { name: "Aucun voyage" })).toBeInTheDocument();
    expect(screen.getByText("Créez votre premier voyage.")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Créer" })).toBeInTheDocument();
  });
});
