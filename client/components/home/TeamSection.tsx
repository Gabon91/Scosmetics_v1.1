import Image from "next/image";
import type { TeamMember } from "@/app/lib/site";
import styles from "@/app/page.module.css";
import { ExpandableCard } from "./ExpandableCard";

const therapists = [
  {
    name: "מטפלת1",
    role: "קוסמטיקאית פרה-רפואית",
    description:
      "קוסמטיקאית מקצועית המתמחה בהתאמת טיפולי פנים לצורכי העור, תוך הקפדה על עבודה עדינה, אבחון אישי וליווי לאורך התהליך.",
  },
  {
    name: "מטפלת2",
    role: "מומחית להזרקות ועיצוב שפתיים",
    description:
      "מטפלת בתחום האסתטיקה המתמקדת בתכנון אישי וביצירת מראה מאוזן וטבעי, מתוך הקשבה לרצונות המטופלת ושמירה על תהליך מקצועי ומדויק.",
  },
  {
    name: "מטפלת3",
    role: "קוסמטיקאית פרה-רפואית",
    description:
      "קוסמטיקאית בעלת גישה אישית ואהבה לעולם הטיפוח, המשלבת ידע מקצועי עם התאמת שגרת טיפול שמטרתה לשמור על עור בריא ומטופח.",
  },
  {
    name: "מטפלת4",
    role: "מומחית להזרקות ועיצוב שפתיים",
    description:
      "מטפלת אסתטית המתמחה בהתאמת טיפולים למבנה הפנים, עם תשומת לב לפרטים, תקשורת פתוחה ושאיפה לתוצאה עדינה והרמונית.",
  },
] as const;

const fallbackFeaturedProfiles = [
  {
    id: -1,
    name: "סיגל לוי",
    title: "מייסדת מכון היופי S.Cosmetics",
    description: "סיגל הקימה את המכון מתוך אהבה לעולם הטיפוח והאסתטיקה ומתוך אמונה שטיפול מקצועי מתחיל בהקשבה. היא משלבת יחס אישי, ניסיון והתאמה לצרכים הייחודיים של כל מטופלת.",
    image_url: "/images/Sigal_Levi.png",
  },
  {
    id: -2,
    name: "שיראל לוי",
    title: "קוסמטקאית פרה-רפואית",
    description: "שיראל עוסקת בתחום היופי 5 שנים, מתוך תשוקה לטיפוח ואסתטיקה. היא מתמחה בכלל טיפולי היופי, הסרות שיער בכל חלקי הגוף וטיפולי פנים.",
    image_url: "/images/Shirel_Levi.png",
  },
];

export function TeamSection({ team }: { team: TeamMember[] | null }) {
  const featuredProfiles = team?.filter((member) => member.featured) ?? fallbackFeaturedProfiles;
  const cards = team === null
    ? therapists.map((member) => ({ ...member, imageSrc: "/images/logo-scosmetics.png" }))
    : team.filter((member) => !member.featured).map((member) => ({
        name: member.name,
        role: member.title,
        description: member.description,
        imageSrc: member.image_url || "/images/logo-scosmetics.png",
      }));

  return (
    <section className={styles.team} id="team">
      <div className={styles.teamHeading}>
        <span className={styles.sectionNumber}>הכר את המטפלות</span>
        <h2>הצוות שמלווה אותך בדרך לעור בריא ומטופח.</h2>
      </div>

      {featuredProfiles.map((profile, index) => (
        <article
          key={profile.id}
          className={styles.founderProfile}
          data-reversed={index % 2 === 1 || undefined}
        >
          <Image
            className={styles.founderImage}
            src={profile.image_url || "/images/logo-scosmetics.png"}
            alt={`תמונה של ${profile.name}`}
            width={1080}
            height={1080}
            sizes="(max-width: 600px) calc(100vw - 40px), 560px"
          />
          <div className={styles.founderContent}>
            <h3>{profile.name}</h3>
            <strong>{profile.title}</strong>
            <p>{profile.description}</p>
          </div>
        </article>
      ))}

      <div className={styles.teamGrid}>
        {cards.map((therapist) => (
          <ExpandableCard
            key={therapist.name}
            title={therapist.name}
            subtitle={therapist.role}
            description={therapist.description}
            imageSrc={therapist.imageSrc}
            imageAlt={`תמונה של ${therapist.name}`}
            readMoreLabel={`קרא עוד על ${therapist.name}`}
            closeLabel={`סגור את המידע על ${therapist.name}`}
          />
        ))}
      </div>
    </section>
  );
}
