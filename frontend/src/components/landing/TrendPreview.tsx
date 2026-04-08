import { TrendSnapshot, CATEGORY_COLORS } from "@/lib/types";
import {
  generateCurvePoints,
  phaseScoreToSVG,
  adoptionIndexToRadius,
} from "@/lib/curve-math";

interface TrendPreviewProps {
  trends: TrendSnapshot[];
}

const W = 420;
const H = 180;
const PX = 30;
const PY = 24;

export function TrendPreview({ trends }: TrendPreviewProps) {
  const points = generateCurvePoints(200);

  // Build SVG path string manually (no D3 on server)
  const usableW = W - PX * 2;
  const usableH = H - PY * 2;

  const pathD = points
    .map(([x, y], i) => {
      const svgX = PX + x * usableW;
      const svgY = H - PY - y * usableH;
      return `${i === 0 ? "M" : "L"} ${svgX.toFixed(1)},${svgY.toFixed(1)}`;
    })
    .join(" ");

  return (
    <svg
      viewBox={`0 0 ${W} ${H}`}
      width={W}
      height={H}
      style={{ display: "block", maxWidth: "100%" }}
      aria-hidden="true"
    >
      {/* Glow curve */}
      <path d={pathD} fill="none" stroke="#C4A882" strokeWidth="1" opacity="0.1" />
      {/* Main curve */}
      <path d={pathD} fill="none" stroke="#232323" strokeWidth="0.75" />

      {/* Baseline */}
      <line
        x1={PX}
        y1={H - PY}
        x2={W - PX}
        y2={H - PY}
        stroke="#181818"
        strokeWidth="0.75"
      />

      {/* Bubbles — top 10 by adoption */}
      {trends.slice(0, 14).map((snap) => {
        const svgX = PX + snap.phase_score * usableW;
        const curveY = H - PY - (Math.exp(-Math.pow(snap.phase_score - 0.5, 2) / (2 * 0.15 * 0.15))) * usableH;
        const r = Math.max(3, Math.min(9, (snap.adoption_index / 100) * 12 + 2));
        const color = CATEGORY_COLORS[snap.trend_category ?? "GENERAL"];

        return (
          <circle
            key={snap.id}
            cx={svgX}
            cy={curveY}
            r={r}
            fill={color}
            fillOpacity={0.12}
            stroke={color}
            strokeWidth={0.5}
            opacity={snap.momentum_score < -0.5 ? 0.3 : 0.7}
          />
        );
      })}
    </svg>
  );
}
