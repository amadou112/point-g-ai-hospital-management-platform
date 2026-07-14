export type BedStatus = "available" | "occupied" | "cleaning" | "maintenance" | "reserved";

export interface BedPatientSummary {
  id: string;
  patient_number: string;
  first_name: string;
  last_name: string;
}

export interface Bed {
  id: string;
  bed_number: string;
  status: BedStatus;
  room_id: string;
  room_number: string;
  building: string;
  floor: string;
  room_type: string;
  department_id: string | null;
  department_name: string | null;
  current_patient: BedPatientSummary | null;
}
