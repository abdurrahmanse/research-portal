import type { Schemas } from "@repo/api-client";
import { Button } from "@repo/ui/button";
import { EmptyState } from "@repo/ui/states";
import { StatusBadge } from "@repo/ui/status-badge";
import { formatDateTime } from "@repo/utils";
import { describeBrowser } from "../describe-browser";

type SignIn = Schemas["SignInResponse"];

export function SignInList({
  items,
  empty,
  action,
  onRemove,
}: {
  items: SignIn[];
  empty: string;
  action: string;
  onRemove: (item: SignIn) => void;
}) {
  if (items.length === 0) return <EmptyState title={empty} />;
  return (
    <ul className="divide-y divide-border/30">
      {items.map((item) => (
        <li
          key={item.id}
          className="flex flex-wrap items-center justify-between gap-3 py-3"
        >
          <div className="min-w-0 text-sm">
            <p className="font-semibold">{describeBrowser(item.user_agent)}</p>
            <p className="text-muted">
              {item.ip_address ? `${item.ip_address} · ` : ""}since{" "}
              {formatDateTime(item.created_at)}
            </p>
          </div>
          {item.current ? (
            <StatusBadge tone="success" label="This device" />
          ) : (
            <Button variant="secondary" onClick={() => onRemove(item)}>
              {action}
            </Button>
          )}
        </li>
      ))}
    </ul>
  );
}
