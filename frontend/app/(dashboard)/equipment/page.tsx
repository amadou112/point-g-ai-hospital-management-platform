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
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { ListPageShell } from "@/components/shared/list-page-shell";
import { StatusBadge, type StatusTone } from "@/components/shared/status-badge";
import { usePaginatedResource } from "@/hooks/use-paginated-resource";
import type { Equipment } from "@/types/equipment";

const PAGE_SIZE = 20;

const STATUS_TONE: Record<string, StatusTone> = {
  operational: "success",
  maintenance: "warning",
  out_of_service: "destructive",
};

export default function EquipmentPage() {
  const [status, setStatus] = useState<string>("");
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const t = useTranslations("equipment");
  const tc = useTranslations("common");

  const { data, isLoading, isFetching, isError } = usePaginatedResource<Equipment>(
    "equipment",
    "/equipment",
    { status: status || undefined, search: search || undefined, page, page_size: PAGE_SIZE },
  );

  const statusLabel: Record<string, string> = {
    operational: t("statusOperational"),
    maintenance: t("statusMaintenance"),
    out_of_service: t("statusOutOfService"),
  };

  const totalPages = data ? Math.max(1, Math.ceil(data.total / PAGE_SIZE)) : 1;

  return (
    <ListPageShell
      title={t("title")}
      subtitle={t("subtitle")}
      search={search}
      onSearchChange={(v) => { setSearch(v); setPage(1); }}
      searchPlaceholder={t("searchPlaceholder")}
      filters={
        <Select value={status} onValueChange={(v) => { setStatus(v ?? ""); setPage(1); }}>
          <SelectTrigger className="w-48">
            <SelectValue placeholder={tc("allStatuses")}>
              {(value: string | null) => (value ? statusLabel[value] ?? value : tc("allStatuses"))}
            </SelectValue>
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="operational">{t("statusOperational")}</SelectItem>
            <SelectItem value="maintenance">{t("statusMaintenance")}</SelectItem>
            <SelectItem value="out_of_service">{t("statusOutOfService")}</SelectItem>
          </SelectContent>
        </Select>
      }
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
            <TableHead>{t("columnName")}</TableHead>
            <TableHead>{t("columnCategory")}</TableHead>
            <TableHead>{t("columnSerial")}</TableHead>
            <TableHead>{t("columnDepartment")}</TableHead>
            <TableHead>{t("columnNextService")}</TableHead>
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
            data?.items.map((item) => (
              <TableRow key={item.id} className="transition-colors hover:bg-accent/40">
                <TableCell className="font-medium">{item.name}</TableCell>
                <TableCell className="text-sm">{item.category}</TableCell>
                <TableCell className="font-mono text-xs" dir="ltr">{item.serial_number}</TableCell>
                <TableCell className="text-sm">{item.department_name ?? "—"}</TableCell>
                <TableCell className="text-sm" dir="ltr">
                  {item.next_service_due ? new Date(item.next_service_due).toLocaleDateString() : "—"}
                </TableCell>
                <TableCell>
                  <StatusBadge tone={STATUS_TONE[item.status]}>{statusLabel[item.status] ?? item.status}</StatusBadge>
                </TableCell>
              </TableRow>
            ))}
        </TableBody>
      </Table>
    </ListPageShell>
  );
}
