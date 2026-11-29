import { load, type S } from "@/lib/api";
import { ProjectsTable, SupervisionTable } from "@/modules/research";
import { EnrollmentTable } from "./enrollment-table";

export async function ProfileOverview({
  student,
  projects,
}: {
  student: S["StudentOut"];
  projects: S["ProjectRow"][];
}) {
  const details = await Promise.all(
    projects.map((p) => load<S["ProjectDetail"]>(`/projects/${p.id}`)),
  );
  const supervision = details.flatMap((d) =>
    d.supervision.map((s) => ({ ...s, code: d.code })),
  );
  return (
    <div className="grid gap-5">
      <section>
        <h2 className="mb-2 font-semibold">Academic record</h2>
        <EnrollmentTable rows={student.enrollments} />
      </section>
      <section>
        <h2 className="mb-2 font-semibold">Research projects</h2>
        <ProjectsTable rows={projects} plain />
      </section>
      <section>
        <h2 className="mb-2 font-semibold">Supervision history</h2>
        <SupervisionTable rows={supervision} />
      </section>
    </div>
  );
}
