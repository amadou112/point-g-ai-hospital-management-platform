export interface LabOrder {
  id: string;
  patient_id: string;
  patient_name: string;
  ordered_by_name: string | null;
  test_name: string;
  status: "ordered" | "in_progress" | "completed";
  ordered_at: string;
  completed_at: string | null;
  result_value: string | null;
  result_flag: "normal" | "abnormal" | "critical" | null;
}
