"use client";

import { type FormEvent, useState } from "react";
import styles from "@/app/page.module.css";
import { request } from "./api";

const passwordRequirements = "8–128 תווים, כולל אות גדולה ואות קטנה באנגלית, מספר וסימן מיוחד.";

export function AccountPanel({ email, onPasswordChanged }: {
  email: string;
  onPasswordChanged: () => void;
}) {
  const [current, setCurrent] = useState("");
  const [password, setPassword] = useState("");
  const [confirmation, setConfirmation] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    if (password !== confirmation) {
      setError("הסיסמה החדשה ואישור הסיסמה אינם תואמים.");
      return;
    }
    if (!/[A-Z]/.test(password) || !/[a-z]/.test(password) || !/[0-9]/.test(password)
      || !/[!-/:-@\x5b-\x60{-~]/.test(password)) {
      setError(`הסיסמה החדשה צריכה להכיל ${passwordRequirements}`);
      return;
    }
    setBusy(true);
    try {
      await request("/auth/password", {
        method: "POST",
        body: JSON.stringify({
          current_password: current, new_password: password, confirm_password: confirmation,
        }),
      });
      onPasswordChanged();
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : "שינוי הסיסמה נכשל.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className={styles.panel}>
      <h2>שינוי סיסמה</h2>
      <p>לאחר השינוי תצטרכי להתחבר מחדש עם הסיסמה החדשה.</p>
      {error && <p role="alert" className={styles.message}>{error}</p>}
      <form className={styles.cmsForm} onSubmit={save}>
        <label className={styles.wide}>כתובת החשבון
          <input type="email" name="username" autoComplete="username" value={email} readOnly dir="ltr" />
        </label>
        <label className={styles.wide}>סיסמה נוכחית
          <input type="password" autoComplete="current-password" required maxLength={128}
            value={current} onChange={(event) => setCurrent(event.target.value)} disabled={busy} />
        </label>
        <label>סיסמה חדשה
          <input type="password" autoComplete="new-password" required minLength={8} maxLength={128}
            value={password} onChange={(event) => setPassword(event.target.value)} disabled={busy} />
          <small>{passwordRequirements}</small>
        </label>
        <label>אישור הסיסמה החדשה
          <input type="password" autoComplete="new-password" required minLength={8} maxLength={128}
            value={confirmation} onChange={(event) => setConfirmation(event.target.value)} disabled={busy} />
        </label>
        <div className={styles.formActions}>
          <button className={styles.primaryButton} type="submit" disabled={busy}>
            {busy ? "שומרת..." : "שינוי סיסמה"}
          </button>
        </div>
      </form>
    </section>
  );
}
