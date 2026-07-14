"use client";

import { useState } from "react";
import { useTranslations } from "next-intl";
import { Skeleton } from "@/components/ui/skeleton";
import { Badge } from "@/components/ui/badge";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { ListPageShell } from "@/components/shared/list-page-shell";
import { usePaginatedResource } from "@/hooks/use-paginated-resource";
import type { Medication } from "@/types/medication";

const PAGE_SIZE = 20;

export default function PharmacyPage() {
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const t = useTranslations("pharmacy");
  const tc = useTranslations("common");

  const { data, isLoading, isFetching, isError } = usePaginatedResource<Medication>(
    "medications",
    "/pharmacy/medications",
    { search: search || undefined, page, page_size: PAGE_SIZE },
  );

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
            <TableHead>{t("columnName")}</TableHead>
            <TableHead>{t("columnCategory")}</TableHead>
            <TableHead>{t("columnStock")}</TableHead>
            <TableHead>{t("columnUnitCost")}</TableHead>
            <TableHead>{t("columnExpiry")}</TableHead>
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
            data?.items.map((medication) => (
              <TableRow key={medication.id} className="transition-colors hover:bg-accent/40">
                <TableCell className="font-medium">{medication.name}</TableCell>
                <TableCell className="text-sm">{medication.category}</TableCell>
                <TableCell className="text-sm">
                  {medication.stock_quantity} {medication.unit}
                  {medication.low_stock && (
                    <Badge variant="outline" className="ml-2 border-warning/30 bg-warning/10 text-warning">
                      {t("lowStock")}
                    </Badge>
                  )}
                </TableCell>
                <TableCell className="text-sm" dir="ltr">
                  {medication.unit_cost.toLocaleString()} XOF
                </TableCell>
                <TableCell className="text-sm" dir="ltr">
                  {medication.expiry_date ? new Date(medication.expiry_date).toLocaleDateString() : "—"}
                </TableCell>
              </TableRow>
            ))}
        </TableBody>
      </Table>
    </ListPageShell>
  );
}
