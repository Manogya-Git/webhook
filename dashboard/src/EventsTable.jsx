import { useQuery } from "@tanstack/react-query";
import api from "./api";

function getStatus(attempts) {
  if (attempts.length === 0) return "pending";
  if (attempts.some((a) => a.success)) return "delivered";
  return "failed";
}

const colors = { pending: "#b58900", delivered: "green", failed: "red" };

export default function EventsTable({ onUnauthorized }) {
  const { data, isLoading, error } = useQuery({
    queryKey: ["events"],
    queryFn: async () => (await api.get("/events/")).data,
    refetchInterval: 5000, // refresh every 5 seconds
  });

  if (isLoading) return <p>Loading...</p>;

  if (error) {
    if (error.response?.status === 401) {
      onUnauthorized(); // token expired, so log out
      return null;
    }
    return <p style={{ color: "red" }}>Could not load events.</p>;
  }

  const events = [...data].reverse(); // newest first

  return (
    <table border="1" cellPadding="6" style={{ borderCollapse: "collapse" }}>
      <thead>
        <tr>
          <th>ID</th>
          <th>Type</th>
          <th>Created</th>
          <th>Attempts</th>
          <th>Status</th>
        </tr>
      </thead>
      <tbody>
        {events.map((e) => {
          const status = getStatus(e.attempts);
          return (
            <tr key={e.id}>
              <td>{e.id}</td>
              <td>{e.event_type}</td>
              <td>{new Date(e.created_at).toLocaleString()}</td>
              <td>{e.attempts.length}</td>
              <td style={{ color: colors[status] }}>{status}</td>
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}