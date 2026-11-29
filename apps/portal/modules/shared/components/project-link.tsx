import Link from "next/link";

export function ProjectLink({
  id,
  code,
  title,
}: {
  id: string;
  code: string;
  title?: string;
}) {
  return (
    <Link
      href={`/projects/${id}`}
      className="font-semibold text-primary underline"
    >
      {code}
      {title ? (
        <span className="block font-normal text-foreground">{title}</span>
      ) : null}
    </Link>
  );
}
