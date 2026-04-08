"use client";
import { useEffect, useRef, useState } from "react";
import * as d3 from "d3";
import { SpiralGraph, Trend, CATEGORY_COLORS } from "@/lib/types";

interface SpiralViewProps {
  graph: SpiralGraph;
}

interface SpiralNode {
  trend: Trend;
  theta: number;
  r: number;
  x: number;
  y: number;
}

// Map a year to spiral angle (theta). One full revolution ≈ 10 years.
function yearToTheta(yearStr: string): number {
  const year = new Date(yearStr).getFullYear() || 2020;
  const base = 2000;
  return ((year - base) / 10) * 2 * Math.PI;
}

// Archimedean spiral: r = a + b*theta
function spiralRadius(theta: number, a = 40, b = 22): number {
  return a + b * Math.abs(theta);
}

function toPolar(theta: number, r: number, cx: number, cy: number) {
  return {
    x: cx + r * Math.cos(theta - Math.PI / 2),
    y: cy + r * Math.sin(theta - Math.PI / 2),
  };
}

export function SpiralView({ graph }: SpiralViewProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const svgRef = useRef<SVGSVGElement>(null);
  const [dims, setDims] = useState({ width: 0, height: 0 });
  const [selected, setSelected] = useState<Trend | null>(null);

  useEffect(() => {
    if (!containerRef.current) return;
    const obs = new ResizeObserver((entries) => {
      const { width, height } = entries[0].contentRect;
      setDims({ width, height });
    });
    obs.observe(containerRef.current);
    return () => obs.disconnect();
  }, []);

  useEffect(() => {
    if (!svgRef.current || dims.width === 0 || !graph.nodes.length) return;

    const svg = d3.select(svgRef.current);
    svg.selectAll("*").remove();

    const cx = dims.width / 2;
    const cy = dims.height / 2;

    const g = svg.append("g").attr("class", "spiral-group");

    // ── Draw spiral path ─────────────────────────────────────────────────
    const thetaSteps = d3.range(0, 6 * Math.PI, 0.05);
    const spiralPoints = thetaSteps.map((t) => {
      const r = spiralRadius(t);
      return toPolar(t, r, cx, cy);
    });

    const lineGen = d3
      .line<{ x: number; y: number }>()
      .x((d) => d.x)
      .y((d) => d.y)
      .curve(d3.curveCatmullRom);

    g.append("path")
      .datum(spiralPoints)
      .attr("d", lineGen)
      .attr("fill", "none")
      .attr("stroke", "#1A1A1A")
      .attr("stroke-width", 1);

    // ── Place trend nodes ────────────────────────────────────────────────
    const slugToNode: Record<string, SpiralNode> = {};

    const nodes: SpiralNode[] = graph.nodes.map((trend) => {
      const theta = yearToTheta(trend.first_seen_date);
      const r = spiralRadius(theta);
      const { x, y } = toPolar(theta, r, cx, cy);
      const node: SpiralNode = { trend, theta, r, x, y };
      slugToNode[trend.slug] = node;
      return node;
    });

    // ── Draw lineage connections ─────────────────────────────────────────
    graph.edges.forEach(({ parent_slug, child_slug }) => {
      const parent = slugToNode[parent_slug];
      const child = slugToNode[child_slug];
      if (!parent || !child) return;

      g.append("path")
        .attr(
          "d",
          `M${parent.x},${parent.y} C${(parent.x + child.x) / 2},${parent.y} ${(parent.x + child.x) / 2},${child.y} ${child.x},${child.y}`
        )
        .attr("fill", "none")
        .attr("stroke", CATEGORY_COLORS[child.trend.category])
        .attr("stroke-width", 0.75)
        .attr("opacity", 0.25)
        .attr("stroke-dasharray", "3 3");
    });

    // ── Draw nodes ───────────────────────────────────────────────────────
    const nodeG = g
      .selectAll<SVGGElement, SpiralNode>(".snode")
      .data(nodes)
      .enter()
      .append("g")
      .attr("class", "snode")
      .attr("transform", (d) => `translate(${d.x},${d.y})`)
      .style("cursor", "pointer")
      .on("click", (_, d) => {
        setSelected((prev) => (prev?.id === d.trend.id ? null : d.trend));
      });

    nodeG
      .append("circle")
      .attr("r", 6)
      .attr("fill", (d) => CATEGORY_COLORS[d.trend.category])
      .attr("fill-opacity", 0.15)
      .attr("stroke", (d) => CATEGORY_COLORS[d.trend.category])
      .attr("stroke-width", 0.75)
      .attr("opacity", 0.8);

    nodeG
      .append("text")
      .attr("y", -10)
      .attr("text-anchor", "middle")
      .attr("fill", (d) => CATEGORY_COLORS[d.trend.category])
      .attr("font-size", "8")
      .attr("font-family", "Space Grotesk, sans-serif")
      .attr("letter-spacing", "0.06em")
      .attr("opacity", 0.7)
      .text((d) => d.trend.name.toUpperCase());

    // Year labels on spiral
    [2005, 2010, 2015, 2020, 2025].forEach((year) => {
      const theta = yearToTheta(`${year}-01-01`);
      const r = spiralRadius(theta);
      const { x, y } = toPolar(theta, r, cx, cy);
      g.append("text")
        .attr("x", x)
        .attr("y", y + 18)
        .attr("text-anchor", "middle")
        .attr("fill", "#232323")
        .attr("font-size", "8")
        .attr("font-family", "Space Grotesk, sans-serif")
        .attr("letter-spacing", "0.1em")
        .text(year.toString());
    });
  }, [graph, dims, selected]);

  return (
    <div className="relative w-full h-full flex flex-col gap-4">
      <div ref={containerRef} className="flex-1 w-full relative" style={{ minHeight: "70vh" }}>
        <svg
          ref={svgRef}
          width={dims.width}
          height={dims.height || 600}
          style={{ display: "block" }}
        />

        {/* Selected trend info */}
        {selected && (
          <div
            className="absolute bottom-6 left-6 w-64 p-5 space-y-3"
            style={{ background: "#111111", border: "1px solid #232323" }}
          >
            <button
              onClick={() => setSelected(null)}
              className="absolute top-3 right-3"
              style={{ color: "#444440", fontSize: "9px" }}
            >
              ✕
            </button>
            <div
              className="text-xs uppercase tracking-wider"
              style={{ color: CATEGORY_COLORS[selected.category], fontSize: "9px" }}
            >
              {selected.category.toLowerCase()}
            </div>
            <h3
              style={{ fontFamily: "DM Serif Display, serif", color: "#FAFAF8", fontSize: "16px" }}
            >
              {selected.name}
            </h3>
            <p style={{ color: "#888884", fontSize: "11px", lineHeight: "1.6" }}>
              {selected.description}
            </p>
            {selected.transformation_note && (
              <p style={{ color: "#C4A882", fontSize: "10px", lineHeight: "1.5", borderTop: "1px solid #232323", paddingTop: "8px" }}>
                <span style={{ color: "#444440", display: "block", marginBottom: "2px", fontSize: "8px", letterSpacing: "0.15em", textTransform: "uppercase" }}>
                  Transformation
                </span>
                {selected.transformation_note}
              </p>
            )}
            <p style={{ color: "#444440", fontSize: "9px" }}>
              First seen: {selected.first_seen_date.slice(0, 7)}
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
