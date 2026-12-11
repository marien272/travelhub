import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { ImageUploader } from "@/components/images/image-uploader";

const refresh = vi.fn();
vi.mock("next/navigation", () => ({ useRouter: () => ({ refresh }) }));

describe("ImageUploader", () => {
  it("refuse un fichier qui n'est pas une image sans appeler le serveur", async () => {
    const fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);
    const user = userEvent.setup({ applyAccept: false });

    render(<ImageUploader target="trip" id="3" />);
    await user.upload(screen.getByTestId("image-input"), new File(["%PDF"], "doc.pdf", { type: "application/pdf" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("Format accepté : JPEG, PNG ou WebP.");
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("envoie l'image à la route serveur puis rafraîchit la page", async () => {
    const fetchMock = vi.fn().mockResolvedValue(new Response(JSON.stringify({ url: "https://x.supabase.co/a.png" }), { status: 201 }));
    vi.stubGlobal("fetch", fetchMock);
    const user = userEvent.setup();

    render(<ImageUploader target="destination" id="9" />);
    await user.upload(screen.getByTestId("image-input"), new File(["png"], "photo.png", { type: "image/png" }));

    expect(await screen.findByText("Image enregistrée.")).toBeInTheDocument();
    const [url, init] = fetchMock.mock.calls[0];
    expect(url).toBe("/api/upload");
    expect((init.body as FormData).get("target")).toBe("destination");
    expect(refresh).toHaveBeenCalled();
  });
});
