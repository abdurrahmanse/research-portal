import { describe, expect, it } from "vitest";
import type { User } from "@repo/types";
import { navigationFor } from "./navigation";

const user: User = {
  id: "1",
  name: "Teacher",
  email: "t@uni.edu",
  roles: ["FACULTY"],
  permissions: [],
};

describe("navigationFor", () => {
  it("hides administration without permission", () => {
    expect(navigationFor(user, "/").map((i) => i.label)).not.toContain(
      "Administration",
    );
  });

  it("shows administration with permission", () => {
    const admin: User = { ...user, permissions: ["accounts:view"] };
    expect(navigationFor(admin, "/").map((i) => i.label)).toContain(
      "Administration",
    );
  });

  it("marks only the current section", () => {
    const current = navigationFor(user, "/students/123")
      .filter((i) => i.current)
      .map((i) => i.label);
    expect(current).toEqual(["Students"]);
  });
});
