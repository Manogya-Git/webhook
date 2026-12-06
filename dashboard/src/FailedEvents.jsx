import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import api from "./api";

export default function FailedEvents({ onUnauthorized }) {
  const queryClient = useQueryClient();

  const { data, isLoading, error } = useQuery({
    queryKey: ["failed"],
    queryFn: async () => (await api.get("/events/failed/")).data,
    refetchInterval: 5000,
  });

  const replay = useMutation({
    mutationFn: (id) => api.post(`/events/${id}/replay/`),
    onSuccess: () => {
      // refresh both lists after a short delay, so the worker can finish
      setTimeout(() => {
        queryClient.invalidateQueries({ queryKey: ["failed"] });
        queryClient.invalidateQueries({ queryKey: ["events"] });
      }, 2000);
    },
  });

  if (isLoading) return <p>Loading...</p>;

  if (error) {
    if (error.response?.status === 401) {
      onUnauthorized();
      return null;
    }
    return <p style={{ color: "red" }}>Could not load failed events.</p>;
  }

  if (data.length === 0) return <p>No failed events. 🎉</p>;

  return (
    <table border="1" cellPadding="6" style={{ borderCollapse: "collapse" }}>
      <thead>
        <tr>
          <th>ID</th>
          <th>Type</th>
          <th>Attempts</th>
          <th>Last error</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        {[...data].reverse().map((e) => {
          const last = e.attempts[e.attempts.length - 1];
          return (
            <tr key={e.id}>
              <td>{e.id}</td>
              <td>{e.event_type}</td>
              <td>{e.attempts.length}</td>
              <td>{last?.error || "-"}</td>
              <td>
                <button
                  onClick={() => replay.mutate(e.id)}
                  disabled={replay.isPending}
                >
                  Replay
                </button>
              </td>
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}