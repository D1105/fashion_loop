"use client";
import { Phase, PHASE_LABELS } from "@/lib/types";
import { phaseScoreToSVG } from "@/lib/curve-math";

interface PhaseLabelsProps {
  svgWidth: number;
  svgHeight: number;
  paddingX?: number;
  paddingY?: number;
}

const PHASE_POSITIONS: Array<{ phase: Phase; score: number }> = [
  { phase: "INNOVATORS", score: 0.08 },
  { phase: "EARLY_ADOPTERS", score: 0.25 },
  { phase: "EARLY_MAJORITY", score: 0.50 },
  { phase: "LATE_MAJORITY", score: 0.75 },
  { phase: "LAGGARDS", score: 0.92 },
];

export function PhaseLabels({
  svgWidth,
  svgHeight,
  paddingX = 60,
  paddingY = 40,
}: PhaseLabelsProps) {
  return (
    <g className="phase-labels">
      {PHASE_POSITIONS.map(({ phase, score }) => {
        const { x } = phaseScoreToSVG(score, svgWidth, svgHeight, paddingX, paddingY);
        const y = svgHeight - paddingY + 20;

        return (
          <g key={phase}>
            {/* tick line */}
            <line
              x1={x}
              y1={svgHeight - paddingY}
              x2={x}
              y2={svgHeight - paddingY + 6}
              stroke="#444440"
              strokeWidth={1}
            />
            {/* label */}
            <text
              x={x}
              y={y + 10}
              textAnchor="middle"
              fill="#444440"
              fontSize="9"
              fontFamily="Space Grotesk, sans-serif"
              letterSpacing="0.15em"
              style={{ textTransform: "uppercase" }}
            >
              {PHASE_LABELS[phase]}
            </text>
          </g>
        );
      })}

      {/* baseline */}
      <line
        x1={paddingX}
        y1={svgHeight - paddingY}
        x2={svgWidth - paddingX}
        y2={svgHeight - paddingY}
        stroke="#232323"
        strokeWidth={1}
      />
    </g>
  );
}
