import styles from "@/app/page.module.css";
import { contactHref, safeExternalUrl } from "@/app/lib/contact";

export function ContactSection({ content }: { content: Record<string, string> }) {
  const appointmentHref = contactHref(content);
  const phone = content.contact_phone?.trim();
  const address = content.business_address?.trim();
  const instagram = content.instagram_url?.trim()
    ? safeExternalUrl(content.instagram_url, "https://www.instagram.com/")
    : null;

  return (
    <section className={styles.contact} id="contact">
      <span className={styles.sectionNumber}>מתחילות מכאן</span>
      <h2>{content.contact_title ?? "בואי נכיר את העור שלך."}</h2>
      <p>{content.contact_body ?? "ספרי לנו איזה טיפול מעניין אותך ונחזור אלייך לתיאום אישי."}</p>
      <a className={styles.lightButton} href={appointmentHref} target={appointmentHref.startsWith("http") ? "_blank" : undefined} rel={appointmentHref.startsWith("http") ? "noreferrer" : undefined}>
        {appointmentHref.startsWith("http") ? "שליחת הודעה ב־WhatsApp" : appointmentHref.startsWith("tel:") ? "התקשרות לקליניקה" : "פרטי יצירת קשר"}
        <span aria-hidden="true">←</span>
      </a>
      <div className={styles.contactDetails}>
        {phone && <a href={`tel:${phone.replace(/[^0-9+]/g, "")}`}>{phone}</a>}
        {address && <span>{address}</span>}
        {instagram && <a href={instagram} target="_blank" rel="noreferrer">Instagram</a>}
        <span>שעות פעילות: {content.opening_hours ?? "א׳–ה׳, 09:00–17:00"}</span>
      </div>
    </section>
  );
}
