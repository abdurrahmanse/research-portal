import { load, type S } from "@/lib/api";
import { Action } from "@/modules/shared";
import { requirePermission } from "@repo/auth/server";
import { Card } from "@repo/ui/card";
import { DataTable } from "@repo/ui/data-display";
import { PageHeader } from "@repo/ui/page-header";
import { formatDate, humanize } from "@repo/utils";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Academic structure" };

export default async function AcademicPage() {
  await requirePermission("structure:manage");
  const [data, templates] = await Promise.all([
    load<S["Structure"]>("/academic"),
    load<S["TemplateOut"][]>("/workflow-templates"),
  ]);
  const department = new Map(data.departments.map((d) => [d.id, d.name]));
  return (
    <div className="grid gap-4">
      <PageHeader
        title="Academic structure"
        actions={
          <>
            <Action
              label="Add department"
              title="Add a department"
              description="Codes must be unique."
              path="/academic/departments"
              success="Department added."
              fields={[
                { name: "code", label: "Code" },
                { name: "name", label: "Name" },
              ]}
            />
            <Action
              label="Add program"
              variant="primary"
              title="Add a program"
              description="The level selects the workflow template."
              path="/academic/programs"
              success="Program added."
              fields={[
                {
                  name: "department_id",
                  label: "Department",
                  type: "select",
                  options: data.departments.map((d) => ({
                    value: d.id,
                    label: d.name,
                  })),
                },
                { name: "code", label: "Code" },
                { name: "name", label: "Name" },
                {
                  name: "level",
                  label: "Level",
                  type: "select",
                  options: ["BACHELOR", "MASTER", "MPHIL", "PHD"].map((v) => ({
                    value: v,
                    label: humanize(v),
                  })),
                },
              ]}
            />
          </>
        }
      />
      <Card title="Programs">
        <DataTable
          empty="No programs"
          rows={data.programs}
          rowKey={(p) => p.id}
          columns={[
            { header: "Code", cell: (p) => p.code },
            { header: "Program", cell: (p) => p.name },
            { header: "Level", cell: (p) => humanize(p.level) },
            {
              header: "Department",
              cell: (p) => department.get(p.department_id),
            },
          ]}
        />
      </Card>
      <Card title="Academic sessions">
        <DataTable
          empty="No sessions"
          rows={data.sessions}
          rowKey={(s) => s.id}
          columns={[
            { header: "Session", cell: (s) => s.name },
            { header: "Starts", cell: (s) => formatDate(s.starts_on) },
            { header: "Ends", cell: (s) => formatDate(s.ends_on) },
          ]}
        />
      </Card>
      <Card title="Workflow templates">
        <p className="mb-3 text-sm text-muted">
          Sample stages. A template editor is not built yet, and the real
          sequence needs university confirmation.
        </p>
        {templates.map((t) => (
          <details key={t.id} className="mb-2">
            <summary className="cursor-pointer font-semibold">
              {t.name}, version {t.version} ({t.stages.length} stages)
            </summary>
            <ol className="mt-1 list-decimal pl-6 text-sm">
              {t.stages.map((s) => (
                <li key={s.position}>{s.name}</li>
              ))}
            </ol>
          </details>
        ))}
      </Card>
    </div>
  );
}
