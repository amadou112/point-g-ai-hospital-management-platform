"use client";

import { useState } from "react";
import Link from "next/link";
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
import type { LabOrder } from "@/types/lab-order";

const PAGE_SIZE = 20;

const STATUS_TONE: Record<string, StatusTone> = {
  ordered: "warning",
  in_progress: "info",
  completed: "success",
};

const FLAG_TONE: Record<string, StatusTone> = {
  normal: "success",
  abnormal: "warning",
  critical: "destructive",
};

export default function LaboratoryPage() {
  const [status, setStatus] = useState<string>("");
  const [page, setPage] = useState(1);
  const t = useTranslations("laboratory");
  const tc = useTranslations("common");

  const { data, isLoading, isFetching, isError } = usePaginatedResource<LabOrder>(
    "lab-orders",
    "/laboratory/orders",
    { status: status || undefined, page, page_size: PAGE_SIZE },
  );

  const statusLabel: Record<string, string> = {
    ordered: t("statusOrdered"),
    in_progress: t("statusInProgress"),
    completed: t("statusCompleted"),
  };
  const flagLabel: Record<string, string> = {
    normal: t("flagNormal"),
    abnormal: t("flagAbnormal"),
    critical: t("flagCritical"),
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
            <SelectItem value="ordered">{t("statusOrdered")}</SelectItem>
            <SelectItem value="in_progress">{t("statusInProgress")}</SelectItem>
            <SelectItem value="completed">{t("statusCompleted")}</SelectItem>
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
            <TableHead>{t("columnPatient")}</TableHead>
            <TableHead>{t("columnTest")}</TableHead>
            <TableHead>{t("columnOrderedBy")}</TableHead>
            <TableHead>{t("columnOrderedAt")}</TableHead>
            <TableHead>{t("columnResult")}</TableHead>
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
            data?.items.map((order) => (
              <TableRow key={order.id} className="transition-colors hover:bg-accent/40">
                <TableCell>
                  <Link href={`/patients/${order.patient_id}`} className="font-medium hover:underline">
                    {order.patient_name}
                  </Link>
                </TableCell>
                <TableCell className="text-sm">{order.test_name}</TableCell>
                <TableCell className="text-sm">{order.ordered_by_name ?? "—"}</TableCell>
                <TableCell className="text-sm" dir="ltr">
                  {new Date(order.ordered_at).toLocaleString()}
                </TableCell>
                <TableCell>
                  {order.result_flag ? (
                    <StatusBadge tone={FLAG_TONE[order.result_flag]}>{flagLabel[order.result_flag]}</StatusBadge>
                  ) : (
                    "—"
                  )}
                </TableCell>
                <TableCell>
                  <StatusBadge tone={STATUS_TONE[order.status]}>{statusLabel[order.status] ?? order.status}</StatusBadge>
                </TableCell>
              </TableRow>
            ))}
        </TableBody>
      </Table>
    </ListPageShell>
  );
}
