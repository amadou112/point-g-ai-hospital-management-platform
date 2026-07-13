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
  labelKey: string;
  href: string;
  icon: LucideIcon;
}

export const NAV_ITEMS: NavItem[] = [
  { labelKey: "dashboard", href: "/dashboard", icon: LayoutDashboard },
  { labelKey: "patients", href: "/patients", icon: Users },
  { labelKey: "clinical", href: "/clinical", icon: Stethoscope },
  { labelKey: "appointments", href: "/appointments", icon: CalendarClock },
  { labelKey: "emergency", href: "/emergency", icon: Siren },
  { labelKey: "beds", href: "/beds", icon: BedDouble },
  { labelKey: "pharmacy", href: "/pharmacy", icon: Pill },
  { labelKey: "laboratory", href: "/laboratory", icon: FlaskConical },
  { labelKey: "radiology", href: "/radiology", icon: ScanLine },
  { labelKey: "surgery", href: "/surgery", icon: Scissors },
  { labelKey: "staff", href: "/staff", icon: UserCog },
  { labelKey: "inventory", href: "/inventory", icon: Boxes },
  { labelKey: "procurement", href: "/procurement", icon: ShoppingCart },
  { labelKey: "equipment", href: "/equipment", icon: Wrench },
  { labelKey: "facilities", href: "/facilities", icon: Building2 },
  { labelKey: "ambulances", href: "/ambulances", icon: Ambulance },
  { labelKey: "finance", href: "/finance", icon: Wallet },
  { labelKey: "publicHealth", href: "/public-health", icon: ShieldAlert },
  { labelKey: "documents", href: "/documents", icon: FileText },
  { labelKey: "aiCopilot", href: "/ai-copilot", icon: Sparkles },
  { labelKey: "digitalTwin", href: "/digital-twin", icon: Radar },
  { labelKey: "reports", href: "/reports", icon: BarChart3 },
  { labelKey: "administration", href: "/administration", icon: Settings },
];
