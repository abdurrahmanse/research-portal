import { load, type S } from "@/lib/api";
import {
  AcademicActions,
  ProgramTable,
  SessionTable,
  TemplateList,
} from "@/modules/academic";
import { requirePermission } from "@repo/auth/server";
import { Card } from "@repo/ui/card";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Academic structure" };

export default async function AcademicPage() {
  await requirePermission("structure:manage");
  const [data, templates] = await Promise.all([
    load<S["Structure"]>("/academic"),
    load<S["TemplateOut"][]>("/workflow-templates"),
  ]);
  return (
    <div className="grid gap-4">
      <PageHeader
        title="Academic structure"
        actions={<AcademicActions departments={data.departments} />}
      />
      <Card title="Programs">
        <ProgramTable programs={data.programs} departments={data.departments} />
      </Card>
      <Card title="Academic sessions">
        <SessionTable sessions={data.sessions} />
      </Card>
      <Card title="Workflow templates">
        <p className="mb-3 text-sm text-muted">
          Sample stages. A template editor is not built yet, and the real
          sequence needs university confirmation.
        </p>
        <TemplateList templates={templates} />
      </Card>
    </div>
  );
}
