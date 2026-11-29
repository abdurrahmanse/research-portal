import { EmptyState } from "@repo/ui/states";

export default function NotFound() {
  return (
    <EmptyState title="Not found">
      The record does not exist, or you do not have access to it.
    </EmptyState>
  );
}
