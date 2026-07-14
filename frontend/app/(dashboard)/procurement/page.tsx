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
import type { PurchaseOrder } from "@/types/purchase-order";

const PAGE_SIZE = 20;

const STATUS_TONE: Record<string, StatusTone> = {
  draft: "neutral",
  submitted: "info",
  approved: "warning",
  received: "success",
  cancelled: "destructive",
};

export default function ProcurementPage() {
  const [status, setStatus] = useState<string>("");
  const [page, setPage] = useState(1);
  const t = useTranslations("procurement");
  const tc = useTranslations("common");

  const { data, isLoading, isFetching, isError } = usePaginatedResource<PurchaseOrder>(
    "purchase-orders",
    "/procurement/orders",
    { status: status || undefined, page, page_size: PAGE_SIZE },
  );

  const statusLabel: Record<string, string> = {
    draft: t("statusDraft"),
    submitted: t("statusSubmitted"),
    approved: t("statusApproved"),
    received: t("statusReceived"),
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
            <SelectItem value="draft">{t("statusDraft")}</SelectItem>
            <SelectItem value="submitted">{t("statusSubmitted")}</SelectItem>
            <SelectItem value="approved">{t("statusApproved")}</SelectItem>
            <SelectItem value="received">{t("statusReceived")}</SelectItem>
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
            <TableHead>{t("columnOrderNumber")}</TableHead>
            <TableHead>{t("columnVendor")}</TableHead>
            <TableHead>{t("columnTotal")}</TableHead>
            <TableHead>{t("columnOrderedAt")}</TableHead>
            <TableHead>{t("columnExpectedDelivery")}</TableHead>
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
                <TableCell className="font-mono text-xs" dir="ltr">{order.order_number}</TableCell>
                <TableCell className="font-medium">{order.vendor_name}</TableCell>
                <TableCell className="text-sm" dir="ltr">{order.total_amount.toLocaleString()} XOF</TableCell>
                <TableCell className="text-sm" dir="ltr">
                  {new Date(order.ordered_at).toLocaleDateString()}
                </TableCell>
                <TableCell className="text-sm" dir="ltr">
                  {order.expected_delivery_at ? new Date(order.expected_delivery_at).toLocaleDateString() : "—"}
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
