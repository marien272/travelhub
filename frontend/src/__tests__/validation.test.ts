import { describe, expect, it } from "vitest";

import { activitySchema, destinationSchema, validateForm } from "@/lib/validation";

function form(values: Record<string, string>) {
  const data = new FormData();
  Object.entries(values).forEach(([key, value]) => data.append(key, value));
  return data;
}

describe("validation des formulaires", () => {
  it("refuse une destination qui dépasse les dates du voyage", () => {
    const result = validateForm(
      destinationSchema({ start: "2027-05-01", end: "2027-05-10" }),
      form({ city: "Rome", country: "Italie", arrival_date: "2027-05-08", departure_date: "2027-05-12", notes: "" }),
    );
    expect(result.success).toBe(false);
    if (!result.success) expect(result.fieldErrors.departure_date).toEqual(["Le départ dépasse la fin du voyage."]);
  });

  it("accepte une activité valide et refuse un coût négatif", () => {
    const schema = activitySchema({ start: "2027-05-01", end: "2027-05-05" });
    const base = { name: "Colisée", description: "", category: "culture", date: "2027-05-02", start_time: "10:00" };

    expect(validateForm(schema, form({ ...base, cost: "18" })).success).toBe(true);
    const invalid = validateForm(schema, form({ ...base, cost: "-3" }));
    expect(invalid.success).toBe(false);
    if (!invalid.success) expect(invalid.fieldErrors.cost).toEqual(["Le coût doit être un nombre positif."]);
  });
});
