import Image from "next/image";
import styles from "@/app/page.module.css";

type ExpandableCardProps = {
  title: string;
  subtitle: string;
  description: string;
  imageSrc: string;
  imageUnoptimized?: boolean;
  imageAlt: string;
  readMoreLabel: string;
  closeLabel: string;
};

export function ExpandableCard({
  title,
  subtitle,
  description,
  imageSrc,
  imageUnoptimized,
  imageAlt,
  readMoreLabel,
  closeLabel,
}: ExpandableCardProps) {
  return (
    <article className={styles.expandableCard}>
      <div className={styles.expandableImageFrame}>
        <Image className={styles.expandableImage} src={imageSrc} alt={imageAlt} width={1254} height={1254} unoptimized={imageUnoptimized} />
      </div>
      <div className={styles.expandableCardContent}>
        <h3>{title}</h3>
        <p className={styles.expandableSubtitle}>{subtitle}</p>
        <details className={styles.expandableDetails}>
          <summary className={styles.readMoreButton}>
            <span className={styles.readMoreLabel}>{readMoreLabel}</span>
            <span className={styles.closeDetailsLabel}>{closeLabel}</span>
            <span className={styles.readMoreIcon} aria-hidden="true">↓</span>
          </summary>
          <div className={styles.expandableDetailsInner}><p>{description}</p></div>
        </details>
      </div>
    </article>
  );
}
