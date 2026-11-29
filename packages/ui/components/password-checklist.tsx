import { Check, Circle } from "lucide-react";

export interface PasswordRule {
  label: string;
  met: boolean;
}

/** Shows which password requirements are met, in words and icons. */
export function PasswordChecklist({ rules }: { rules: PasswordRule[] }) {
  return (
    <ul className="grid gap-1 text-xs" aria-label="Password requirements">
      {rules.map(({ label, met }) => {
        const Icon = met ? Check : Circle;
        return (
          <li key={label} className={met ? "text-success" : "text-muted"}>
            <Icon aria-hidden className="mr-1.5 inline size-3.5" />
            {label}
            <span className="sr-only">{met ? ", met" : ", not met"}</span>
          </li>
        );
      })}
    </ul>
  );
}
