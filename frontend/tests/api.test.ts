import { afterEach, describe, expect, it, vi } from "vitest";
import { api, ApiError } from "@/lib/api";

describe("api client", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("returns parsed JSON on success", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(JSON.stringify({ ok: true }), {
          status: 200,
          headers: { "content-type": "application/json" },
        }),
      ),
    );

    const result = await api.get<{ ok: boolean }>("/health");
    expect(result).toEqual({ ok: true });
  });

  it("throws ApiError with the server detail message on failure", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(JSON.stringify({ detail: "Invalid email or password" }), {
          status: 401,
          statusText: "Unauthorized",
        }),
      ),
    );

    await expect(api.post("/auth/login", { email: "a@b.com" })).rejects.toMatchObject({
      status: 401,
      message: "Invalid email or password",
    });
  });

  it("ApiError carries the HTTP status code", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(new Response(null, { status: 500, statusText: "Server Error" })),
    );

    try {
      await api.get("/reports/executive-summary");
      expect.fail("expected api.get to throw");
    } catch (err) {
      expect(err).toBeInstanceOf(ApiError);
      expect((err as ApiError).status).toBe(500);
    }
  });
});
