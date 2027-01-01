export type Equipment = {
  id: number;
  name: string;
  manufacturer: string;
  description: string;
  image_url: string;
  image_version?: string | null;
  treatment_ids: number[];
};

export type TeamMember = {
  id: number;
  name: string;
  title: string;
  description: string;
  image_url: string;
  image_version?: string | null;
  featured: boolean;
  display_order: number;
};

export type SiteData = { content: Record<string, string>; equipment: Equipment[]; team: TeamMember[] | null };

export const siteApiUrl = `${process.env.API_BASE_URL ?? "http://127.0.0.1:8004/api/v1"}/site`;

export function siteImageSrc(collection: "equipment" | "team", item: {
  id: number; image_url: string; image_version?: string | null;
}) {
  return item.image_version
    ? `/site-images/${collection}/${item.id}/${item.image_version}`
    : item.image_url || "/images/logo-scosmetics.png";
}

const fallbackEquipment: Equipment[] = [{
  id: 0,
  name: "מכשיר לייזר להסרת שיער",
  manufacturer: "",
  description: "טכנולוגיה להסרת שיער במסגרת תוכנית טיפול אישית המותאמת ללקוחה.",
  image_url: "/images/Hair_Removal_Soprano.png",
  treatment_ids: [],
}];

export async function getSiteData(): Promise<SiteData> {
  try {
    const [contentResponse, equipmentResponse, teamResponse] = await Promise.all([
      fetch(`${siteApiUrl}/content`, { cache: "no-store", signal: AbortSignal.timeout(1500) }),
      fetch(`${siteApiUrl}/equipment`, { cache: "no-store", signal: AbortSignal.timeout(1500) }),
      fetch(`${siteApiUrl}/team`, { cache: "no-store", signal: AbortSignal.timeout(1500) }),
    ]);
    if (!contentResponse.ok || !equipmentResponse.ok || !teamResponse.ok) throw new Error("Site API unavailable");
    return {
      content: (await contentResponse.json()) as Record<string, string>,
      equipment: (await equipmentResponse.json()) as Equipment[],
      team: (await teamResponse.json()) as TeamMember[],
    };
  } catch {
    return { content: {}, equipment: fallbackEquipment, team: null };
  }
}
