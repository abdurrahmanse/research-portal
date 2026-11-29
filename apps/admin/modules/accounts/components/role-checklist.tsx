import { ROLE_LABELS, ROLES, type Role } from "@repo/types";

export function RoleChecklist({
  selected,
  invitedAs,
  onToggle,
}: {
  selected: Role[];
  invitedAs?: Role;
  onToggle: (role: Role) => void;
}) {
  return (
    <fieldset className="grid gap-2">
      <legend className="mb-2 text-sm font-semibold">Roles</legend>
      {ROLES.map((role) => (
        <label key={role} className="flex items-center gap-2.5 text-sm">
          <input
            type="checkbox"
            className="size-4"
            checked={selected.includes(role)}
            onChange={() => onToggle(role)}
          />
          {ROLE_LABELS[role]}
          {role === invitedAs ? (
            <span className="text-xs text-muted">(invited as)</span>
          ) : null}
        </label>
      ))}
    </fieldset>
  );
}
