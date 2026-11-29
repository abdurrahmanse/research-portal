"use client";

import { useEffect, useState } from "react";

/** Counts down from `seconds`. Change `restartKey` to start again. */
export function Countdown({
  seconds,
  restartKey = 0,
  label,
  expired,
}: {
  seconds: number;
  restartKey?: number;
  label: string;
  expired: string;
}) {
  const [left, setLeft] = useState(seconds);

  useEffect(() => {
    const end = Date.now() + seconds * 1000;
    const tick = () =>
      setLeft(Math.max(0, Math.ceil((end - Date.now()) / 1000)));
    tick();
    const timer = setInterval(tick, 1000);
    return () => clearInterval(timer);
  }, [seconds, restartKey]);

  const time = `${Math.floor(left / 60)}:${String(left % 60).padStart(2, "0")}`;
  return (
    <p className="text-center text-xs text-muted">
      {left > 0 ? `${label} ${time}` : expired}
    </p>
  );
}
