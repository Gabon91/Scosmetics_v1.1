"use client";

import { type FormEvent, useCallback, useEffect, useState } from "react";
import { api, request } from "./api";
import { ImageUploadField, imageUploadFields, useImageSelection } from "./ImageUpload";
import type { TeamMember } from "./types";
import styles from "@/app/page.module.css";

type TeamForm = Omit<TeamMember, "id" | "pinned_order" | "image_url" | "image_version">;
const blank: TeamForm = {
  name: "", title: "", description: "",
  featured: false, display_order: 0, active: true,
};

export function TeamPanel({ onMessage }: { onMessage: (message: string) => void }) {
  const [people, setPeople] = useState<TeamMember[]>([]);
  const [form, setForm] = useState<TeamForm>(blank);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [busy, setBusy] = useState(false);
  const image = useImageSelection();
  const editingPerson = people.find((person) => person.id === editingId);
  const editingPinned = editingPerson?.pinned_order != null;

  const load = useCallback(async () => setPeople(await api<TeamMember[]>("/cms/team")), []);
  useEffect(() => {
    queueMicrotask(() => { void load().catch((error) => onMessage(error instanceof Error ? error.message : "לא ניתן לטעון את הצוות.")); });
  }, [load, onMessage]);

  function edit(person: TeamMember) {
    image.reset();
    setEditingId(person.id);
    setForm({
      name: person.name, title: person.title, description: person.description,
      featured: person.featured, display_order: person.display_order, active: person.active,
    });
  }

  function resetForm() {
    image.reset();
    setEditingId(null);
    setForm(blank);
  }

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    try {
      const data = { ...form, ...await imageUploadFields(image.file, people) };
      const saved = await api<TeamMember>(editingId ? `/cms/team/${editingId}` : "/cms/team", {
        method: editingId ? "PATCH" : "POST", body: JSON.stringify(data),
      });
      if (image.file && (!saved.image_version || saved.image_version === editingPerson?.image_version)) {
        setPeople((current) => current.some((person) => person.id === saved.id)
          ? current.map((person) => person.id === saved.id ? saved : person) : [...current, saved]);
        setEditingId(saved.id);
        onMessage("פרטי המטפלת נשמרו, אבל השרת לא אישר את עדכון התמונה.");
        return;
      }
      resetForm();
      await load();
      onMessage("פרטי המטפלת נשמרו. רענון דף הבית יציג את השינוי.");
    } catch (error) { onMessage(error instanceof Error ? error.message : "שמירת הצוות נכשלה."); }
    finally { setBusy(false); }
  }

  async function toggle(person: TeamMember) {
    if (person.active && !window.confirm(`להסתיר את ״${person.name}״ מהאתר?`)) return;
    setBusy(true);
    try {
      await api(`/cms/team/${person.id}`, { method: "PATCH", body: JSON.stringify({ active: !person.active }) });
      await load();
      onMessage("תצוגת המטפלת עודכנה.");
    } catch (error) { onMessage(error instanceof Error ? error.message : "העדכון נכשל."); }
    finally { setBusy(false); }
  }

  async function remove(person: TeamMember) {
    if (!window.confirm(`למחוק לצמיתות את הכרטיס של ״${person.name}״? להסתרה זמנית אפשר להשתמש בכפתור ״הסתר״.`)) return;
    setBusy(true);
    try {
      await request(`/cms/team/${person.id}/permanent`, { method: "DELETE" });
      setPeople((current) => current.filter((item) => item.id !== person.id));
      if (editingId === person.id) resetForm();
      onMessage("כרטיס המטפלת נמחק.");
    } catch (error) {
      onMessage(error instanceof Error ? error.message : "מחיקת הכרטיס נכשלה.");
    } finally {
      setBusy(false);
    }
  }

  return <div className={styles.cmsGrid}>
    <section className={styles.panel}>
      <h2>מטפלות המוצגות באתר</h2>
      <p>הפרופילים של סיגל ושיראל קבועים בראש הרשימה. אחריהם מופיעים שאר הכרטיסים.</p>
      <div className={styles.cmsList}>{people.map((person) => <article className={styles.cmsItem} key={person.id}>
        <div><strong>{person.name}</strong><span>{person.title}{person.pinned_order !== null ? " · פרופיל קבוע" : person.featured ? " · פרופיל מודגש" : ""}{!person.active ? " · מוסתר" : ""}</span></div>
        <div className={styles.actions}>
          <button type="button" disabled={busy} onClick={() => edit(person)}>עריכה</button>
          {person.pinned_order === null && <>
            <button type="button" disabled={busy} onClick={() => void toggle(person)}>{person.active ? "הסתר" : "הצג"}</button>
            <button type="button" disabled={busy} onClick={() => void remove(person)}>מחיקה</button>
          </>}
        </div>
      </article>)}</div>
    </section>
    <section className={styles.panel}>
      <h2>{editingId ? "עריכת מטפלת" : "מטפלת חדשה"}</h2>
      <form className={styles.cmsForm} onSubmit={save}>
        <label className={styles.wide}>שם מלא<input required minLength={2} value={form.name} onChange={(event) => setForm({ ...form, name: event.target.value })} /></label>
        <label className={styles.wide}>כותרת מקצועית<input required minLength={2} value={form.title} onChange={(event) => setForm({ ...form, title: event.target.value })} /></label>
        <label className={styles.wide}>תיאור<textarea required minLength={2} maxLength={4000} value={form.description} onChange={(event) => setForm({ ...form, description: event.target.value })} /></label>
        <ImageUploadField selection={image} hasSavedImage={Boolean(editingPerson?.image_url || editingPerson?.image_version)} disabled={busy} />
        {!editingPinned && <>
          <label>סדר הופעה<input type="number" min={0} value={form.display_order} onChange={(event) => setForm({ ...form, display_order: Number(event.target.value) })} /></label>
          <label className={styles.checkLabel}><input type="checkbox" checked={form.featured} onChange={(event) => setForm({ ...form, featured: event.target.checked })} />פרופיל מודגש בראש אזור הצוות</label>
        </>}
        <div className={styles.formActions}><button className={styles.primaryButton} disabled={busy} type="submit">{editingId ? "שמירת שינויים" : "הוספת מטפלת"}</button>{editingId && <button className={styles.secondaryButton} disabled={busy} type="button" onClick={resetForm}>ביטול עריכה</button>}</div>
      </form>
    </section>
  </div>;
}
