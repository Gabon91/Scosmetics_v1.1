"use client";

import { useCallback, useEffect, useState } from "react";
import { api, clearTokens, hasTokens, saveTokens, type Tokens } from "./api";
import { AccountPanel } from "./AccountPanel";
import { CatalogPanel } from "./CatalogPanel";
import { ContentPanel } from "./ContentPanel";
import { EquipmentPanel } from "./EquipmentPanel";
import { LoginPanel } from "./LoginPanel";
import { TeamPanel } from "./TeamPanel";
import type { StaffUser } from "./types";
import styles from "@/app/page.module.css";

type Tab = "content" | "catalog" | "equipment" | "team" | "account";

const tabTitles: Record<Tab, string> = {
  content: "תוכן האתר",
  catalog: "טיפולים ושירותים",
  equipment: "רשימת ציוד",
  team: "צוות האתר",
  account: "החשבון שלי",
};

export function AdminApp() {
  const [user, setUser] = useState<StaffUser | null>(null);
  const [tab, setTab] = useState<Tab>("content");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);

  const loadProfile = useCallback(async () => {
    const profile = await api<StaffUser>("/auth/me");
    if (profile.role !== "admin") {
      clearTokens();
      throw new Error("הגישה למערכת ניהול התוכן מותרת למנהלת בלבד.");
    }
    setUser(profile);
  }, []);

  useEffect(() => {
    if (!hasTokens()) return;
    queueMicrotask(() => {
      loadProfile().catch((error) => {
        clearTokens();
        setUser(null);
        setMessage(error instanceof Error ? error.message : "לא ניתן לטעון את מערכת הניהול.");
      });
    });
  }, [loadProfile]);

  async function login(email: string, password: string) {
    setBusy(true);
    setMessage("");
    try {
      const tokens = await api<Tokens>(
        "/auth/login",
        { method: "POST", body: JSON.stringify({ email, password }) },
        false,
      );
      saveTokens(tokens);
      await loadProfile();
    } catch (error) {
      clearTokens();
      setUser(null);
      setMessage(error instanceof Error ? error.message : "הכניסה נכשלה.");
    } finally {
      setBusy(false);
    }
  }

  function logout() {
    clearTokens();
    setUser(null);
    setMessage("התנתקת בהצלחה.");
  }

  function passwordChanged() {
    clearTokens();
    setUser(null);
    setTab("content");
    setMessage("הסיסמה שונתה. התחברי מחדש עם הסיסמה החדשה.");
  }

  if (!user) return <LoginPanel busy={busy} message={message} onLogin={login} />;

  return (
    <div className={styles.shell}>
      <aside className={styles.sidebar}>
        <div className={styles.brand}>
          <span className={styles.brandMark}>S</span>
          <div><strong>S Cosmetics</strong><small>CONTENT MANAGEMENT</small></div>
        </div>
        <nav className={styles.nav} aria-label="ניווט מערכת ניהול תוכן">
          {(Object.keys(tabTitles) as Tab[]).map((item) => (
            <button
              aria-current={tab === item ? "page" : undefined}
              className={tab === item ? styles.selected : ""}
              key={item}
              onClick={() => { setTab(item); setMessage(""); }}
              type="button"
            >
              {tabTitles[item]}
            </button>
          ))}
        </nav>
        <div className={styles.userCard}>
          <strong>{user.first_name} {user.last_name}</strong>
          <span>מנהלת האתר</span>
          <button type="button" onClick={logout}>התנתקות</button>
        </div>
      </aside>

      <main className={styles.main}>
        <header className={styles.topbar}>
          <div>
            <span className={styles.eyebrow}>S COSMETICS / CMS</span>
            <h1>{tabTitles[tab]}</h1>
          </div>
          <span>{new Date().toLocaleDateString("he-IL")}</span>
        </header>
        {message && <p role="status" className={styles.message}>{message}</p>}
        {tab === "content" && <ContentPanel onMessage={setMessage} />}
        {tab === "catalog" && <CatalogPanel onMessage={setMessage} />}
        {tab === "equipment" && <EquipmentPanel onMessage={setMessage} />}
        {tab === "team" && <TeamPanel onMessage={setMessage} />}
        {tab === "account" && <AccountPanel email={user.email} onPasswordChanged={passwordChanged} />}
      </main>
    </div>
  );
}
