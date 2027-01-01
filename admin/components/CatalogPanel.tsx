"use client";

import { type FormEvent, useCallback, useEffect, useState } from "react";
import { api, request } from "./api";
import { ImageUploadField, imageUploadFields, useImageSelection } from "./ImageUpload";
import type { Treatment } from "./types";
import styles from "@/app/page.module.css";

type TreatmentForm = Omit<Treatment, "id" | "image_version">;
const blankTreatment: TreatmentForm = {
  name: "", category: "", description: "", duration_minutes: 60,
  accent: "light-pink", active: true,
};

export function CatalogPanel({ onMessage }: { onMessage: (message: string) => void }) {
  const [treatments, setTreatments] = useState<Treatment[]>([]);
  const [form, setForm] = useState<TreatmentForm>(blankTreatment);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [busy, setBusy] = useState(false);
  const image = useImageSelection();
  const editingTreatment = treatments.find((item) => item.id === editingId);
  const hasSavedImage = Boolean(editingTreatment?.image_version);

  const load = useCallback(async () => {
    setTreatments(await api<Treatment[]>("/cms/treatments"));
  }, []);

  useEffect(() => {
    queueMicrotask(() => {
      void load().catch((error) => onMessage(error instanceof Error ? error.message : "לא ניתן לטעון את הטיפולים."));
    });
  }, [load, onMessage]);

  function resetForm() {
    setForm(blankTreatment);
    setEditingId(null);
    image.reset();
  }

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    try {
      const data = { ...form, ...await imageUploadFields(image.file, treatments) };
      const saved = await api<Treatment>(editingId ? `/cms/treatments/${editingId}` : "/cms/treatments", {
        method: editingId ? "PATCH" : "POST", body: JSON.stringify(data),
      });
      setTreatments((items) => items.some((item) => item.id === saved.id)
        ? items.map((item) => item.id === saved.id ? saved : item)
        : [...items, saved]);
      if (image.file && (!saved.image_version || saved.image_version === editingTreatment?.image_version)) {
        setEditingId(saved.id);
        onMessage("פרטי הטיפול נשמרו, אבל השרת לא אישר את עדכון התמונה.");
        return;
      }
      resetForm();
      onMessage("פרטי הטיפול נשמרו והאתר הציבורי עודכן.");
    } catch (error) {
      onMessage(error instanceof Error ? error.message : "שמירת הטיפול נכשלה.");
    } finally { setBusy(false); }
  }

  async function toggle(item: Treatment) {
    if (item.active && !window.confirm(`להסתיר את הטיפול ״${item.name}״ מהאתר?`)) return;
    setBusy(true);
    try {
      const updated = await api<Treatment>(`/cms/treatments/${item.id}`, {
        method: "PATCH", body: JSON.stringify({ active: !item.active }),
      });
      setTreatments((items) => items.map((treatment) => treatment.id === item.id ? updated : treatment));
      if (editingId === item.id) setForm((current) => ({ ...current, active: updated.active }));
      onMessage(item.active ? "הטיפול הוסתר מהאתר הציבורי." : "הטיפול מוצג שוב באתר הציבורי.");
    } catch (error) {
      onMessage(error instanceof Error ? error.message : "העדכון נכשל.");
    } finally { setBusy(false); }
  }

  async function remove(item: Treatment) {
    if (!window.confirm(`למחוק לצמיתות את הטיפול ״${item.name}״? להסתרה זמנית אפשר להשתמש בכפתור ״הסתר״.`)) return;
    setBusy(true);
    try {
      await request(`/cms/treatments/${item.id}/permanent`, { method: "DELETE" });
      setTreatments((items) => items.filter((treatment) => treatment.id !== item.id));
      if (editingId === item.id) resetForm();
      onMessage("הטיפול נמחק.");
    } catch (error) {
      onMessage(error instanceof Error ? error.message : "מחיקת הטיפול נכשלה.");
    } finally { setBusy(false); }
  }

  function edit(item: Treatment) {
    image.reset();
    setEditingId(item.id);
    setForm({
      name: item.name, category: item.category, description: item.description,
      duration_minutes: item.duration_minutes,
      accent: item.accent, active: item.active,
    });
  }

  return <div className={styles.cmsGrid}>
    <section className={styles.panel}>
      <h2>רשימת טיפולים ושירותים</h2>
      <div className={styles.cmsList}>{treatments.map((item) => <article className={styles.cmsItem} key={item.id}>
        <div><strong>{item.name}</strong><span>{item.category} · {item.duration_minutes} דקות{!item.active ? " · מוסתר" : ""}</span></div>
        <div className={styles.actions}>
          <button type="button" disabled={busy} onClick={() => edit(item)}>עריכה</button>
          <button type="button" disabled={busy} onClick={() => void toggle(item)}>{item.active ? "הסתר" : "הצג"}</button>
          <button type="button" disabled={busy} onClick={() => void remove(item)}>מחיקה</button>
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
        <ImageUploadField selection={image} hasSavedImage={hasSavedImage} disabled={busy} />
        <div className={styles.formActions}>
          <button className={styles.primaryButton} disabled={busy} type="submit">{editingId ? "שמירת שינויים" : "הוספת טיפול"}</button>
          {editingId && <button className={styles.secondaryButton} disabled={busy} type="button" onClick={resetForm}>ביטול עריכה</button>}
        </div>
      </form>
    </section>
  </div>;
}
