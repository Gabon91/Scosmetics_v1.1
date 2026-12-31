export type StaffUser = {
  id: number;
  first_name: string;
  last_name: string;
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
};

export type Equipment = {
  id: number;
  name: string;
  manufacturer: string;
  description: string;
  image_url: string;
  treatment_ids: number[];
  active: boolean;
};

export type TeamMember = {
  id: number;
  name: string;
  title: string;
  description: string;
  image_url: string;
  featured: boolean;
  pinned_order: number | null;
  display_order: number;
  active: boolean;
};
