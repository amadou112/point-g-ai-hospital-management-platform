"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { motion } from "framer-motion";
import { useTranslations } from "next-intl";
import { cn } from "@/lib/utils";
import { NAV_ITEMS } from "./nav-items";
import { HeartPulse } from "lucide-react";

export function Sidebar() {
  const pathname = usePathname();
  const tNav = useTranslations("nav");
  const tCommon = useTranslations("common");

  return (
    <aside className="relative hidden md:flex w-64 shrink-0 flex-col border-r border-sidebar-border bg-sidebar text-sidebar-foreground">
      <div className="pointer-events-none absolute inset-0 bg-dot-grid text-sidebar-foreground/[0.03]" />
      <div className="relative flex items-center gap-2 px-4 py-4 border-b border-sidebar-border">
        <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-sidebar-primary/15">
          <HeartPulse className="h-5 w-5 text-sidebar-primary" />
        </div>
        <div className="leading-tight">
          <p className="text-sm font-semibold">{tCommon("appName")}</p>
          <p className="text-xs text-sidebar-foreground/50">{tCommon("platformName")}</p>
        </div>
      </div>
      <nav className="relative flex-1 overflow-y-auto px-2 py-3 space-y-0.5">
        {NAV_ITEMS.map((item) => {
          const active =
            pathname === item.href || pathname.startsWith(`${item.href}/`);
          const Icon = item.icon;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "group relative flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium transition-colors",
                active
                  ? "text-sidebar-primary-foreground"
                  : "text-sidebar-foreground/70 hover:text-sidebar-accent-foreground",
              )}
            >
              {active && (
                <motion.span
                  layoutId="sidebar-active-pill"
                  className="absolute inset-0 rounded-md bg-sidebar-primary shadow-glow-primary"
                  transition={{ type: "spring", stiffness: 400, damping: 32 }}
                />
              )}
              {!active && (
                <span className="absolute inset-0 scale-95 rounded-md bg-sidebar-accent opacity-0 transition-all duration-200 group-hover:scale-100 group-hover:opacity-100" />
              )}
              <Icon className="relative h-4 w-4 shrink-0 transition-transform duration-200 group-hover:scale-110" />
              {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
              <span className="relative truncate">{tNav(item.labelKey as any)}</span>
            </Link>
          );
        })}
      </nav>
    </aside>
  );
}
