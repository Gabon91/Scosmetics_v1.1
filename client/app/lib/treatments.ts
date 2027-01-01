export type Treatment = {
  id: number;
  name: string;
  category: string;
  description: string;
  duration_minutes: number;
  accent: "light-pink" | "powder-pink" | "strong-pink" | string;
  image_version?: string | null;
  image_url?: string;
};

export const treatmentsApiUrl = `${process.env.API_BASE_URL ?? "http://127.0.0.1:8004/api/v1"}/treatments`;

const fallbackTreatments: Treatment[] = [
  {
    id: 1,
    name: "טיפול זוהר לפנים",
    category: "טיפולי פנים",
    description: "ניקוי עמוק, הזנה ולחות למראה רענן ואחיד.",
    duration_minutes: 60,
    accent: "light-pink",
    image_url: "/images/Skin_Treatment.png",
  },
  {
    id: 2,
    name: "אנטי אייג׳ינג מתקדם",
    category: "אנטי אייג׳ינג",
    description: "פרוטוקול מותאם לחידוש העור, מיצוק ושיפור המרקם.",
    duration_minutes: 75,
    accent: "powder-pink",
    image_url: "/images/Anti_Aging.png",
  },
  {
    id: 3,
    name: "הסרת שיער בלייזר",
    category: "טיפולי לייזר",
    description: "טיפול ממוקד בטכנולוגיה מתקדמת ובתוכנית אישית.",
    duration_minutes: 45,
    accent: "strong-pink",
    image_url: "/images/Hair_Removal.png",
  },
];

export async function getTreatments(): Promise<Treatment[]> {
  try {
    const response = await fetch(treatmentsApiUrl, {
      cache: "no-store",
      signal: AbortSignal.timeout(1200),
    });

    if (!response.ok) {
      return fallbackTreatments;
    }

    return (await response.json()) as Treatment[];
  } catch {
    return fallbackTreatments;
  }
}
