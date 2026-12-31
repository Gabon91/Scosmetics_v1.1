"use client";

import Image from "next/image";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import styles from "./SiteHeader.module.css";

export function SiteHeader({ appointmentHref }: { appointmentHref: string }) {
  const [menuOpen, setMenuOpen] = useState(false);
  const menuButtonRef = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    if (!menuOpen) return;

    function closeWithEscape(event: KeyboardEvent) {
      if (event.key !== "Escape") return;
      setMenuOpen(false);
      menuButtonRef.current?.focus();
    }

    document.addEventListener("keydown", closeWithEscape);
    return () => document.removeEventListener("keydown", closeWithEscape);
  }, [menuOpen]);

  function closeMenu() {
    setMenuOpen(false);
  }

  return (
    <header className={styles.header}>
      <Link className={styles.brand} href="/#top" aria-label="S Cosmetics — דף הבית" onClick={closeMenu}>
        <Image
          className={styles.brandLogo}
          src="/images/logo-scosmetics.png"
          alt="S Cosmetics — מכון יופי, טיפוח וקוסמטיקה"
          width={1254}
          height={1254}
          priority
        />
      </Link>

      <nav className={styles.nav} aria-label="ניווט ראשי" id="main-navigation" data-open={menuOpen}>
        <Link href="/#about" onClick={closeMenu}>אודות</Link>
        <Link href="/#treatments" onClick={closeMenu}>טיפולים</Link>
        <Link href="/#equipment" onClick={closeMenu}>מכשור</Link>
        <Link href="/#team" onClick={closeMenu}>המטפלות</Link>
        <Link href="/#contact" onClick={closeMenu}>יצירת קשר</Link>
      </nav>

      <div className={styles.headerActions}>
        <a className={styles.headerCta} href={appointmentHref} target={appointmentHref.startsWith("http") ? "_blank" : undefined} rel={appointmentHref.startsWith("http") ? "noreferrer" : undefined}>
          <span className={styles.ctaFull}>יצירת קשר</span>
          <span className={styles.ctaShort}>קשר</span>
        </a>
        <button
          ref={menuButtonRef}
          className={styles.menuButton}
          type="button"
          aria-controls="main-navigation"
          aria-expanded={menuOpen}
          aria-label={menuOpen ? "סגירת תפריט הניווט" : "פתיחת תפריט הניווט"}
          onClick={() => setMenuOpen((open) => !open)}
        >
          <span />
          <span />
          <span />
        </button>
      </div>
    </header>
  );
}
