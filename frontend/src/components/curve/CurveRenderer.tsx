"use client";
import { useEffect, useRef } from "react";
import * as d3 from "d3";
import { TrendSnapshot, CATEGORY_COLORS } from "@/lib/types";
import {
  generateCurvePoints,
  phaseScoreToSVG,
  adoptionIndexToRadius,
} from "@/lib/curve-math";

interface BubbleNode extends d3.SimulationNodeDatum {
  snapshot: TrendSnapshot;
  targetX: number;
  targetY: number;
  radius: number;
}

interface CurveRendererProps {
  trends: TrendSnapshot[];
  svgRef: React.RefObject<SVGSVGElement | null>;
  svgWidth: number;
  svgHeight: number;
  paddingX?: number;
  paddingY?: number;
  onSelect: (snapshot: TrendSnapshot | null) => void;
  selectedId: string | null;
}

export function CurveRenderer({
  trends,
  svgRef,
  svgWidth,
  svgHeight,
  paddingX = 60,
  paddingY = 50,
  onSelect,
  selectedId,
}: CurveRendererProps) {
  const simulationRef = useRef<d3.Simulation<BubbleNode, undefined> | null>(null);

  useEffect(() => {
    if (!svgRef.current || svgWidth === 0) return;

    const svg = d3.select(svgRef.current);

    // Clear previous render
    svg.select(".curve-group").remove();
    const g = svg.append("g").attr("class", "curve-group");

    // ── Bell curve path ──────────────────────────────────────────────────
    const points = generateCurvePoints(300);
    const lineGen = d3
      .line<[number, number]>()
      .x(([x]) => paddingX + x * (svgWidth - paddingX * 2))
      .y(([, y]) => svgHeight - paddingY - y * (svgHeight - paddingY * 2))
      .curve(d3.curveCatmullRom.alpha(0.5));

    // Glow copy
    g.append("path")
      .datum(points)
      .attr("d", lineGen)
      .attr("fill", "none")
      .attr("stroke", "#C4A882")
      .attr("stroke-width", 1.5)
      .attr("opacity", 0.12);

    // Main curve
    g.append("path")
      .datum(points)
      .attr("d", lineGen)
      .attr("fill", "none")
      .attr("stroke", "#323230")
      .attr("stroke-width", 1);

    // ── Bubble force layout ──────────────────────────────────────────────
    const nodes: BubbleNode[] = trends.map((snap) => {
      const { x, y } = phaseScoreToSVG(
        snap.phase_score,
        svgWidth,
        svgHeight,
        paddingX,
        paddingY
      );
      return {
        snapshot: snap,
        targetX: x,
        targetY: y,
        radius: adoptionIndexToRadius(snap.adoption_index),
        x,
        y,
      };
    });

    // Stop previous simulation
    simulationRef.current?.stop();

    const simulation = d3
      .forceSimulation(nodes)
      .force(
        "x",
        d3.forceX<BubbleNode>((d) => d.targetX).strength(0.85)
      )
      .force(
        "y",
        d3.forceY<BubbleNode>((d) => d.targetY).strength(0.6)
      )
      .force(
        "collide",
        d3.forceCollide<BubbleNode>((d) => d.radius + 5)
      )
      .stop();

    simulationRef.current = simulation;

    // Run synchronously for initial layout
    for (let i = 0; i < 250; i++) simulation.tick();

    // ── Draw bubbles ─────────────────────────────────────────────────────
    const bubbleG = g
      .selectAll<SVGGElement, BubbleNode>(".bubble")
      .data(nodes, (d) => d.snapshot.id)
      .enter()
      .append("g")
      .attr("class", "bubble")
      .attr("transform", (d) => `translate(${d.x!},${d.y!})`)
      .style("cursor", "pointer")
      .on("click", (_, d) => {
        onSelect(
          selectedId === d.snapshot.id ? null : d.snapshot
        );
      });

    // Rising glow
    bubbleG
      .filter((d) => d.snapshot.momentum_score > 0.2)
      .append("circle")
      .attr("r", (d) => d.radius + 10)
      .attr("fill", (d) => CATEGORY_COLORS[d.snapshot.trend_category ?? "GENERAL"])
      .attr("opacity", 0.05);

    // Main circle
    bubbleG
      .append("circle")
      .attr("r", (d) => d.radius)
      .attr("fill", (d) => CATEGORY_COLORS[d.snapshot.trend_category ?? "GENERAL"])
      .attr("fill-opacity", (d) =>
        d.snapshot.id === selectedId ? 0.22 : 0.1
      )
      .attr("stroke", (d) => CATEGORY_COLORS[d.snapshot.trend_category ?? "GENERAL"])
      .attr("stroke-width", (d) => (d.snapshot.id === selectedId ? 1.5 : 0.75))
      .attr("stroke-dasharray", (d) =>
        d.snapshot.is_bubble ? "4 3" : null
      )
      .attr("opacity", (d) =>
        d.snapshot.momentum_score < -0.5 ? 0.4 : d.snapshot.id === selectedId ? 1 : 0.75
      );

    // Selection ring
    bubbleG
      .filter((d) => d.snapshot.id === selectedId)
      .append("circle")
      .attr("r", (d) => d.radius + 5)
      .attr("fill", "none")
      .attr("stroke", (d) => CATEGORY_COLORS[d.snapshot.trend_category ?? "GENERAL"])
      .attr("stroke-width", 0.75)
      .attr("opacity", 0.5);

    // Labels
    bubbleG
      .append("text")
      .attr("y", (d) => d.radius + 11)
      .attr("text-anchor", "middle")
      .attr("fill", (d) => CATEGORY_COLORS[d.snapshot.trend_category ?? "GENERAL"])
      .attr("font-size", "8.5")
      .attr("font-family", "Space Grotesk, sans-serif")
      .attr("letter-spacing", "0.08em")
      .attr("opacity", (d) =>
        d.snapshot.momentum_score < -0.5 ? 0.35 : d.snapshot.id === selectedId ? 1 : 0.7
      )
      .text((d) => (d.snapshot.trend_name ?? "").toUpperCase());

    // Bubble overhype dot
    bubbleG
      .filter((d) => d.snapshot.is_bubble)
      .append("circle")
      .attr("cx", (d) => d.radius - 4)
      .attr("cy", (d) => -d.radius + 4)
      .attr("r", 3)
      .attr("fill", (d) => CATEGORY_COLORS[d.snapshot.trend_category ?? "GENERAL"])
      .attr("opacity", 0.9);
  }, [trends, svgWidth, svgHeight, paddingX, paddingY, selectedId, onSelect, svgRef]);

  return null;
}
