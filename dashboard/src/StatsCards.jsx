import { useQuery } from "@tanstack/react-query";
import api from "./api";

function Card({ label, value, color }) {
  return (
    <div
      style={{
        border: "1px solid #ddd",
        borderRadius: 8,
        padding: "12px 20px",
        minWidth: 140,
      }}
    >
      <div style={{ fontSize: 13, color: "#666" }}>{label}</div>
      <div style={{ fontSize: 28, fontWeight: 600, color }}>{value}</div>
    </div>
  );
}

export default function StatsCards() {
  // same query key as the table, so React Query shares one request
  const { data } = useQuery({
    queryKey: ["events"],
    queryFn: async () => (await api.get("/events/")).data,
    refetchInterval: 5000,
  });

  if (!data) return null;

  const total = data.length;
  const delivered = data.filter((e) => e.attempts.some((a) => a.success)).length;
  const pending = data.filter((e) => e.attempts.length === 0).length;
  const failed = total - delivered - pending;

  const finished = delivered + failed;
  const rate = finished === 0 ? "-" : `${Math.round((delivered / finished) * 100)}%`;

  return (
    <div style={{ display: "flex", gap: 16, margin: "16px 0", flexWrap: "wrap" }}>
      <Card label="Total events" value={total} />
      <Card label="Delivered" value={delivered} color="green" />
      <Card label="Failed" value={failed} color="red" />
      <Card label="Success rate" value={rate} />
    </div>
  );
}