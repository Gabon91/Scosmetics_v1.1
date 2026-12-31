"use client";

import { type FormEvent, useCallback, useEffect, useState } from "react";
import { api } from "./api";
import styles from "@/app/page.module.css";

const fields: { key: string; label: string; multiline?: boolean; type?: "url" }[] = [
  { key: "hero_title_first", label: "כותרת ראשית — חלק ראשון" },
  { key: "hero_title_second", label: "כותרת ראשית — חלק שני" },
  { key: "hero_description", label: "תיאור בבאנר", multiline: true },
  { key: "hero_video_url", label: "קישור לסרטון התדמית בדף הבית (YouTube)", type: "url" },
  { key: "about_title", label: "כותרת אודות" },
  { key: "about_body", label: "תיאור אודות", multiline: true },
  { key: "treatments_title", label: "כותרת טיפולים" },
  { key: "treatments_description", label: "תיאור טיפולים", multiline: true },
  { key: "equipment_title", label: "כותרת מכשור" },
  { key: "equipment_intro", label: "תיאור מכשור", multiline: true },
  { key: "materials_title", label: "כותרת חומרים" },
  { key: "materials_body", label: "תיאור חומרים", multiline: true },
  { key: "contact_title", label: "כותרת יצירת קשר" },
  { key: "contact_body", label: "תיאור יצירת קשר", multiline: true },
  { key: "contact_phone", label: "מספר טלפון להצגה" },
  { key: "whatsapp_number", label: "מספר WhatsApp (כולל קידומת מדינה או מספר ישראלי)" },
  { key: "business_address", label: "כתובת העסק" },
  { key: "instagram_url", label: "קישור מלא לעמוד Instagram" },
  { key: "tiktok_url", label: "קישור מלא לעמוד TikTok" },
  { key: "facebook_url", label: "קישור מלא לעמוד Facebook" },
  { key: "youtube_url", label: "קישור מלא לערוץ YouTube" },
  { key: "opening_hours", label: "שעות פעילות מוצגות" },
];
export function ContentPanel({ onMessage }: { onMessage: (message: string) => void }) {
  const [content, setContent] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState(false);

  const load = useCallback(async () => setContent(await api<Record<string, string>>("/cms/content")), []);
  useEffect(() => { queueMicrotask(() => { void load().catch((error) => onMessage(error instanceof Error ? error.message : "לא ניתן לטעון את תוכן האתר.")); }); }, [load, onMessage]);

  async function saveContent(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    try {
      const values = Object.fromEntries(fields.map(({ key }) => [key, content[key] ?? ""]));
      setContent(await api<Record<string, string>>("/cms/content", { method: "PATCH", body: JSON.stringify({ values }) }));
      onMessage("תוכן דף הבית עודכן.");
    } catch (error) { onMessage(error instanceof Error ? error.message : "שמירת התוכן נכשלה."); }
    finally { setBusy(false); }
  }

  return (
    <section className={styles.panel}>
      <h2>תוכן דף הבית</h2>
      <p>השינויים נשמרים במסד הנתונים ומוצגים באתר הציבורי ברענון הדף.</p>
      <form className={styles.cmsForm} onSubmit={saveContent}>
        {fields.map(({ key, label, multiline, type }) => {
          const value = content[key] ?? "";
          const updateField = (nextValue: string) => {
            setContent((current) => ({ ...current, [key]: nextValue }));
          };

          return (
            <label className={styles.wide} key={key}>
              {label}
              {multiline ? (
                <textarea maxLength={4000} value={value} onChange={(event) => updateField(event.target.value)} />
              ) : (
                <input
                  type={type ?? "text"}
                  dir={type === "url" ? "ltr" : undefined}
                  maxLength={4000}
                  value={value}
                  onChange={(event) => updateField(event.target.value)}
                />
              )}
            </label>
          );
        })}
        <div className={styles.formActions}>
          <button className={styles.primaryButton} disabled={busy} type="submit">שמירת תוכן</button>
        </div>
      </form>
    </section>
  );
}
