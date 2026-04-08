"use client";
import { DiffusionCurve } from "@/components/curve/DiffusionCurve";
import { useTrends } from "@/hooks/useTrends";
import Link from "next/link";

export default function CurvePage() {
  const { snapshot, trends, isLoading, error } = useTrends();

  return (
    <main
      className="min-h-screen flex flex-col"
      style={{ background: "#0A0A0A", color: "#FAFAF8" }}
    >
      {/* Nav */}
      <nav
        className="flex items-center justify-between px-8 py-5 border-b"
        style={{ borderColor: "#181818" }}
      >
        <Link
          href="/"
          className="text-xs uppercase tracking-ultra"
          style={{
            fontFamily: "Space Grotesk, sans-serif",
            letterSpacing: "0.3em",
            color: "#FAFAF8",
            textDecoration: "none",
          }}
        >
          Fashion Loop
        </Link>
        <div className="flex gap-6">
          <Link
            href="/curve"
            className="text-xs uppercase tracking-wider"
            style={{ color: "#C4A882", letterSpacing: "0.15em", fontSize: "9px" }}
          >
            Curve
          </Link>
          <Link
            href="/spiral"
            className="text-xs uppercase tracking-wider"
            style={{ color: "#444440", letterSpacing: "0.15em", fontSize: "9px" }}
          >
            Spiral
          </Link>
        </div>
      </nav>

      {/* Main */}
      <div className="flex-1 flex flex-col px-8 py-6 gap-2">
        <div className="flex items-baseline gap-4">
          <h1
            className="text-3xl"
            style={{ fontFamily: "DM Serif Display, serif", fontWeight: 400 }}
          >
            Diffusion Curve
          </h1>
          {snapshot && (
            <span
              className="text-xs uppercase tracking-wider"
              style={{ color: "#444440", fontSize: "9px", letterSpacing: "0.2em" }}
            >
              {snapshot.snapshot_date}
            </span>
          )}
        </div>

        {isLoading && (
          <div
            className="flex-1 flex items-center justify-center text-xs uppercase tracking-widest"
            style={{ color: "#232323", letterSpacing: "0.25em" }}
          >
            Loading
          </div>
        )}

        {error && (
          <div
            className="flex-1 flex items-center justify-center text-xs"
            style={{ color: "#444440" }}
          >
            Could not load data — is the backend running?
          </div>
        )}

        {!isLoading && !error && snapshot && (
          <div className="flex-1" style={{ minHeight: "60vh" }}>
            <DiffusionCurve
              trends={trends}
              snapshotLabel={snapshot.label}
              snapshotDate={snapshot.snapshot_date}
            />
          </div>
        )}
      </div>

      {/* Legend */}
      <footer
        className="px-8 py-4 border-t flex items-center gap-6 flex-wrap"
        style={{ borderColor: "#181818" }}
      >
        <span
          className="text-xs uppercase tracking-wider"
          style={{ color: "#444440", fontSize: "9px" }}
        >
          Legend
        </span>
        {[
          { label: "Rising", note: "warm glow" },
          { label: "Overhyped", note: "dashed border + dot" },
          { label: "Fading", note: "low opacity" },
        ].map(({ label, note }) => (
          <span
            key={label}
            className="text-xs"
            style={{ color: "#444440", fontSize: "9px" }}
          >
            <span style={{ color: "#888884" }}>{label}</span> — {note}
          </span>
        ))}
      </footer>
    </main>
  );
}
