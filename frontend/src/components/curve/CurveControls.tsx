"use client";
import { Category, CATEGORY_COLORS } from "@/lib/types";
import { motion } from "framer-motion";

interface CurveControlsProps {
  activeCategories: Set<Category>;
  onToggle: (category: Category) => void;
}

const ALL_CATEGORIES: Category[] = ["CLOTHING", "ACCESSORY", "JEWELRY", "GENERAL"];

const CATEGORY_LABELS: Record<Category, string> = {
  CLOTHING: "Clothing",
  ACCESSORY: "Accessories",
  JEWELRY: "Jewellery",
  GENERAL: "General",
};

export function CurveControls({ activeCategories, onToggle }: CurveControlsProps) {
  return (
    <div className="flex gap-2 flex-wrap">
      {ALL_CATEGORIES.map((cat) => {
        const isActive = activeCategories.has(cat);
        const color = CATEGORY_COLORS[cat];

        return (
          <motion.button
            key={cat}
            onClick={() => onToggle(cat)}
            whileTap={{ scale: 0.95 }}
            className="flex items-center gap-1.5 px-3 py-1.5 text-xs uppercase tracking-wider transition-all duration-200"
            style={{
              border: `1px solid ${isActive ? color : "#232323"}`,
              color: isActive ? color : "#444440",
              background: isActive ? `${color}10` : "transparent",
              letterSpacing: "0.12em",
              fontSize: "9px",
            }}
          >
            <span
              className="w-1.5 h-1.5 rounded-full inline-block"
              style={{ background: isActive ? color : "#444440" }}
            />
            {CATEGORY_LABELS[cat]}
          </motion.button>
        );
      })}
    </div>
  );
}
