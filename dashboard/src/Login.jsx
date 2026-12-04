import { useState } from "react";
import api from "./api";

function BrandMark() {
  return (
    <div className="brand-mark" aria-hidden="true">
      <svg viewBox="0 0 32 32" fill="none">
        <path d="M7 22.5 16 6l9 16.5H7Z" stroke="currentColor" strokeWidth="2.5" strokeLinejoin="round" />
        <path d="m12 19 4-7 4 7" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    </div>
  );
}

export default function Login({ onLogin }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [showPassword, setShowPassword] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const res = await api.post("/token/", { username, password });
      localStorage.setItem("access", res.data.access);
      localStorage.setItem("refresh", res.data.refresh);
      onLogin();
    } catch {
      setError("Those details didn’t match. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="login-page">
      <section className="login-shell" aria-label="Sign in to Webhook">
        <div className="login-art" aria-hidden="true">
          <div className="art-orbit orbit-one" />
          <div className="art-orbit orbit-two" />
          <div className="art-spark spark-one">✳</div>
          <div className="art-spark spark-two">✦</div>
          <div className="art-copy">
            <div className="art-kicker"><span /> YOUR WORKSPACE, IN SYNC</div>
            <h2>Make every<br />connection<br /><em>count.</em></h2>
            <p>One calm place to keep your webhooks moving and your work flowing.</p>
          </div>
          <div className="art-card">
            <div className="activity-icon">↗</div>
            <div><strong>Everything connected</strong><span>Your dashboard is ready when you are.</span></div>
            <span className="activity-check">✓</span>
          </div>
          <div className="art-footer">BUILT FOR THE WAY YOU WORK <span>✳</span></div>
        </div>

        <div className="login-panel">
          <header className="brand"><BrandMark /><span>webhook<span className="brand-period">.</span></span></header>
          <div className="form-content">
            <div className="eyebrow">WELCOME BACK</div>
            <h1>Sign in to your<br />workspace</h1>
            <p className="form-intro">Pick up right where you left off.</p>

            <form onSubmit={handleSubmit}>
              <label htmlFor="username">Username</label>
              <div className="input-wrap">
                <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8" r="3.5"/><path d="M5 20c.5-3.2 3.1-5 7-5s6.5 1.8 7 5"/></svg>
                <input id="username" name="username" autoComplete="username" placeholder="Your username" value={username} onChange={(e) => setUsername(e.target.value)} required />
              </div>

              <div className="label-row"><label htmlFor="password">Password</label><a href="mailto:support@example.com?subject=Password%20help">Forgot password?</a></div>
              <div className="input-wrap">
                <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="10" width="14" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/></svg>
                <input id="password" name="password" type={showPassword ? "text" : "password"} autoComplete="current-password" placeholder="Enter your password" value={password} onChange={(e) => setPassword(e.target.value)} required />
                <button className="password-toggle" type="button" onClick={() => setShowPassword((shown) => !shown)} aria-label={showPassword ? "Hide password" : "Show password"}>
                  {showPassword ? "HIDE" : "SHOW"}
                </button>
              </div>
              {error && <p className="login-error" role="alert">{error}</p>}
              <button className="submit-button" type="submit" disabled={loading}>
                {loading ? "Signing in…" : "Sign in"}<span aria-hidden="true">↗</span>
              </button>
            </form>
            <div className="secure-note"><span className="secure-dot" /> Your workspace is private and secure</div>
          </div>
          <footer className="panel-footer"><span>© 2026 Webhook</span><a href="mailto:support@example.com">Need a hand?</a></footer>
        </div>
      </section>
    </main>
  );
}
