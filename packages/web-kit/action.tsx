"use client";

import {
  ActionDialogForm,
  type ActionConfig,
} from "@repo/ui/action-dialog-form";
import { useRouter } from "next/navigation";

/** A dialog form that refreshes the server data, not the page, when done. */
export function Action(config: ActionConfig) {
  const router = useRouter();
  return <ActionDialogForm config={config} onDone={() => router.refresh()} />;
}
