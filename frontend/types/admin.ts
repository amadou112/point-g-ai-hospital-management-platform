export interface AdminUser {
  id: string;
  email: string;
  full_name: string;
  role_name: string;
  is_active: boolean;
}

export interface AdminRole {
  id: string;
  name: string;
  description: string | null;
  permission_codes: string[];
  user_count: number;
}

export interface AuditLogEntry {
  id: string;
  user_name: string | null;
  action: string;
  entity_type: string;
  entity_id: string | null;
  ip_address: string | null;
  created_at: string;
}
