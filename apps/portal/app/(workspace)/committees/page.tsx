import { load, type S } from "@/lib/api";
import { CommitteeDirectory, NewCommitteeAction } from "@/modules/committees";
import { requireUser } from "@repo/auth/server";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Committees" };

export default async function CommitteesPage() {
  const user = await requireUser();
  const canManage = user.permissions.includes("committees:manage");
  const [committees, structure] = await Promise.all([
    load<S["CommitteeOut"][]>("/committees"),
    load<S["Structure"]>("/academic"),
  ]);
  return (
    <>
      <PageHeader
        title="Committees"
        description="Names, sequence and authority of ACPC and RAC are placeholders until the university confirms them."
        actions={
          canManage ? (
            <NewCommitteeAction departments={structure.departments} />
          ) : null
        }
      />
      <CommitteeDirectory committees={committees} canManage={canManage} />
    </>
  );
}
