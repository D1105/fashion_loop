"use client";
import { TrendSnapshot, CATEGORY_COLORS } from "@/lib/types";
import { adoptionIndexToRadius } from "@/lib/curve-math";

interface TrendBubbleProps {
  snapshot: TrendSnapshot;
  x: number;
  y: number;
  isSelected: boolean;
  onSelect: (snapshot: TrendSnapshot | null) => void;
}

export function TrendBubble({ snapshot, x, y, isSelected, onSelect }: TrendBubbleProps) {
  const category = snapshot.trend_category ?? "GENERAL";
  const color = CATEGORY_COLORS[category];
  const radius = adoptionIndexToRadius(snapshot.adoption_index);
  const isRising = snapshot.momentum_score > 0.2;
  const isDeclining = snapshot.momentum_score < -0.2;
  const isBubble = snapshot.is_bubble;

  const opacity = isDeclining ? 0.45 : isSelected ? 1 : 0.8;

  return (
    <g
      className="trend-bubble"
      transform={`translate(${x}, ${y})`}
      style={{ cursor: "pointer" }}
      onClick={() => onSelect(isSelected ? null : snapshot)}
    >
      {/* Glow for rising trends */}
      {isRising && (
        <circle
          r={radius + 8}
          fill={color}
          opacity={0.06}
          className="bubble-rising"
        />
      )}

      {/* Selection ring */}
      {isSelected && (
        <circle
          r={radius + 4}
          fill="none"
          stroke={color}
          strokeWidth={1}
          opacity={0.6}
        />
      )}

      {/* Main bubble */}
      <circle
        r={radius}
        fill={color}
        fillOpacity={0.12}
        stroke={color}
        strokeWidth={isBubble ? 1 : 0.75}
        strokeDasharray={isBubble ? "4 3" : undefined}
        opacity={opacity}
        className={isBubble ? "bubble-hype" : undefined}
      />

      {/* Trend name label */}
      <text
        y={radius + 12}
        textAnchor="middle"
        fill={color}
        fontSize="9"
        fontFamily="Space Grotesk, sans-serif"
        letterSpacing="0.05em"
        opacity={opacity}
        style={{ textTransform: "uppercase", pointerEvents: "none" }}
      >
        {snapshot.trend_name}
      </text>

      {/* Bubble indicator dot */}
      {isBubble && (
        <circle
          cx={radius - 3}
          cy={-radius + 3}
          r={3}
          fill={color}
          opacity={0.8}
        />
      )}
    </g>
  );
}
