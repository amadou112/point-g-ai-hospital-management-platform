export interface Equipment {
  id: string;
  name: string;
  category: string;
  serial_number: string;
  department_name: string | null;
  status: "operational" | "maintenance" | "out_of_service";
  last_serviced_at: string | null;
  next_service_due: string | null;
}
