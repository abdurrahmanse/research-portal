import { load, type S } from "@/lib/api";
import { Timeline } from "@/modules/research";

export async function ProfileTimeline({
  projects,
}: {
  projects: S["ProjectRow"][];
}) {
  const details = await Promise.all(
    projects.map((p) => load<S["ProjectDetail"]>(`/projects/${p.id}`)),
  );
  return details.map((d) => (
    <section key={d.id} className="mb-4">
      <h2 className="mb-2 font-semibold">
        {d.code}: {d.title}
      </h2>
      <Timeline events={d.timeline} />
    </section>
  ));
}
