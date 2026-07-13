export type Gender = "male" | "female" | "other";
export type InsuranceCategory = "cash" | "insurance" | "government" | "charity";

export interface PatientListItem {
  id: string;
  patient_number: string;
  first_name: string;
  last_name: string;
  date_of_birth: string;
  gender: Gender;
  phone: string | null;
  region: string | null;
  insurance_category: InsuranceCategory;
}

export interface Patient extends PatientListItem {
  address: string | null;
  created_at: string;
  updated_at: string;
}

export interface PaginatedPatients {
  items: PatientListItem[];
  total: number;
  page: number;
  page_size: number;
}

export interface PatientFormValues {
  first_name: string;
  last_name: string;
  date_of_birth: string;
  gender: Gender;
  phone?: string;
  region?: string;
  address?: string;
  insurance_category: InsuranceCategory;
}

export interface DuplicateCandidate {
  id: string;
  patient_number: string;
  first_name: string;
  last_name: string;
}
