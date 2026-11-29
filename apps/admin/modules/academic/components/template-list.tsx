import type { S } from "@/lib/api";

export function TemplateList({ templates }: { templates: S["TemplateOut"][] }) {
  return templates.map((template) => (
    <details key={template.id} className="mb-2">
      <summary className="cursor-pointer font-semibold">
        {template.name}, version {template.version} ({template.stages.length}{" "}
        stages)
      </summary>
      <ol className="mt-1 list-decimal pl-6 text-sm">
        {template.stages.map((stage) => (
          <li key={stage.position}>{stage.name}</li>
        ))}
      </ol>
    </details>
  ));
}
