import { getTreatments } from "./lib/treatments";
import { getSiteData } from "./lib/site";
import { contactHref } from "./lib/contact";
import { AboutSection } from "@/components/home/AboutSection";
import { ContactSection } from "@/components/home/ContactSection";
import { Footer } from "@/components/home/Footer";
import { EquipmentSection } from "@/components/home/EquipmentSection";
import { SiteHeader } from "@/components/shared/SiteHeader";
import { HeroSection } from "@/components/home/HeroSection";
import { TeamSection } from "@/components/home/TeamSection";
import { TreatmentsSection } from "@/components/home/TreatmentsSection";
import styles from "./page.module.css";

export default async function Home() {
  const [treatments, site] = await Promise.all([getTreatments(), getSiteData()]);
  const appointmentHref = contactHref(site.content);

  return (
    <>
      <a className={styles.skipLink} href="#main-content">דילוג לתוכן הראשי</a>
      <SiteHeader appointmentHref={appointmentHref} />
      <main id="main-content" tabIndex={-1}>
        <HeroSection content={site.content} />
        <AboutSection content={site.content} />
        <TreatmentsSection treatments={treatments} content={site.content} />
        <EquipmentSection content={site.content} equipment={site.equipment} />
        <TeamSection team={site.team} />
        <ContactSection content={site.content} />
      </main>
      <Footer content={site.content} />
    </>
  );
}
