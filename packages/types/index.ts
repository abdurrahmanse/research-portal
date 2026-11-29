import type { Schemas } from "@repo/api-client";

export type User = Schemas["UserResponse"];
export type Account = Schemas["AccountResponse"];
export type Invitation = Schemas["InvitationResponse"];
export type Role = Schemas["Role"];
export type Permission = Schemas["Permission"];
export type AccountStatus = Schemas["AccountStatus"];

export const ROLE_LABELS: Record<Role, string> = {
  SUPER_ADMIN: "Super Admin",
  RESEARCH_ADMINISTRATOR: "Research Administrator",
  DEPARTMENT_COORDINATOR: "Department Coordinator",
  FACULTY: "Faculty",
  RESEARCH_OFFICE_STAFF: "Research Office Staff",
};

export const ROLES = Object.keys(ROLE_LABELS) as Role[];

/** Any one of these opens the administration app; each page checks its own. */
export const ADMIN_PERMISSIONS: readonly Permission[] = [
  "accounts:view",
  "structure:manage",
  "faculty:manage",
  "audit:view",
];
