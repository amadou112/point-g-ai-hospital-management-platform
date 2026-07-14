export interface Document {
  id: string;
  title: string;
  category:
    | "policy"
    | "patient_record"
    | "consent_form"
    | "report"
    | "lab_result"
    | "imaging_report";
  patient_name: string | null;
  uploaded_by_name: string | null;
  file_type: string;
  uploaded_at: string;
}
