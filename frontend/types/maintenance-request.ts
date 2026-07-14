export interface MaintenanceRequest {
  id: string;
  location: string;
  department_name: string | null;
  issue_description: string;
  priority: "low" | "medium" | "high" | "urgent";
  status: "open" | "in_progress" | "resolved";
  reported_at: string;
  resolved_at: string | null;
}
