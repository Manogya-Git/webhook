import { useState } from "react";
import { Routes, Route, Navigate, NavLink, useNavigate } from "react-router-dom";
import Login from "./Login";
import EventsTable from "./EventsTable";
import FailedEvents from "./FaildeEvents";
import StatsCards from "./StatsCards";

export default function App() {
  const [loggedIn, setLoggedIn] = useState(!!localStorage.getItem("access"));
  const navigate = useNavigate();

  function logout() {
    localStorage.removeItem("access");
    localStorage.removeItem("refresh");
    setLoggedIn(false);
  }

  if (!loggedIn) {
    return (
      <Login
        onLogin={() => {
          setLoggedIn(true);
          navigate("/events", { replace: true });
        }}
      />
    );
  }

  return (
    <div style={{ padding: 24 }}>
      <div style={{ display: "flex", justifyContent: "space-between" }}>
        <nav style={{ display: "flex", gap: 16 }}>
          <NavLink to="/events">Events</NavLink>
          <NavLink to="/failed">Failed</NavLink>
        </nav>
        <button onClick={logout}>Log out</button>
      </div>

      <Routes>
        <Route
  path="/events"
  element={
    <>
      <StatsCards />
      <EventsTable onUnauthorized={logout} />
    </>
  }
/>
        <Route path="/failed" element={<FailedEvents onUnauthorized={logout} />} />
        <Route path="*" element={<Navigate to="/events" replace />} />
      </Routes>
    </div>
  );
}