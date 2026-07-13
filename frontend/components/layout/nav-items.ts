import type { LucideIcon } from "lucide-react";
import {
  LayoutDashboard,
  Users,
  Stethoscope,
  CalendarClock,
  Siren,
  BedDouble,
  Pill,
  FlaskConical,
  ScanLine,
  Scissors,
  UserCog,
  Boxes,
  ShoppingCart,
  Wrench,
  Building2,
  Ambulance,
  Wallet,
  ShieldAlert,
  FileText,
  Sparkles,
  Radar,
  BarChart3,
  Settings,
} from "lucide-react";

export interface NavItem {
  label: string;
  href: string;
  icon: LucideIcon;
}

export const NAV_ITEMS: NavItem[] = [
  { label: "Dashboard", href: "/dashboard", icon: LayoutDashboard },
  { label: "Patients", href: "/patients", icon: Users },
  { label: "Clinical", href: "/clinical", icon: Stethoscope },
  { label: "Appointments", href: "/appointments", icon: CalendarClock },
  { label: "Emergency", href: "/emergency", icon: Siren },
  { label: "Beds", href: "/beds", icon: BedDouble },
  { label: "Pharmacy", href: "/pharmacy", icon: Pill },
  { label: "Laboratory", href: "/laboratory", icon: FlaskConical },
  { label: "Radiology", href: "/radiology", icon: ScanLine },
  { label: "Surgery", href: "/surgery", icon: Scissors },
  { label: "Staff", href: "/staff", icon: UserCog },
  { label: "Inventory", href: "/inventory", icon: Boxes },
  { label: "Procurement", href: "/procurement", icon: ShoppingCart },
  { label: "Equipment", href: "/equipment", icon: Wrench },
  { label: "Facilities", href: "/facilities", icon: Building2 },
  { label: "Ambulances", href: "/ambulances", icon: Ambulance },
  { label: "Finance", href: "/finance", icon: Wallet },
  { label: "Public Health", href: "/public-health", icon: ShieldAlert },
  { label: "Documents", href: "/documents", icon: FileText },
  { label: "AI Copilot", href: "/ai-copilot", icon: Sparkles },
  { label: "Digital Twin", href: "/digital-twin", icon: Radar },
  { label: "Reports", href: "/reports", icon: BarChart3 },
  { label: "Administration", href: "/administration", icon: Settings },
];
