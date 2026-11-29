import { Card } from "@repo/ui/card";
import type { ReactNode } from "react";

export function SettingsSection({
  title,
  description,
  children,
}: {
  title: string;
  description: string;
  children: ReactNode;
}) {
  return (
    <Card title={title}>
      <p className="-mt-2 mb-4 text-sm text-muted">{description}</p>
      {children}
    </Card>
  );
}
