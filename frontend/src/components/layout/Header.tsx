import Link from "next/link";

interface HeaderProps {
  activePath?: string;
}

export function Header({ activePath }: HeaderProps) {
  return (
    <nav
      className="flex items-center justify-between px-8 py-5 border-b"
      style={{ borderColor: "#181818" }}
    >
      <Link
        href="/"
        style={{
          fontFamily: "Space Grotesk, sans-serif",
          letterSpacing: "0.3em",
          color: "#FAFAF8",
          textDecoration: "none",
          fontSize: "11px",
          textTransform: "uppercase",
        }}
      >
        Fashion Loop
      </Link>

      <div className="flex items-center gap-8">
        {[
          { href: "/curve", label: "Curve" },
          { href: "/spiral", label: "Spiral" },
        ].map(({ href, label }) => (
          <Link
            key={href}
            href={href}
            style={{
              color: activePath === href ? "#C4A882" : "#444440",
              textDecoration: "none",
              fontSize: "9px",
              letterSpacing: "0.18em",
              textTransform: "uppercase",
              transition: "color 0.2s",
            }}
          >
            {label}
          </Link>
        ))}
      </div>
    </nav>
  );
}
