export interface AuthenticatedUser {
  id: string;
  email: string;
  full_name: string;
  role: string;
  permissions: string[];
  department_id?: string | null;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface LoginResponse {
  user: AuthenticatedUser;
}
