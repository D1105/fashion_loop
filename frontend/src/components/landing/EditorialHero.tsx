interface EditorialHeroProps {
  label: string;
  snapshotDate: string;
  editorialNote: string;
}

export function EditorialHero({
  label,
  snapshotDate,
  editorialNote,
}: EditorialHeroProps) {
  const formattedDate = new Date(snapshotDate).toLocaleDateString("en-GB", {
    day: "numeric",
    month: "long",
    year: "numeric",
  });

  return (
    <div className="space-y-8">
      {/* Issue meta */}
      <div className="flex items-center gap-4">
        <span
          className="text-xs uppercase tracking-ultra"
          style={{ color: "#444440", letterSpacing: "0.25em", fontSize: "9px" }}
        >
          {label}
        </span>
        <span style={{ color: "#232323", fontSize: "9px" }}>—</span>
        <span
          className="text-xs"
          style={{ color: "#444440", fontSize: "9px", fontVariantNumeric: "tabular-nums" }}
        >
          {formattedDate}
        </span>
      </div>

      {/* Hero headline */}
      <h1
        className="text-5xl md:text-6xl lg:text-7xl leading-none"
        style={{
          fontFamily: "DM Serif Display, serif",
          fontWeight: 400,
          color: "#FAFAF8",
          maxWidth: "14ch",
        }}
      >
        Where fashion
        <br />
        <em style={{ color: "#C4A882" }}>moves</em> now.
      </h1>

      {/* Editorial note */}
      <p
        className="max-w-lg leading-relaxed"
        style={{
          color: "#888884",
          fontSize: "13px",
          fontFamily: "Space Grotesk, sans-serif",
          lineHeight: "1.7",
        }}
      >
        {editorialNote}
      </p>
    </div>
  );
}
