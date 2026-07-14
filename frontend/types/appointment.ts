export interface Appointment {
  id: string;
  patient_id: string;
  patient_name: string;
  provider_name: string | null;
  department_name: string | null;
  scheduled_at: string;
  duration_minutes: number;
  status: "scheduled" | "completed" | "cancelled" | "no_show";
  reason: string;
}
