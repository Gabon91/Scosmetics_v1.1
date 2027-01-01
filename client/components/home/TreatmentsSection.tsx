import Image from "next/image";
import type { Treatment } from "@/app/lib/treatments";
import styles from "@/app/page.module.css";

type TreatmentsSectionProps = {
  treatments: Treatment[];
  content: Record<string, string>;
};

const treatmentImages: Record<string, string> = {
  "טיפול זוהר לפנים": "/images/Skin_Treatment.png",
  "אנטי אייג׳ינג מתקדם": "/images/Anti_Aging.png",
  "הסרת שיער בלייזר": "/images/Hair_Removal.png",
};

export function TreatmentsSection({ treatments, content }: TreatmentsSectionProps) {
  return (
    <section className={styles.treatmentsSection} id="treatments">
      <div className={styles.sectionHeading}>
        <div>
          <span className={styles.sectionNumber}>טיפולים נבחרים</span>
          <h2>{content.treatments_title ?? "הטיפול הנכון בזמן הנכון"}</h2>
        </div>
        <p>{content.treatments_description ?? "תוכנית הטיפול מותאמת עבורך אישית, לאחר אבחון והיכרות עם הצרכים שלך."}</p>
      </div>

      <div className={styles.treatmentGrid}>
        {treatments.map((treatment, index) => {
          const imageSrc = treatment.image_version
            ? `/treatment-images/${treatment.id}/${treatment.image_version}`
            : treatmentImages[treatment.name] ?? "/images/logo-scosmetics.png";

          return (
            <article
              className={styles.treatmentCard}
              data-accent={treatment.accent}
              key={treatment.id}
            >
              <div className={styles.cardTopline}>
                <span>{String(index + 1).padStart(2, "0")}</span>
                <span>{treatment.category}</span>
              </div>
              <div className={styles.cardImage}>
                <Image
                  src={imageSrc}
                  alt={`תמונה של ${treatment.name}`}
                  fill
                  unoptimized={Boolean(treatment.image_version)}
                  sizes="(max-width: 760px) 100vw, (max-width: 1100px) 50vw, 33vw"
                />
              </div>
              <div className={styles.cardContent}>
                <h3>{treatment.name}</h3>
                <p>{treatment.description}</p>
                <div className={styles.cardMeta}>
                  <span>{treatment.duration_minutes} דקות</span>
                </div>
              </div>
            </article>
          );
        })}
      </div>
    </section>
  );
}
