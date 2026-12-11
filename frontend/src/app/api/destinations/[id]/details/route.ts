import { NextResponse } from "next/server";

import { ApiError } from "@/lib/api/errors";
import { getDestinationDetails } from "@/lib/api/rest";

export async function GET(_request: Request, { params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  if (!/^\d+$/.test(id)) {
    return NextResponse.json({ message: "Identifiant invalide." }, { status: 400 });
  }
  try {
    return NextResponse.json(await getDestinationDetails(id));
  } catch (error) {
    if (error instanceof ApiError) {
      return NextResponse.json({ message: error.message }, { status: error.status || 502 });
    }
    return NextResponse.json({ message: "Erreur inattendue." }, { status: 500 });
  }
}
