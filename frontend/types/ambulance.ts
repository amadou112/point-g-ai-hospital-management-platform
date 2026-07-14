export interface Ambulance {
  id: string;
  vehicle_number: string;
  status: "available" | "dispatched" | "maintenance";
  current_location: string | null;
  driver_name: string | null;
  last_dispatch_at: string | null;
}
