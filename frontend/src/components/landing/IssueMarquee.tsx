import { TrendSnapshot } from "@/lib/types";

interface IssueMarqueeProps {
  trends: TrendSnapshot[];
}

export function IssueMarquee({ trends }: IssueMarqueeProps) {
  if (!trends.length) return null;

  const rising = trends.filter((t) => t.momentum_score > 0.2).slice(0, 6);
  const fading = trends.filter((t) => t.momentum_score < -0.4).slice(0, 4);

  const items = [
    ...rising.map((t) => `↑ ${t.trend_name}`),
    "·",
    ...fading.map((t) => `↓ ${t.trend_name}`),
    "·",
  ];

  // Duplicate for seamless loop
  const doubled = [...items, ...items];

  return (
    <div
      className="border-t border-b overflow-hidden py-2"
      style={{ borderColor: "#181818" }}
    >
      <div className="flex animate-marquee whitespace-nowrap">
        {doubled.map((item, i) => (
          <span
            key={i}
            className="inline-block px-6 text-xs uppercase"
            style={{
              color: item.startsWith("↑")
                ? "#C4A882"
                : item.startsWith("↓")
                ? "#444440"
                : "#232323",
              letterSpacing: "0.15em",
              fontSize: "9px",
              fontFamily: "Space Grotesk, sans-serif",
            }}
          >
            {item}
          </span>
        ))}
      </div>
    </div>
  );
}
