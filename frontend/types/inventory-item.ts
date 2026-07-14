export interface InventoryItem {
  id: string;
  name: string;
  category: string;
  sku: string;
  quantity_on_hand: number;
  reorder_level: number;
  unit: string;
  location: string | null;
  low_stock: boolean;
}
