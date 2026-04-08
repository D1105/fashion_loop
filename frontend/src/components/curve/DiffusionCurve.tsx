"use client";
import { useRef, useState, useEffect, useCallback } from "react";
import { TrendSnapshot, Category } from "@/lib/types";
import { CurveRenderer } from "./CurveRenderer";
import { PhaseLabels } from "./PhaseLabels";
import { BubbleTooltip } from "./BubbleTooltip";
import { CurveControls } from "./CurveControls";

interface DiffusionCurveProps {
  trends: TrendSnapshot[];
  snapshotLabel?: string;
  snapshotDate?: string;
}

const ALL_CATEGORIES = new Set<Category>(["CLOTHING", "ACCESSORY", "JEWELRY", "GENERAL"]);

export function DiffusionCurve({
  trends,
  snapshotLabel,
  snapshotDate,
}: DiffusionCurveProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const svgRef = useRef<SVGSVGElement>(null);
  const [dimensions, setDimensions] = useState({ width: 0, height: 0 });
  const [selectedSnapshot, setSelectedSnapshot] = useState<TrendSnapshot | null>(null);
  const [activeCategories, setActiveCategories] = useState<Set<Category>>(ALL_CATEGORIES);

  // Measure container
  useEffect(() => {
    if (!containerRef.current) return;
    const observer = new ResizeObserver((entries) => {
      const { width, height } = entries[0].contentRect;
      setDimensions({ width, height });
    });
    observer.observe(containerRef.current);
    return () => observer.disconnect();
  }, []);

  const handleToggleCategory = useCallback((category: Category) => {
    setActiveCategories((prev) => {
      const next = new Set(prev);
      if (next.has(category)) {
        if (next.size > 1) next.delete(category);
      } else {
        next.add(category);
      }
      return next;
    });
  }, []);

  const filteredTrends = trends.filter(
    (t) => t.trend_category && activeCategories.has(t.trend_category)
  );

  return (
    <div className="relative w-full h-full flex flex-col gap-4">
      {/* Header bar */}
      <div className="flex items-center justify-between px-1">
        <div>
          {snapshotLabel && (
            <p
              className="text-xs uppercase tracking-widest"
              style={{ color: "#444440", letterSpacing: "0.2em", fontSize: "9px" }}
            >
              {snapshotLabel}
            </p>
          )}
        </div>
        <CurveControls
          activeCategories={activeCategories}
          onToggle={handleToggleCategory}
        />
      </div>

      {/* SVG canvas */}
      <div ref={containerRef} className="flex-1 w-full relative">
        <svg
          ref={svgRef}
          width={dimensions.width}
          height={dimensions.height}
          style={{ display: "block" }}
        >
          {/* Phase labels (static, no D3) */}
          {dimensions.width > 0 && (
            <PhaseLabels
              svgWidth={dimensions.width}
              svgHeight={dimensions.height}
            />
          )}

          {/* D3-rendered curve + bubbles */}
          {dimensions.width > 0 && (
            <CurveRenderer
              trends={filteredTrends}
              svgRef={svgRef}
              svgWidth={dimensions.width}
              svgHeight={dimensions.height}
              onSelect={setSelectedSnapshot}
              selectedId={selectedSnapshot?.id ?? null}
            />
          )}
        </svg>
      </div>

      {/* Tooltip panel */}
      <BubbleTooltip
        snapshot={selectedSnapshot}
        onClose={() => setSelectedSnapshot(null)}
      />
    </div>
  );
}
