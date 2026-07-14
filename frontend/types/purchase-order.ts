export interface PurchaseOrder {
  id: string;
  order_number: string;
  vendor_name: string;
  status: "draft" | "submitted" | "approved" | "received" | "cancelled";
  total_amount: number;
  ordered_at: string;
  expected_delivery_at: string | null;
}
