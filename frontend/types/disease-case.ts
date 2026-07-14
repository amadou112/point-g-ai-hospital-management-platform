export interface DiseaseCase {
  id: string;
  condition_name: string;
  department_name: string | null;
  patient_id: string | null;
  reported_at: string;
  status: "active" | "recovered" | "deceased";
  severity: "mild" | "moderate" | "severe";
}
