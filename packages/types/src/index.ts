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
