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
import type { Surgery } from "@/types/surgery";

const PAGE_SIZE = 20;

const STATUS_TONE: Record<string, StatusTone> = {
  scheduled: "info",
  in_progress: "warning",
  completed: "success",
  cancelled: "neutral",
};

export default function SurgeryPage() {
  const [status, setStatus] = useState<string>("");
  const [page, setPage] = useState(1);
  const t = useTranslations("surgery");
  const tc = useTranslations("common");

  const { data, isLoading, isFetching, isError } = usePaginatedResource<Surgery>(
    "surgeries",
    "/surgery/cases",
    { status: status || undefined, page, page_size: PAGE_SIZE },
  );

  const statusLabel: Record<string, string> = {
    scheduled: t("statusScheduled"),
    in_progress: t("statusInProgress"),
    completed: t("statusCompleted"),
    cancelled: t("statusCancelled"),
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
            <SelectItem value="scheduled">{t("statusScheduled")}</SelectItem>
            <SelectItem value="in_progress">{t("statusInProgress")}</SelectItem>
            <SelectItem value="completed">{t("statusCompleted")}</SelectItem>
            <SelectItem value="cancelled">{t("statusCancelled")}</SelectItem>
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
            <TableHead>{t("columnProcedure")}</TableHead>
            <TableHead>{t("columnSurgeon")}</TableHead>
            <TableHead>{t("columnOperatingRoom")}</TableHead>
            <TableHead>{t("columnScheduledAt")}</TableHead>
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
            data?.items.map((surgery) => (
              <TableRow key={surgery.id} className="transition-colors hover:bg-accent/40">
                <TableCell>
                  <Link href={`/patients/${surgery.patient_id}`} className="font-medium hover:underline">
                    {surgery.patient_name}
                  </Link>
                </TableCell>
                <TableCell className="text-sm">{surgery.procedure_name}</TableCell>
                <TableCell className="text-sm">{surgery.surgeon_name ?? "—"}</TableCell>
                <TableCell className="text-sm" dir="ltr">{surgery.operating_room}</TableCell>
                <TableCell className="text-sm" dir="ltr">
                  {new Date(surgery.scheduled_at).toLocaleString()}
                </TableCell>
                <TableCell>
                  <StatusBadge tone={STATUS_TONE[surgery.status]}>{statusLabel[surgery.status] ?? surgery.status}</StatusBadge>
                </TableCell>
              </TableRow>
            ))}
        </TableBody>
      </Table>
    </ListPageShell>
  );
}
