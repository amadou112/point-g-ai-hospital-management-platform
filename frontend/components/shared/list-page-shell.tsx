"use client";

import type { ReactNode } from "react";
import { Search } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { PageTransition } from "@/components/motion/page-transition";

export function ListPageShell({
  title,
  subtitle,
  search,
  onSearchChange,
  searchPlaceholder,
  filters,
  isError,
  errorMessage,
  totalLabel,
  isFetching,
  refreshingLabel,
  page,
  totalPages,
  onPageChange,
  previousLabel,
  nextLabel,
  pageLabel,
  children,
}: {
  title: string;
  subtitle: string;
  search?: string;
  onSearchChange?: (value: string) => void;
  searchPlaceholder?: string;
  filters?: ReactNode;
  isError?: boolean;
  errorMessage?: string;
  totalLabel?: string;
  isFetching?: boolean;
  refreshingLabel?: string;
  page: number;
  totalPages: number;
  onPageChange: (page: number) => void;
  previousLabel: string;
  nextLabel: string;
  pageLabel: string;
  children: ReactNode;
}) {
  return (
    <PageTransition>
      <div className="flex flex-col gap-6">
        <div>
          <h1 className="text-display text-xl">{title}</h1>
          <p className="text-sm text-muted-foreground">{subtitle}</p>
        </div>

        {(onSearchChange || filters) && (
          <div className="flex flex-wrap items-center gap-3">
            {onSearchChange && (
              <div className="relative max-w-sm flex-1 min-w-[200px]">
                <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
                <Input
                  placeholder={searchPlaceholder}
                  className="pl-9"
                  value={search}
                  onChange={(event) => onSearchChange(event.target.value)}
                />
              </div>
            )}
            {filters}
          </div>
        )}

        {isError && (
          <div className="rounded-md border border-destructive/30 bg-destructive/10 p-4 text-sm text-destructive">
            {errorMessage}
          </div>
        )}

        <div className="rounded-lg border">{children}</div>

        <div className="flex items-center justify-between text-sm text-muted-foreground">
          <span>
            {totalLabel ?? ""}
            {isFetching ? ` · ${refreshingLabel}` : ""}
          </span>
          <div className="flex items-center gap-2">
            <Button
              variant="outline"
              size="sm"
              disabled={page <= 1}
              onClick={() => onPageChange(Math.max(1, page - 1))}
            >
              {previousLabel}
            </Button>
            <span>{pageLabel}</span>
            <Button
              variant="outline"
              size="sm"
              disabled={page >= totalPages}
              onClick={() => onPageChange(page + 1)}
            >
              {nextLabel}
            </Button>
          </div>
        </div>
      </div>
    </PageTransition>
  );
}
