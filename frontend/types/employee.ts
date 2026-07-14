export interface Employee {
  id: string;
  employee_number: string;
  full_name: string;
  job_title: string;
  employment_status: "active" | "on_leave" | "suspended" | "terminated";
  phone: string | null;
  email: string | null;
  hire_date: string | null;
  department_name: string | null;
}
