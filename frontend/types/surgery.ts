export interface Surgery {
  id: string;
  patient_id: string;
  patient_name: string;
  surgeon_name: string | null;
  procedure_name: string;
  operating_room: string;
  scheduled_at: string;
  duration_minutes: number | null;
  status: "scheduled" | "in_progress" | "completed" | "cancelled";
}
