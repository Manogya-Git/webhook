import { useState } from "react";
import Login from "./Login";

export default function App() {
  const [loggedIn, setLoggedIn] = useState(!!localStorage.getItem("access"));

  function logout() {
    localStorage.removeItem("access");
    localStorage.removeItem("refresh");
    setLoggedIn(false);
  }

  if (!loggedIn) {
    return <Login onLogin={() => setLoggedIn(true)} />;
  }

  return (
    <div style={{ padding: 24 }}>
      <h2>Logged in</h2>
      <button onClick={logout}>Log out</button>
    </div>
  );
}