import { requireUser } from "@repo/auth/server";
import { Overview } from "@/modules/dashboard";

export default async function OverviewPage() {
  // Checked here too: layouts do not re-run on every navigation.
  const user = await requireUser();
  return <Overview user={user} />;
}
