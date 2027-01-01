export type StaffUser = {
  id: number;
  first_name: string;
  last_name: string;
  email: string;
  role: "admin";
};

export type Treatment = {
  id: number;
  name: string;
  category: string;
  description: string;
  duration_minutes: number;
  accent: string;
  active: boolean;
  image_version?: string | null;
};

export type Equipment = {
  id: number;
  name: string;
  manufacturer: string;
  description: string;
  image_url: string;
  image_version?: string | null;
  treatment_ids: number[];
  active: boolean;
};

export type TeamMember = {
  id: number;
  name: string;
  title: string;
  description: string;
  image_url: string;
  image_version?: string | null;
  featured: boolean;
  pinned_order: number | null;
  display_order: number;
  active: boolean;
};
