export function BarList({ data }: { data: [string, number][] }) {
  const max = Math.max(1, ...data.map(([, value]) => value));
  return (
    <ul className="grid gap-2">
      {data.map(([label, value]) => (
        <li
          key={label}
          className="grid grid-cols-[8rem_1fr_2.5rem] items-center gap-2 text-sm"
        >
          <span className="truncate">{label}</span>
          <span aria-hidden className="h-3 rounded-full bg-background">
            <span
              className="block h-3 rounded-full bg-progress"
              style={{ width: `${(value / max) * 100}%` }}
            />
          </span>
          <span className="text-right font-semibold">{value}</span>
        </li>
      ))}
    </ul>
  );
}
