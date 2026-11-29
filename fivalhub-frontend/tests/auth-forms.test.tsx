import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { AuthProvider } from "@/features/auth/auth-provider";
import { DashboardClient } from "@/features/auth/dashboard-client";
import { LoginForm } from "@/features/auth/login-form";
import { RegisterForm } from "@/features/auth/register-form";
import { VerifyEmailForm } from "@/features/auth/verify-email-form";
import { getDictionary } from "@/i18n/config";

const pushMock = vi.fn();
let mockSearchToken = "";

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: pushMock }),
  usePathname: () => "/es/login",
  useSearchParams: () => new URLSearchParams(mockSearchToken ? `token=${mockSearchToken}` : ""),
}));

describe("Auth and Dashboard UI flows", () => {
  const dict = getDictionary("es");

  beforeEach(() => {
    pushMock.mockReset();
    mockSearchToken = "";
    localStorage.clear();
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("LoginForm validates fields, displays backend error on 403, and redirects on 200", async () => {
    const fetchMock = vi
      .fn()
      // Initial AuthProvider /users/me/ -> 401
      .mockResolvedValueOnce({ ok: false, status: 401, json: async () => ({}) })
      // First login attempt -> 403 EMAIL_NOT_VERIFIED
      .mockResolvedValueOnce({
        ok: false,
        status: 403,
        json: async () => ({
          error: { code: "EMAIL_NOT_VERIFIED", message: "Email is not verified." },
        }),
      })
      // Second login attempt -> 200
      .mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: async () => ({ detail: "Login successful." }),
      })
      // refreshUser /users/me/ -> 200
      .mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: async () => ({
          id: "u-1",
          email: "ana@fivalhub.com",
          first_name: "Ana",
          last_name: "Pérez",
          role: "USER",
          is_verified: true,
          profile: { bio: "", country: "CO", phone_number: "" },
          preference: {
            preferred_language: "es",
            base_currency: "USD",
            theme_mode: "light",
            display_density: "essential",
          },
        }),
      });
    vi.stubGlobal("fetch", fetchMock);

    render(
      <AuthProvider>
        <LoginForm locale="es" dict={dict} />
      </AuthProvider>,
    );

    // Client-side validation failure
    fireEvent.click(screen.getByRole("button", { name: dict.auth.submitLogin }));
    expect(await screen.findByText(dict.auth.validation.invalidEmail)).toBeInTheDocument();

    // Backend 403 error
    fireEvent.change(screen.getByLabelText(dict.auth.email), {
      target: { value: "ana@fivalhub.com" },
    });
    fireEvent.change(screen.getByLabelText(dict.auth.password), {
      target: { value: "S3cure!Pass" },
    });
    fireEvent.click(screen.getByRole("button", { name: dict.auth.submitLogin }));

    expect(await screen.findByRole("alert")).toHaveTextContent("Email is not verified.");

    // Successful login -> redirect
    fireEvent.click(screen.getByRole("button", { name: dict.auth.submitLogin }));
    await waitFor(() => {
      expect(pushMock).toHaveBeenCalledWith("/es/dashboard");
    });
  });

  it("RegisterForm displays backend conflict error and success confirmation", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({
        ok: false,
        status: 400,
        json: async () => ({
          error: { code: "EMAIL_ALREADY_EXISTS", message: "A user with this email already exists." },
        }),
      })
      .mockResolvedValueOnce({
        ok: true,
        status: 201,
        json: async () => ({
          email: "nuevo@fivalhub.com",
          message: "Registration successful.",
        }),
      });
    vi.stubGlobal("fetch", fetchMock);

    render(<RegisterForm locale="es" dict={dict} />);

    fireEvent.change(screen.getByLabelText(dict.auth.email), {
      target: { value: "nuevo@fivalhub.com" },
    });
    fireEvent.change(screen.getByLabelText(dict.auth.password), {
      target: { value: "S3cure!Pass123" },
    });

    // First attempt: 400 error
    fireEvent.click(screen.getByRole("button", { name: dict.auth.submitRegister }));
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "A user with this email already exists.",
    );

    // Second attempt: 201 success
    fireEvent.click(screen.getByRole("button", { name: dict.auth.submitRegister }));
    expect(await screen.findByText(dict.auth.registerSuccessTitle)).toBeInTheDocument();
    expect(screen.getByText("nuevo@fivalhub.com")).toBeInTheDocument();
  });

  it("VerifyEmailForm pre-fills token from URL, handles invalid token, and confirms verification", async () => {
    mockSearchToken = "signed-token-xyz";
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({
        ok: false,
        status: 401,
        json: async () => ({
          error: { code: "INVALID_TOKEN", message: "Invalid or expired token." },
        }),
      })
      .mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: async () => ({ email: "ana@fivalhub.com", verified: true }),
      });
    vi.stubGlobal("fetch", fetchMock);

    render(<VerifyEmailForm locale="es" dict={dict} />);

    const tokenInput = screen.getByLabelText(dict.auth.token) as HTMLInputElement;
    expect(tokenInput.value).toBe("signed-token-xyz");

    fireEvent.click(screen.getByRole("button", { name: dict.auth.submitVerify }));
    expect(await screen.findByRole("alert")).toHaveTextContent("Invalid or expired token.");

    fireEvent.click(screen.getByRole("button", { name: dict.auth.submitVerify }));
    expect(await screen.findByText(dict.auth.verifySuccessTitle)).toBeInTheDocument();
  });

  it("DashboardClient prompts login when unauthenticated and saves profile changes when authenticated", async () => {
    // 1. Unauthenticated
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValueOnce({ ok: false, status: 401, json: async () => ({}) }),
    );

    const { unmount } = render(
      <AuthProvider>
        <DashboardClient locale="es" dict={dict} />
      </AuthProvider>,
    );
    expect(await screen.findByText(dict.dashboard.unauthenticatedTitle)).toBeInTheDocument();
    unmount();

    // 2. Authenticated + PATCH success
    const userPayload = {
      id: "u-1",
      email: "ana@fivalhub.com",
      first_name: "Ana",
      last_name: "Pérez",
      role: "USER",
      is_verified: true,
      profile: { bio: "Analista", country: "CO", phone_number: "" },
      preference: {
        preferred_language: "es",
        base_currency: "USD",
        theme_mode: "light",
        display_density: "essential",
      },
    };
    const fetchAuth = vi
      .fn()
      .mockResolvedValueOnce({ ok: true, status: 200, json: async () => userPayload })
      .mockResolvedValueOnce({
        ok: true,
        status: 200,
        json: async () => ({
          ...userPayload,
          profile: { ...userPayload.profile, bio: "Inversionista" },
        }),
      });
    vi.stubGlobal("fetch", fetchAuth);

    render(
      <AuthProvider>
        <DashboardClient locale="es" dict={dict} />
      </AuthProvider>,
    );

    const bioInput = await screen.findByLabelText(dict.dashboard.bio);
    fireEvent.change(bioInput, { target: { value: "Inversionista" } });
    fireEvent.click(screen.getByRole("button", { name: dict.dashboard.saveButton }));

    expect(await screen.findByText(dict.dashboard.savedSuccess)).toBeInTheDocument();
  });
});
