export interface Invoice {
  id: string;
  patient_id: string;
  patient_name: string;
  invoice_number: string;
  category: "consultation" | "procedure" | "pharmacy" | "laboratory" | "radiology" | "bed" | "other";
  amount: number;
  status: "pending" | "paid" | "overdue" | "cancelled";
  issued_at: string;
  due_at: string | null;
}
