"use client";

import {
  ActionDialogForm,
  type ActionConfig,
} from "@repo/ui/action-dialog-form";
import { useRouter } from "next/navigation";

export function Action(config: ActionConfig) {
  const router = useRouter();
  return <ActionDialogForm config={config} onDone={() => router.refresh()} />;
}
