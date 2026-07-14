export interface Medication {
  id: string;
  name: string;
  category: string;
  unit: string;
  stock_quantity: number;
  reorder_level: number;
  unit_cost: number;
  expiry_date: string | null;
  low_stock: boolean;
}
