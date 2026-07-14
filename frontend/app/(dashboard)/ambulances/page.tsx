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
import type { Ambulance } from "@/types/ambulance";

const PAGE_SIZE = 20;

const STATUS_TONE: Record<string, StatusTone> = {
  available: "success",
  dispatched: "info",
  maintenance: "warning",
};

export default function AmbulancesPage() {
  const [status, setStatus] = useState<string>("");
  const [page, setPage] = useState(1);
  const t = useTranslations("ambulances");
  const tc = useTranslations("common");

  const { data, isLoading, isFetching, isError } = usePaginatedResource<Ambulance>(
    "ambulances",
    "/ambulances",
    { status: status || undefined, page, page_size: PAGE_SIZE },
  );

  const statusLabel: Record<string, string> = {
    available: t("statusAvailable"),
    dispatched: t("statusDispatched"),
    maintenance: t("statusMaintenance"),
  };

  const totalPages = data ? Math.max(1, Math.ceil(data.total / PAGE_SIZE)) : 1;

  return (
    <ListPageShell
      title={t("title")}
      subtitle={t("subtitle")}
      filters={
        <Select value={status} onValueChange={(v) => { setStatus(v ?? ""); setPage(1); }}>
          <SelectTrigger className="w-48">
            <SelectValue placeholder={tc("allStatuses")}>
              {(value: string | null) => (value ? statusLabel[value] ?? value : tc("allStatuses"))}
            </SelectValue>
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="available">{t("statusAvailable")}</SelectItem>
            <SelectItem value="dispatched">{t("statusDispatched")}</SelectItem>
            <SelectItem value="maintenance">{t("statusMaintenance")}</SelectItem>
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
            <TableHead>{t("columnVehicle")}</TableHead>
            <TableHead>{t("columnLocation")}</TableHead>
            <TableHead>{t("columnDriver")}</TableHead>
            <TableHead>{t("columnLastDispatch")}</TableHead>
            <TableHead>{tc("status")}</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {isLoading &&
            Array.from({ length: 6 }).map((_, i) => (
              <TableRow key={i}>
                {Array.from({ length: 5 }).map((__, j) => (
                  <TableCell key={j}>
                    <Skeleton className="h-4 w-full max-w-32" />
                  </TableCell>
                ))}
              </TableRow>
            ))}

          {!isLoading && data?.items.length === 0 && (
            <TableRow>
              <TableCell colSpan={5} className="h-24 text-center text-muted-foreground">
                {tc("noResults")}
              </TableCell>
            </TableRow>
          )}

          {!isLoading &&
            data?.items.map((ambulance) => (
              <TableRow key={ambulance.id} className="transition-colors hover:bg-accent/40">
                <TableCell className="font-mono text-xs" dir="ltr">{ambulance.vehicle_number}</TableCell>
                <TableCell className="text-sm">{ambulance.current_location ?? "—"}</TableCell>
                <TableCell className="text-sm">{ambulance.driver_name ?? "—"}</TableCell>
                <TableCell className="text-sm" dir="ltr">
                  {ambulance.last_dispatch_at ? new Date(ambulance.last_dispatch_at).toLocaleString() : "—"}
                </TableCell>
                <TableCell>
                  <StatusBadge tone={STATUS_TONE[ambulance.status]}>{statusLabel[ambulance.status] ?? ambulance.status}</StatusBadge>
                </TableCell>
              </TableRow>
            ))}
        </TableBody>
      </Table>
    </ListPageShell>
  );
}
