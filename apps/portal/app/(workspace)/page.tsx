import { load, type S } from "@/lib/api";
import { Overview } from "@/modules/dashboard";
import { requireUser } from "@repo/auth/server";

export default async function OverviewPage() {
  // Checked here too: layouts do not re-run on every navigation.
  const user = await requireUser();
  const data = await load<S["Dashboard"]>("/dashboard");
  return <Overview user={user} data={data} />;
}
