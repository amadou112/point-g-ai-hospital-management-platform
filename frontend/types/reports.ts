export interface DepartmentOccupancy {
  department_id: string;
  department_name: string;
  beds_total: number;
  beds_occupied: number;
  occupancy_rate: number;
}

export interface AdmissionsTrendPoint {
  day: string;
  admissions: number;
  discharges: number;
}

export interface FinancialSummary {
  total_invoiced: number;
  total_paid: number;
  total_pending: number;
  total_overdue: number;
  by_category: Record<string, number>;
}
