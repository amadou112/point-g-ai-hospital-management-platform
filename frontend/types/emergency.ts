export interface EmergencyCase {
  id: string;
  patient_id: string | null;
  patient_name: string | null;
  triage_level: number;
  chief_complaint: string;
  arrival_at: string;
  status: "waiting" | "in_treatment" | "admitted" | "discharged" | "left_without_treatment";
  bed_number: string | null;
}
