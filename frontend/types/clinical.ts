export interface Encounter {
  id: string;
  patient_id: string;
  patient_name: string;
  clinician_name: string | null;
  department_name: string | null;
  encounter_type: "outpatient" | "inpatient" | "emergency" | "telemedicine";
  status: "open" | "closed";
  visit_at: string;
  chief_complaint: string;
  diagnosis: string | null;
  notes: string | null;
  temperature_c: number | null;
  heart_rate: number | null;
  blood_pressure: string | null;
  respiratory_rate: number | null;
  spo2: number | null;
}
