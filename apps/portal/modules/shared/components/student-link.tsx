import Link from "next/link";

export function StudentLink({
  id,
  name,
  number,
}: {
  id: string;
  name: string;
  number?: string;
}) {
  return (
    <Link href={`/students/${id}`} className="block text-primary underline">
      {name}
      {number ? <span className="ml-1 font-mono text-xs">{number}</span> : null}
    </Link>
  );
}
