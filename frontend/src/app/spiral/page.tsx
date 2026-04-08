"use client";
import { SpiralView } from "@/components/spiral/SpiralView";
import { useSpiral } from "@/hooks/useSpiral";
import Link from "next/link";

export default function SpiralPage() {
  const { graph, isLoading, error } = useSpiral();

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
          style={{
            fontFamily: "Space Grotesk, sans-serif",
            letterSpacing: "0.3em",
            color: "#FAFAF8",
            textDecoration: "none",
            fontSize: "11px",
            textTransform: "uppercase",
          }}
        >
          Fashion Loop
        </Link>
        <div className="flex gap-6">
          <Link
            href="/curve"
            style={{ color: "#444440", textDecoration: "none", fontSize: "9px", letterSpacing: "0.18em", textTransform: "uppercase" }}
          >
            Curve
          </Link>
          <Link
            href="/spiral"
            style={{ color: "#C4A882", textDecoration: "none", fontSize: "9px", letterSpacing: "0.18em", textTransform: "uppercase" }}
          >
            Spiral
          </Link>
        </div>
      </nav>

      <div className="flex-1 flex flex-col px-8 py-6 gap-2">
        <div className="flex items-baseline gap-4">
          <h1
            className="text-3xl"
            style={{ fontFamily: "DM Serif Display, serif", fontWeight: 400 }}
          >
            Fashion Spiral
          </h1>
          <span
            style={{ color: "#444440", fontSize: "9px", letterSpacing: "0.2em", textTransform: "uppercase" }}
          >
            Trends return, transformed
          </span>
        </div>

        <p style={{ color: "#444440", fontSize: "11px", maxWidth: "50ch", lineHeight: "1.6" }}>
          Each node on the spiral represents a fashion concept positioned by decade. Dashed lines connect trends with lineage — the same aesthetic DNA reinterpreted across cycles.
        </p>

        {isLoading && (
          <div
            className="flex-1 flex items-center justify-center text-xs uppercase tracking-widest"
            style={{ color: "#232323", letterSpacing: "0.25em" }}
          >
            Loading
          </div>
        )}

        {error && (
          <div style={{ color: "#444440", fontSize: "12px" }}>
            Could not load spiral data — is the backend running?
          </div>
        )}

        {!isLoading && !error && graph && (
          <div className="flex-1" style={{ minHeight: "70vh" }}>
            <SpiralView graph={graph} />
          </div>
        )}
      </div>

      {/* Legend */}
      <footer
        className="px-8 py-4 border-t flex items-center gap-6"
        style={{ borderColor: "#181818" }}
      >
        <span style={{ color: "#444440", fontSize: "9px", letterSpacing: "0.15em", textTransform: "uppercase" }}>
          Lineage
        </span>
        <span style={{ color: "#444440", fontSize: "9px" }}>
          Dashed lines — aesthetic DNA across cycles
        </span>
        <span style={{ color: "#444440", fontSize: "9px" }}>
          Click a node to explore
        </span>
      </footer>
    </main>
  );
}
