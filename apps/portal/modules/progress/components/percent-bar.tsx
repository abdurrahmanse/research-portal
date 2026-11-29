export function PercentBar({ value }: { value: number }) {
  return (
    <>
      <progress
        value={value}
        max={100}
        className="w-24"
        aria-label={`${value}% complete`}
      />
      <span className="block text-xs">{value}%</span>
    </>
  );
}
