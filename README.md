# Fashion Loop

Fashion trend diffusion — applying Rogers' Innovation Curve to fashion.

## Concept

Fashion concepts plotted on the Diffusion of Innovations bell curve:
- **Rising** (left slope): Innovators → Early Adopters picking up the concept
- **Peak** (top): Early Majority — maximum adoption velocity
- **Fading** (right slope): Late Majority → Laggards — trend being absorbed

Combined with the **fashion spiral** — some trends return transformed, carrying forward aesthetic DNA across decades.

## Pages

| Route | Description |
|-------|-------------|
| `/` | Editorial landing — snapshot overview |
| `/curve` | Interactive diffusion curve with trend bubbles |
| `/spiral` | Archimedean spiral showing trend lineage |

## Architecture

```
fashion_loop/
├── frontend/    # Next.js 14 + TypeScript + Tailwind + D3.js
├── backend/     # Python FastAPI + SQLite
│   └── pipeline/  # Data collectors + Claude API classification
├── scripts/     # Seed and export scripts
└── data/        # SQLite DB + snapshot JSONs
```

## Setup

### Backend

```bash
pip install -r backend/requirements.txt
cp .env.example .env  # add your ANTHROPIC_API_KEY
python scripts/seed_db.py
uvicorn backend.app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
cp ../.env.example .env.local  # set NEXT_PUBLIC_API_URL
npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

### Running the Pipeline

```bash
# Dry run (no DB writes)
python backend/pipeline/run_pipeline.py --dry-run

# Full run
python backend/pipeline/run_pipeline.py --sources google,rss,reddit
```

## Design

**Dark editorial** — referencing *System Magazine*, *AnOther*, *Dazed*.

- Background `#0A0A0A`, text `#FAFAF8`
- Accent `#C4A882` (warm sand) for clothing/rising trends
- Typography: DM Serif Display (editorial) + Space Grotesk (data)

## Category Colors

| Category | Color |
|----------|-------|
| Clothing | `#C4A882` warm sand |
| Accessory | `#8BA5A0` mineral teal |
| Jewellery | `#B8A9C9` soft lilac |
| General | `#FAFAF8` near-white |
