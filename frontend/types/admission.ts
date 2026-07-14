export type AdmissionStatus = "admitted" | "discharged";

export interface AdmissionPatientSummary {
  id: string;
  patient_number: string;
  first_name: string;
  last_name: string;
}

export interface AdmissionBedSummary {
  id: string;
  bed_number: string;
  room_number: string;
}

export interface Admission {
  id: string;
  status: AdmissionStatus;
  reason: string;
  admitted_at: string;
  discharged_at: string | null;
  discharge_notes: string | null;
  patient: AdmissionPatientSummary;
  department_id: string;
  department_name: string;
  bed: AdmissionBedSummary;
}

export interface AdmissionCreateInput {
  patient_id: string;
  bed_id: string;
  reason: string;
}
