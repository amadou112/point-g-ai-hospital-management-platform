export interface ImagingOrder {
  id: string;
  patient_id: string;
  patient_name: string;
  ordered_by_name: string | null;
  modality: "xray" | "ct" | "mri" | "ultrasound";
  body_part: string;
  status: "ordered" | "in_progress" | "completed";
  ordered_at: string;
  completed_at: string | null;
  report_summary: string | null;
}
