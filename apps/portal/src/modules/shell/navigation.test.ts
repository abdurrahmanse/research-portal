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

const labels = (value: User) => navigationFor(value).map((item) => item.label);

describe("navigationFor", () => {
  it("hides administration without permission", () => {
    expect(labels(user)).not.toContain("Administration");
  });

  it("shows administration with permission", () => {
    expect(labels({ ...user, permissions: ["accounts:view"] })).toContain(
      "Administration",
    );
  });
});
