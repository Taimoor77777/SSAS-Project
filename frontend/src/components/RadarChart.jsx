import {
  Radar,
  RadarChart as RechartsRadar,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  ResponsiveContainer,
  Tooltip,
} from "recharts";

// dimensions: array of { dimension: string, value: number }
export default function RadarChart({ dimensions = [] }) {
  const data = dimensions.map(({ dimension, value }) => ({
    subject: dimension.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase()),
    value,
    fullMark: 5,
  }));

  if (!data.length) {
    return <p className="empty-state">No dimension data available.</p>;
  }

  return (
    <div className="radar-wrapper">
      <ResponsiveContainer width="100%" height={340}>
        <RechartsRadar data={data} cx="50%" cy="50%" outerRadius="75%">
          <PolarGrid stroke="rgba(255,255,255,0.1)" />
          <PolarAngleAxis
            dataKey="subject"
            tick={{ fill: "var(--text-secondary)", fontSize: 12 }}
          />
          <PolarRadiusAxis
            angle={30}
            domain={[0, 5]}
            tick={{ fill: "var(--text-secondary)", fontSize: 10 }}
          />
          <Radar
            name="Score"
            dataKey="value"
            stroke="var(--accent)"
            fill="var(--accent)"
            fillOpacity={0.35}
          />
          <Tooltip
            contentStyle={{
              background: "var(--surface)",
              border: "1px solid var(--border)",
              borderRadius: "8px",
              color: "var(--text-primary)",
            }}
          />
        </RechartsRadar>
      </ResponsiveContainer>
    </div>
  );
}
