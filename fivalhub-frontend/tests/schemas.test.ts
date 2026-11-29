import { describe, expect, it } from "vitest";
import { getDictionary } from "@/i18n/config";
import {
  createLoginSchema,
  createProfileUpdateSchema,
  createRegisterSchema,
} from "@/schemas/auth";

describe("auth and profile Zod schemas", () => {
  const dict = getDictionary("es");

  it("validates login credentials", () => {
    const schema = createLoginSchema(dict);
    expect(schema.safeParse({ email: "bad-email", password: "" }).success).toBe(false);
    expect(schema.safeParse({ email: "user@fivalhub.com", password: "secret" }).success).toBe(true);
  });

  it("enforces minimum password length on registration", () => {
    const schema = createRegisterSchema(dict);
    expect(schema.safeParse({ email: "user@fivalhub.com", password: "short" }).success).toBe(false);
    expect(
      schema.safeParse({
        email: "user@fivalhub.com",
        password: "S3cure!Password",
        first_name: "Ana",
      }).success,
    ).toBe(true);
  });

  it("validates ISO-2 country and ISO-4217 base_currency", () => {
    const schema = createProfileUpdateSchema(dict);
    expect(schema.safeParse({ country: "col", base_currency: "us" }).success).toBe(false);
    expect(
      schema.safeParse({
        country: "CO",
        base_currency: "COP",
        theme_mode: "dark",
        display_density: "pro",
      }).success,
    ).toBe(true);
  });
});
