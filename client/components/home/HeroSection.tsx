import styles from "@/app/page.module.css";
import { contactHref } from "@/app/lib/contact";

const defaultHeroVideoId = "vYOhK3kYq9U";
const youtubeWatchPrefix = "https://www.youtube.com/watch?v=";

export function HeroSection({ content }: { content: Record<string, string> }) {
  const appointmentHref = contactHref(content);
  const savedVideoUrl = content.hero_video_url ?? "";
  // The CMS returns valid YouTube video links in the canonical watch format.
  const savedVideoId = savedVideoUrl.startsWith(youtubeWatchPrefix)
    ? savedVideoUrl.slice(youtubeWatchPrefix.length)
    : "";
  const heroVideoId = /^[A-Za-z0-9_-]{11}$/.test(savedVideoId) ? savedVideoId : defaultHeroVideoId;
  return (
    <section className={styles.hero} id="top">
      <div className={styles.heroCopy}>
        <h1>
          {content.hero_title_first ?? "מדע, טכנולוגיה וטיפוח נפגשים"}
          <span>{content.hero_title_second ?? "  במקום אחד"}</span>
        </h1>
        <p>{content.hero_description ?? "קליניקה לקוסמטיקה פרה-רפואית המתמחה בטיפולי פנים, אנטי אייג׳ינג ולייזר — עם אבחון אישי, טכנולוגיה מתקדמת וליווי מקצועי."}</p>
        <div className={styles.heroActions}>
          <a className={styles.primaryButton} href={appointmentHref} target={appointmentHref.startsWith("http") ? "_blank" : undefined} rel={appointmentHref.startsWith("http") ? "noreferrer" : undefined}>
            יצירת קשר לתיאום
            <span aria-hidden="true">←</span>
          </a>
          <a className={styles.textButton} href="#treatments">
            הכירי את הטיפולים
          </a>
        </div>
        <div className={styles.trustRow} aria-label="יתרונות הקליניקה">
          <span>התאמה אישית</span>
          <span>סטנדרט מקצועי</span>
          <span>תוצאות טבעיות</span>
        </div>
      </div>

      <div className={styles.heroVisual} aria-label="מרחב טיפולים רגוע ומקצועי">
        <div className={styles.floatingCard}>
          <span>גישה אישית 100% התוכנית נבנית עבורך</span>
        </div>
        <div className={styles.heroVideo}>
          <div className={styles.botanicalLine} aria-hidden="true">
            <i />
            <i />
            <i />
          </div>
          <iframe
            className={styles.heroVideoFrame}
            src={`https://www.youtube-nocookie.com/embed/${heroVideoId}?autoplay=1&mute=1&playsinline=1`}
            title="סרטון תדמית של S Cosmetics"
            loading="eager"
            allow="autoplay; encrypted-media; picture-in-picture"
            allowFullScreen
            referrerPolicy="strict-origin-when-cross-origin"
          />
        </div>
      </div>
    </section>
  );
}
