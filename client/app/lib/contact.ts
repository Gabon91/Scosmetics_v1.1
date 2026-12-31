export function whatsappHref(content: Record<string, string>): string | null {
  const raw = content.whatsapp_number?.trim();
  if (!raw) return null;

  const digits = raw.replace(/\D/g, "");
  if (!digits) return null;

  const international = digits.startsWith("0")
    ? `972${digits.slice(1)}`
    : digits;
  return `https://wa.me/${international}`;
}

export function contactHref(content: Record<string, string>): string {
  const whatsapp = whatsappHref(content);
  if (whatsapp) return whatsapp;

  const phone = content.contact_phone?.trim();
  return phone ? `tel:${phone.replace(/[^0-9+]/g, "")}` : "#contact";
}

export function safeExternalUrl(value: string | undefined, fallback: string): string {
  try {
    const url = new URL(value?.trim() || fallback);
    return url.protocol === "https:" || url.protocol === "http:"
      ? url.toString()
      : fallback;
  } catch {
    return fallback;
  }
}
