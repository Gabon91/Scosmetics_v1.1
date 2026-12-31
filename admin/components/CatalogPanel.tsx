"use client";

import { type FormEvent, useCallback, useEffect, useState } from "react";
import { api } from "./api";
import type { Treatment } from "./types";
import styles from "@/app/page.module.css";

type TreatmentForm = Omit<Treatment, "id">;
const blankTreatment: TreatmentForm = {
  name: "", category: "", description: "", duration_minutes: 60,
  accent: "light-pink", active: true,
};

export function CatalogPanel({ onMessage }: { onMessage: (message: string) => void }) {
  const [treatments, setTreatments] = useState<Treatment[]>([]);
  const [form, setForm] = useState<TreatmentForm>(blankTreatment);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [busy, setBusy] = useState(false);

  const load = useCallback(async () => {
    setTreatments(await api<Treatment[]>("/cms/treatments"));
  }, []);

  useEffect(() => {
    queueMicrotask(() => {
      void load().catch((error) => onMessage(error instanceof Error ? error.message : "לא ניתן לטעון את הטיפולים."));
    });
  }, [load, onMessage]);

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    try {
      await api(editingId ? `/cms/treatments/${editingId}` : "/cms/treatments", {
        method: editingId ? "PATCH" : "POST", body: JSON.stringify(form),
      });
      setForm(blankTreatment);
      setEditingId(null);
      await load();
      onMessage("פרטי הטיפול נשמרו והאתר הציבורי עודכן.");
    } catch (error) {
      onMessage(error instanceof Error ? error.message : "שמירת הטיפול נכשלה.");
    } finally { setBusy(false); }
  }

  async function toggle(item: Treatment) {
    if (item.active && !window.confirm(`להעביר את הטיפול ״${item.name}״ לארכיון?`)) return;
    setBusy(true);
    try {
      await api(`/cms/treatments/${item.id}`, {
        method: "PATCH", body: JSON.stringify({ active: !item.active }),
      });
      await load();
      onMessage(item.active ? "הטיפול הוסר מהאתר הציבורי." : "הטיפול הוחזר לאתר הציבורי.");
    } catch (error) {
      onMessage(error instanceof Error ? error.message : "העדכון נכשל.");
    } finally { setBusy(false); }
  }

  function edit(item: Treatment) {
    setEditingId(item.id);
    setForm({
      name: item.name, category: item.category, description: item.description,
      duration_minutes: item.duration_minutes,
      accent: item.accent, active: item.active,
    });
  }

  return <div className={styles.cmsGrid}>
    <section className={styles.panel}>
      <h2>טיפולים המוצגים באתר</h2>
      <p>כאן מוסיפים שירותים, מעדכנים את התיאור ובוחרים אילו טיפולים יוצגו באתר.</p>
      <div className={styles.cmsList}>{treatments.map((item) => <article className={styles.cmsItem} key={item.id}>
        <div><strong>{item.name}</strong><span>{item.category} · {item.duration_minutes} דקות{!item.active ? " · בארכיון" : ""}</span></div>
        <div className={styles.actions}>
          <button type="button" disabled={busy} onClick={() => edit(item)}>עריכה</button>
          <button type="button" disabled={busy} onClick={() => void toggle(item)}>{item.active ? "ארכיון" : "החזרה"}</button>
        </div>
      </article>)}</div>
    </section>

    <section className={styles.panel}>
      <h2>{editingId ? "עריכת טיפול" : "טיפול חדש"}</h2>
      <form className={styles.cmsForm} onSubmit={save}>
        <label>שם הטיפול<input required minLength={2} value={form.name} onChange={(event) => setForm({ ...form, name: event.target.value })} /></label>
        <label>קטגוריה<input required minLength={2} value={form.category} onChange={(event) => setForm({ ...form, category: event.target.value })} /></label>
        <label className={styles.wide}>תיאור<textarea required minLength={2} value={form.description} onChange={(event) => setForm({ ...form, description: event.target.value })} /></label>
        <label>משך משוער בדקות<input required type="number" min={15} step={15} value={form.duration_minutes} onChange={(event) => setForm({ ...form, duration_minutes: Number(event.target.value) })} /></label>
        <div className={styles.formActions}>
          <button className={styles.primaryButton} disabled={busy} type="submit">{editingId ? "שמירת שינויים" : "הוספת טיפול"}</button>
          {editingId && <button className={styles.secondaryButton} type="button" onClick={() => { setEditingId(null); setForm(blankTreatment); }}>ביטול עריכה</button>}
        </div>
      </form>
    </section>
  </div>;
}
