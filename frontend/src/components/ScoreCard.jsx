// ScoreCard — displays one dimension score with a coloured progress bar
// Props:
//   dimension: string  e.g. "emotional_intelligence"
//   value:     number  1–5

const COLORS = {
  excellent: "#4ade80",
  good:      "#facc15",
  poor:      "#f87171",
};

function scoreColor(value) {
  if (value >= 4) return COLORS.excellent;
  if (value >= 2.5) return COLORS.good;
  return COLORS.poor;
}

export default function ScoreCard({ dimension = "", value = 0 }) {
  const label = dimension.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
  const pct = ((value / 5) * 100).toFixed(0);
  const color = scoreColor(value);

  return (
    <div className="score-card">
      <div className="score-card__header">
        <span className="score-card__label">{label}</span>
        <span className="score-card__value" style={{ color }}>
          {Number(value).toFixed(1)} <small>/ 5</small>
        </span>
      </div>
      <div className="score-card__bar-track">
        <div
          className="score-card__bar-fill"
          style={{ width: `${pct}%`, background: color }}
        />
      </div>
    </div>
  );
}
