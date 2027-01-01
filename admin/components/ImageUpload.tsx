"use client";

import { useState } from "react";
import styles from "@/app/page.module.css";

const maxImageBytes = 5 * 1024 * 1024;

export function useImageSelection() {
  const [file, selectFile] = useState<File | null>(null);
  const [inputKey, setInputKey] = useState(0);
  function reset() {
    selectFile(null);
    setInputKey((key) => key + 1);
  }
  return { file, selectFile, inputKey, reset };
}

export function ImageUploadField({
  selection, hasSavedImage, disabled,
}: {
  selection: ReturnType<typeof useImageSelection>;
  hasSavedImage: boolean;
  disabled: boolean;
}) {
  return <label className={styles.wide}>
    {hasSavedImage ? "החלפת תמונה" : "תמונה"}
    <input
      key={selection.inputKey}
      type="file"
      accept="image/jpeg,image/png,image/webp"
      disabled={disabled}
      onChange={(event) => selection.selectFile(event.target.files?.[0] ?? null)}
    />
    <small>JPG, PNG או WebP, עד 5 MB. התמונה תעלה בעת השמירה.</small>
  </label>;
}

export async function imageUploadFields(
  file: File | null, items: { image_version?: string | null }[],
): Promise<{ image_base64?: string }> {
  if (!file) return {};
  if (items.length && items.every((item) => item.image_version === undefined)) {
    throw new Error("ה־CMS מחובר לשרת שאינו תומך בהעלאת תמונות לרשימה הזאת. יש לעדכן את השרת ולרענן את ה־CMS.");
  }
  if (file.size > maxImageBytes) throw new Error("גודל התמונה המרבי הוא 5 MB.");
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    const readError = () => reject(new Error("לא ניתן לקרוא את קובץ התמונה."));
    reader.onerror = readError;
    reader.onabort = readError;
    reader.onload = () => {
      const encoded = typeof reader.result === "string" ? reader.result.split(",")[1] : "";
      if (encoded) resolve({ image_base64: encoded });
      else readError();
    };
    reader.readAsDataURL(file);
  });
}
