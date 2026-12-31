import { safeExternalUrl, whatsappHref } from "@/app/lib/contact";
import styles from "@/app/page.module.css";

type SocialNetwork = "facebook" | "instagram" | "tiktok" | "whatsapp" | "youtube";

function SocialIcon({ network }: { network: SocialNetwork }) {
  if (network === "facebook") {
    return <svg aria-hidden="true" viewBox="0 0 24 24"><path d="M14.2 8.2V6.5c0-.8.5-1 1-1H18V2.1L15.1 2C12.2 2 10.4 3.7 10.4 6.2v2H8v4h2.4V22h3.8v-9.8h3.2l.5-4h-3.7Z" /></svg>;
  }

  if (network === "instagram") {
    return <svg aria-hidden="true" viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="5" /><circle cx="12" cy="12" r="4" /><circle cx="17.4" cy="6.7" r="1" className={styles.socialIconFill} /></svg>;
  }

  if (network === "whatsapp") {
    return <svg aria-hidden="true" viewBox="0 0 24 24"><path d="M20.5 11.6a8.5 8.5 0 0 1-12.6 7.5L3 20.5l1.4-4.7a8.5 8.5 0 1 1 16.1-4.2Z" /><path d="M8.2 7.6c.3-.5.6-.5.9-.5h.5c.2 0 .4.1.5.5l.8 2c.1.3.1.5-.1.7l-.7.8c-.2.2-.2.4 0 .7.6 1.1 1.5 2 2.6 2.6.3.2.5.2.7 0l.9-1c.2-.2.4-.3.7-.2l2 .9c.3.1.5.3.5.5 0 .3-.2 1.5-1 2.2-.7.7-1.7 1-2.8.8-1.2-.2-2.8-.8-4.5-2.3-2-1.8-3.3-4.1-3.5-5.4-.2-1 .1-1.8.5-2.3Z" /></svg>;
  }

  if (network === "tiktok") {
    return <svg aria-hidden="true" viewBox="0 0 24 24"><path d="M14.2 2.5h3.1c.2 1.7 1.2 3.2 2.7 4.1v3.2a8.6 8.6 0 0 1-2.9-1 8 8 0 0 1-2.9-2.4v8.1a6 6 0 1 1-5.1-5.9v3.3a2.8 2.8 0 1 0 1.9 2.6v-12h3.2Z" /></svg>;
  }

  return <svg aria-hidden="true" viewBox="0 0 24 24"><path d="M21 7.1a3 3 0 0 0-2.1-2.2C17 4.4 12 4.4 12 4.4s-5 0-6.9.5A3 3 0 0 0 3 7.1c-.5 1.9-.5 4.9-.5 4.9s0 3 .5 4.9a3 3 0 0 0 2.1 2.2c1.9.5 6.9.5 6.9.5s5 0 6.9-.5a3 3 0 0 0 2.1-2.2c.5-1.9.5-4.9.5-4.9s0-3-.5-4.9Z" /><path d="m10 15.3 5.2-3.3L10 8.7v6.6Z" className={styles.socialIconPlay} /></svg>;
}

export function Footer({ content }: { content: Record<string, string> }) {
  const year = new Date().getFullYear();
  const socialLinks: { network: SocialNetwork; label: string; href: string }[] = [
    { network: "facebook", label: "Facebook", href: safeExternalUrl(content.facebook_url, "https://www.facebook.com/") },
    { network: "instagram", label: "Instagram", href: safeExternalUrl(content.instagram_url, "https://www.instagram.com/") },
    { network: "tiktok", label: "TikTok", href: safeExternalUrl(content.tiktok_url, "https://www.tiktok.com/") },
    { network: "whatsapp", label: "WhatsApp", href: whatsappHref(content) ?? "https://www.whatsapp.com/" },
    { network: "youtube", label: "YouTube", href: safeExternalUrl(content.youtube_url, "https://www.youtube.com/") },
  ];

  return (
    <footer className={styles.footer}>
      <div className={styles.brand}>
        <span className={styles.brandMark}>S</span>
        <span>
          <strong>S Cosmetics</strong>
          <small>Advanced Skin Clinic</small>
        </span>
      </div>
      <nav className={styles.socialLinks} aria-label="S Cosmetics ברשתות החברתיות">
        {socialLinks.map((social) => (
          <a
            className={styles.socialLink}
            data-network={social.network}
            href={social.href}
            key={social.network}
            target="_blank"
            rel="noreferrer"
            aria-label={`${social.label} של S Cosmetics — נפתח בחלון חדש`}
            title={social.label}
          >
            <SocialIcon network={social.network} />
          </a>
        ))}
      </nav>
      <p>© {year} S Cosmetics · כל הזכויות שמורות</p>
    </footer>
  );
}
