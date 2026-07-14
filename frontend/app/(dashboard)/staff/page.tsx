"use client";

import { useState } from "react";
import { useTranslations } from "next-intl";
import { Skeleton } from "@/components/ui/skeleton";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { ListPageShell } from "@/components/shared/list-page-shell";
import { StatusBadge, type StatusTone } from "@/components/shared/status-badge";
import { usePaginatedResource } from "@/hooks/use-paginated-resource";
import type { Employee } from "@/types/employee";

const PAGE_SIZE = 20;

const STATUS_TONE: Record<string, StatusTone> = {
  active: "success",
  on_leave: "warning",
  suspended: "destructive",
  terminated: "neutral",
};

export default function StaffPage() {
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const t = useTranslations("staff");
  const tc = useTranslations("common");

  const { data, isLoading, isFetching, isError } = usePaginatedResource<Employee>(
    "employees",
    "/staff/employees",
    { search: search || undefined, page, page_size: PAGE_SIZE },
  );

  const statusLabel: Record<string, string> = {
    active: t("statusActive"),
    on_leave: t("statusOnLeave"),
    suspended: t("statusSuspended"),
    terminated: t("statusTerminated"),
  };

  const totalPages = data ? Math.max(1, Math.ceil(data.total / PAGE_SIZE)) : 1;

  return (
    <ListPageShell
      title={t("title")}
      subtitle={t("subtitle")}
      search={search}
      onSearchChange={(v) => { setSearch(v); setPage(1); }}
      searchPlaceholder={t("searchPlaceholder")}
      isError={isError}
      errorMessage={tc("loadError")}
      totalLabel={data ? tc("resultsCount", { count: data.total }) : ""}
      isFetching={isFetching && !isLoading}
      refreshingLabel={tc("refreshing")}
      page={page}
      totalPages={totalPages}
      onPageChange={setPage}
      previousLabel={tc("previous")}
      nextLabel={tc("next")}
      pageLabel={tc("pageOf", { page, total: totalPages })}
    >
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>{t("columnNumber")}</TableHead>
            <TableHead>{t("columnName")}</TableHead>
            <TableHead>{t("columnJobTitle")}</TableHead>
            <TableHead>{t("columnDepartment")}</TableHead>
            <TableHead>{t("columnPhone")}</TableHead>
            <TableHead>{tc("status")}</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {isLoading &&
            Array.from({ length: 6 }).map((_, i) => (
              <TableRow key={i}>
                {Array.from({ length: 6 }).map((__, j) => (
                  <TableCell key={j}>
                    <Skeleton className="h-4 w-full max-w-32" />
                  </TableCell>
                ))}
              </TableRow>
            ))}

          {!isLoading && data?.items.length === 0 && (
            <TableRow>
              <TableCell colSpan={6} className="h-24 text-center text-muted-foreground">
                {tc("noResults")}
              </TableCell>
            </TableRow>
          )}

          {!isLoading &&
            data?.items.map((employee) => (
              <TableRow key={employee.id} className="transition-colors hover:bg-accent/40">
                <TableCell className="font-mono text-xs" dir="ltr">{employee.employee_number}</TableCell>
                <TableCell className="font-medium">{employee.full_name}</TableCell>
                <TableCell className="text-sm">{employee.job_title}</TableCell>
                <TableCell className="text-sm">{employee.department_name ?? "—"}</TableCell>
                <TableCell className="text-sm" dir="ltr">{employee.phone ?? "—"}</TableCell>
                <TableCell>
                  <StatusBadge tone={STATUS_TONE[employee.employment_status]}>
                    {statusLabel[employee.employment_status] ?? employee.employment_status}
                  </StatusBadge>
                </TableCell>
              </TableRow>
            ))}
        </TableBody>
      </Table>
    </ListPageShell>
  );
}
