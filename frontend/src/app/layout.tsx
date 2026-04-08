import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Fashion Loop — Trend Diffusion",
  description:
    "Where fashion concepts sit on the innovation curve. Rising, peak, and fading trends — visualised.",
  openGraph: {
    title: "Fashion Loop",
    description: "Fashion trend diffusion, visualised.",
    type: "website",
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
