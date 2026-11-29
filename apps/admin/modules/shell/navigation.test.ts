import type { User } from "@repo/types";
import { describe, expect, it } from "vitest";
import { adminNavigation } from "./navigation";

describe("adminNavigation", () => {
  it("offers only the pages the user may open", () => {
    const researchAdministrator: User = {
      id: "1",
      name: "R",
      email: "r@uni.edu",
      roles: ["RESEARCH_ADMINISTRATOR"],
      permissions: ["structure:manage", "audit:view"],
    };

    const labels = adminNavigation(researchAdministrator, "/audit").map(
      (item) => item.label,
    );

    expect(labels).toContain("Audit log");
    expect(labels).toContain("Academic structure");
    expect(labels).not.toContain("Accounts");
    expect(labels).not.toContain("Invitations");

    const items = adminNavigation(researchAdministrator, "/audit");
    // Only the workspace link leaves this app.
    expect(items.filter((i) => i.external).map((i) => i.label)).toEqual([
      "Back to workspace",
    ]);
  });
});
