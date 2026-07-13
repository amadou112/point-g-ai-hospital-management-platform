export interface ExecutiveSummary {
  patients_registered_today: number;
  current_inpatients: number;
  total_patients: number;
  total_employees: number;
  total_departments: number;
  beds_total: number;
  beds_occupied: number;
  beds_available: number;
  bed_occupancy_rate: number;
  generated_at: string;
}
