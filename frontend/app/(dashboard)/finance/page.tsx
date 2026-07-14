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
import type { Invoice } from "@/types/invoice";

const PAGE_SIZE = 20;

const STATUS_TONE: Record<string, StatusTone> = {
  pending: "warning",
  paid: "success",
  overdue: "destructive",
  cancelled: "neutral",
};

export default function FinancePage() {
  const [status, setStatus] = useState<string>("");
  const [page, setPage] = useState(1);
  const t = useTranslations("finance");
  const tc = useTranslations("common");

  const { data, isLoading, isFetching, isError } = usePaginatedResource<Invoice>(
    "invoices",
    "/finance/invoices",
    { status: status || undefined, page, page_size: PAGE_SIZE },
  );

  const statusLabel: Record<string, string> = {
    pending: t("statusPending"),
    paid: t("statusPaid"),
    overdue: t("statusOverdue"),
    cancelled: t("statusCancelled"),
  };
  const categoryLabel: Record<string, string> = {
    consultation: t("categoryConsultation"),
    procedure: t("categoryProcedure"),
    pharmacy: t("categoryPharmacy"),
    laboratory: t("categoryLaboratory"),
    radiology: t("categoryRadiology"),
    bed: t("categoryBed"),
    other: t("categoryOther"),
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
            <SelectItem value="pending">{t("statusPending")}</SelectItem>
            <SelectItem value="paid">{t("statusPaid")}</SelectItem>
            <SelectItem value="overdue">{t("statusOverdue")}</SelectItem>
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
            <TableHead>{t("columnInvoiceNumber")}</TableHead>
            <TableHead>{t("columnPatient")}</TableHead>
            <TableHead>{t("columnCategory")}</TableHead>
            <TableHead>{t("columnAmount")}</TableHead>
            <TableHead>{t("columnDueDate")}</TableHead>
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
            data?.items.map((invoice) => (
              <TableRow key={invoice.id} className="transition-colors hover:bg-accent/40">
                <TableCell className="font-mono text-xs" dir="ltr">{invoice.invoice_number}</TableCell>
                <TableCell>
                  <Link href={`/patients/${invoice.patient_id}`} className="font-medium hover:underline">
                    {invoice.patient_name}
                  </Link>
                </TableCell>
                <TableCell className="text-sm">{categoryLabel[invoice.category] ?? invoice.category}</TableCell>
                <TableCell className="text-sm" dir="ltr">{invoice.amount.toLocaleString()} XOF</TableCell>
                <TableCell className="text-sm" dir="ltr">
                  {invoice.due_at ? new Date(invoice.due_at).toLocaleDateString() : "—"}
                </TableCell>
                <TableCell>
                  <StatusBadge tone={STATUS_TONE[invoice.status]}>{statusLabel[invoice.status] ?? invoice.status}</StatusBadge>
                </TableCell>
              </TableRow>
            ))}
        </TableBody>
      </Table>
    </ListPageShell>
  );
}
