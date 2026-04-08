/**
 * Bell curve mathematics for the Rogers diffusion curve.
 * The x-axis maps to phase_score (0–1).
 * The y-axis is normalized Gaussian output (0–1).
 */

const MU = 0.5;
const SIGMA = 0.15;

/**
 * Normalized bell curve value at x ∈ [0, 1].
 * Returns value in [0, 1] (peak = 1 at x = MU).
 */
export function bellCurveY(x: number, mu = MU, sigma = SIGMA): number {
  return Math.exp(-Math.pow(x - mu, 2) / (2 * sigma * sigma));
}

/**
 * Generate an array of [x, y] points for the bell curve path.
 */
export function generateCurvePoints(
  steps = 200,
  mu = MU,
  sigma = SIGMA
): Array<[number, number]> {
  return Array.from({ length: steps }, (_, i) => {
    const x = i / (steps - 1);
    return [x, bellCurveY(x, mu, sigma)];
  });
}

/**
 * Map a phase_score (0–1) to SVG coordinates.
 */
export function phaseScoreToSVG(
  phaseScore: number,
  svgWidth: number,
  svgHeight: number,
  paddingX = 60,
  paddingY = 40
): { x: number; y: number } {
  const usableWidth = svgWidth - paddingX * 2;
  const usableHeight = svgHeight - paddingY * 2;

  const x = paddingX + phaseScore * usableWidth;
  const curveNorm = bellCurveY(phaseScore);
  // Curve goes from bottom (y = svgHeight - paddingY) to top (y = paddingY)
  const y = svgHeight - paddingY - curveNorm * usableHeight;

  return { x, y };
}

/**
 * Radius for a bubble based on adoption_index (0–100).
 */
export function adoptionIndexToRadius(
  adoptionIndex: number,
  minR = 10,
  maxR = 36
): number {
  const normalized = Math.min(Math.max(adoptionIndex / 100, 0), 1);
  return minR + normalized * (maxR - minR);
}
