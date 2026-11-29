// @vitest-environment jsdom
import { cleanup, renderWithProviders, screen } from "@repo/test-utils";
import { afterEach, describe, expect, it, vi } from "vitest";
import { AccountsPanel } from "./accounts-panel";

const account = {
  id: "11111111-1111-1111-1111-111111111111",
  name: "Pending Teacher",
  email: "pending@uni.edu",
  status: "PENDING_APPROVAL",
  proposed_role: "FACULTY",
  roles: [],
  created_at: "2026-11-01T00:00:00Z",
};

function respond(body: unknown, status = 200) {
  const fetchMock = vi.fn(async (_request: Request) =>
    Response.json(body, { status }),
  );
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("AccountsPanel", () => {
  it("lists pending accounts and offers a decision", async () => {
    respond({ items: [account], next_cursor: null });
    const { user } = renderWithProviders(<AccountsPanel currentUserId="me" />);

    expect(await screen.findByText("Pending Teacher")).toBeTruthy();
    await user.click(screen.getByRole("button", { name: "Approve" }));

    const faculty = await screen.findByRole<HTMLInputElement>("checkbox", {
      name: /Faculty/,
    });
    expect(faculty.checked).toBe(true);
  });

  it("offers no action on the signed-in account", async () => {
    respond({ items: [account], next_cursor: null });
    renderWithProviders(<AccountsPanel currentUserId={account.id} />);

    expect(await screen.findByText("Your account")).toBeTruthy();
    expect(screen.queryByRole("button", { name: "Approve" })).toBeNull();
  });

  it("shows the API's error message", async () => {
    respond({ error: { code: "FORBIDDEN", message: "No access." } }, 403);
    renderWithProviders(<AccountsPanel currentUserId="me" />);

    expect(
      await screen.findByText("No access.", {}, { timeout: 4000 }),
    ).toBeTruthy();
  });
});
