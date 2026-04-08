"use client";
import { TrendSnapshot, CATEGORY_COLORS, PHASE_LABELS } from "@/lib/types";
import { motion, AnimatePresence } from "framer-motion";

interface BubbleTooltipProps {
  snapshot: TrendSnapshot | null;
  onClose: () => void;
}

const MOMENTUM_LABEL = (m: number) => {
  if (m > 0.5) return "rapidly rising";
  if (m > 0.2) return "rising";
  if (m > -0.2) return "holding";
  if (m > -0.5) return "declining";
  return "fading";
};

export function BubbleTooltip({ snapshot, onClose }: BubbleTooltipProps) {
  return (
    <AnimatePresence>
      {snapshot && (
        <motion.div
          key={snapshot.id}
          initial={{ opacity: 0, x: 24 }}
          animate={{ opacity: 1, x: 0 }}
          exit={{ opacity: 0, x: 24 }}
          transition={{ duration: 0.2, ease: "easeOut" }}
          className="fixed right-6 top-1/2 -translate-y-1/2 w-72 z-50"
        >
          <div
            className="rounded-none border p-6 space-y-4"
            style={{
              background: "#111111",
              borderColor: "#232323",
            }}
          >
            {/* Close */}
            <button
              onClick={onClose}
              className="absolute top-4 right-4 text-muted hover:text-primary transition-colors text-xs"
              style={{ color: "#444440" }}
            >
              ✕
            </button>

            {/* Category pill */}
            <div
              className="inline-block text-xs uppercase tracking-widest px-2 py-0.5"
              style={{
                color: CATEGORY_COLORS[snapshot.trend_category ?? "GENERAL"],
                border: `1px solid ${CATEGORY_COLORS[snapshot.trend_category ?? "GENERAL"]}`,
                opacity: 0.8,
              }}
            >
              {snapshot.trend_category?.toLowerCase()}
            </div>

            {/* Name */}
            <h3
              className="text-xl leading-tight"
              style={{ fontFamily: "DM Serif Display, serif", color: "#FAFAF8" }}
            >
              {snapshot.trend_name}
            </h3>

            {/* Description */}
            <p className="text-xs leading-relaxed" style={{ color: "#888884" }}>
              {snapshot.trend_description}
            </p>

            {/* Stats */}
            <div className="space-y-2 pt-2 border-t" style={{ borderColor: "#232323" }}>
              <StatRow
                label="Phase"
                value={PHASE_LABELS[snapshot.phase]}
                color="#FAFAF8"
              />
              <StatRow
                label="Momentum"
                value={MOMENTUM_LABEL(snapshot.momentum_score)}
                color={
                  snapshot.momentum_score > 0
                    ? "#C4A882"
                    : snapshot.momentum_score < -0.5
                    ? "#444440"
                    : "#888884"
                }
              />
              <StatRow
                label="Adoption"
                value={`${snapshot.adoption_index.toFixed(0)} / 100`}
                color="#888884"
              />
              {snapshot.is_bubble && (
                <StatRow label="Status" value="overhyped" color="#B8A9C9" />
              )}
            </div>

            {/* Tags */}
            {snapshot.trend_tags.length > 0 && (
              <div className="flex flex-wrap gap-1.5 pt-1">
                {snapshot.trend_tags.slice(0, 4).map((tag) => (
                  <span
                    key={tag}
                    className="text-xs px-1.5 py-0.5"
                    style={{
                      background: "#181818",
                      color: "#444440",
                      border: "1px solid #232323",
                    }}
                  >
                    {tag}
                  </span>
                ))}
              </div>
            )}
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}

function StatRow({
  label,
  value,
  color,
}: {
  label: string;
  value: string;
  color: string;
}) {
  return (
    <div className="flex justify-between items-baseline">
      <span className="text-xs uppercase tracking-wider" style={{ color: "#444440", fontSize: "9px" }}>
        {label}
      </span>
      <span className="text-xs" style={{ color, fontVariantNumeric: "tabular-nums" }}>
        {value}
      </span>
    </div>
  );
}
