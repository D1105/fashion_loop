import Link from "next/link";
import { api } from "@/lib/api";
import { Header } from "@/components/layout/Header";
import { EditorialHero } from "@/components/landing/EditorialHero";
import { TrendPreview } from "@/components/landing/TrendPreview";
import { IssueMarquee } from "@/components/landing/IssueMarquee";

// ISR — revalidate weekly
export const revalidate = 604800;

async function getSnapshot() {
  try {
    return await api.getLatestSnapshot();
  } catch {
    return null;
  }
}

export default async function HomePage() {
  const snapshot = await getSnapshot();

  return (
    <main
      className="min-h-screen flex flex-col"
      style={{ background: "#0A0A0A", color: "#FAFAF8" }}
    >
      <Header activePath="/" />

      {/* Marquee */}
      {snapshot && <IssueMarquee trends={snapshot.trends} />}

      {/* Main content */}
      <div className="flex-1 grid grid-cols-1 lg:grid-cols-2 gap-12 px-8 py-16">
        {/* Left: editorial */}
        <div className="flex flex-col justify-center">
          {snapshot ? (
            <EditorialHero
              label={snapshot.label}
              snapshotDate={snapshot.snapshot_date}
              editorialNote={snapshot.editorial_note}
            />
          ) : (
            <div>
              <h1
                className="text-6xl leading-none mb-6"
                style={{ fontFamily: "DM Serif Display, serif", fontWeight: 400 }}
              >
                Fashion Loop
              </h1>
              <p style={{ color: "#444440", fontSize: "13px" }}>
                Fashion trend diffusion — coming soon.
              </p>
            </div>
          )}

          <div className="mt-12 flex gap-6">
            <Link
              href="/curve"
              className="inline-flex items-center gap-2 px-6 py-3 text-xs uppercase tracking-wider transition-all duration-200"
              style={{
                border: "1px solid #C4A882",
                color: "#C4A882",
                textDecoration: "none",
                letterSpacing: "0.15em",
                fontSize: "9px",
              }}
            >
              View Curve →
            </Link>
            <Link
              href="/spiral"
              className="inline-flex items-center gap-2 px-6 py-3 text-xs uppercase tracking-wider"
              style={{
                border: "1px solid #232323",
                color: "#444440",
                textDecoration: "none",
                letterSpacing: "0.15em",
                fontSize: "9px",
              }}
            >
              View Spiral
            </Link>
          </div>
        </div>

        {/* Right: mini curve preview */}
        <div className="flex items-center justify-center">
          {snapshot && (
            <div className="space-y-4">
              <TrendPreview trends={snapshot.trends} />
              <div className="flex items-center gap-6">
                {[
                  { color: "#C4A882", label: "Clothing" },
                  { color: "#8BA5A0", label: "Accessories" },
                  { color: "#B8A9C9", label: "Jewellery" },
                  { color: "#FAFAF8", label: "General" },
                ].map(({ color, label }) => (
                  <div key={label} className="flex items-center gap-1.5">
                    <div
                      className="w-1.5 h-1.5 rounded-full"
                      style={{ background: color, opacity: 0.7 }}
                    />
                    <span style={{ color: "#444440", fontSize: "9px", letterSpacing: "0.1em", textTransform: "uppercase" }}>
                      {label}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Footer */}
      <footer
        className="px-8 py-5 border-t flex items-center justify-between"
        style={{ borderColor: "#181818" }}
      >
        <span style={{ color: "#232323", fontSize: "9px", letterSpacing: "0.2em", textTransform: "uppercase" }}>
          Fashion Loop
        </span>
        <span style={{ color: "#232323", fontSize: "9px" }}>
          Rogers&apos; Diffusion × Fashion Spiral
        </span>
      </footer>
    </main>
  );
}
