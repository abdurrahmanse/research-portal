import { requireUser } from "@repo/auth/server";
import { WorkspaceShell } from "@/modules/shell";

export default async function WorkspaceLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  const user = await requireUser();
  return <WorkspaceShell user={user}>{children}</WorkspaceShell>;
}
