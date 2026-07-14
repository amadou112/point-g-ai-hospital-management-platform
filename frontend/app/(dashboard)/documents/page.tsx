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
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { ListPageShell } from "@/components/shared/list-page-shell";
import { usePaginatedResource } from "@/hooks/use-paginated-resource";
import type { Document } from "@/types/document";

const PAGE_SIZE = 20;

export default function DocumentsPage() {
  const [category, setCategory] = useState<string>("");
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const t = useTranslations("documents");
  const tc = useTranslations("common");

  const { data, isLoading, isFetching, isError } = usePaginatedResource<Document>(
    "documents",
    "/documents",
    { category: category || undefined, search: search || undefined, page, page_size: PAGE_SIZE },
  );

  const categoryLabel: Record<string, string> = {
    policy: t("categoryPolicy"),
    patient_record: t("categoryPatientRecord"),
    consent_form: t("categoryConsentForm"),
    report: t("categoryReport"),
    lab_result: t("categoryLabResult"),
    imaging_report: t("categoryImagingReport"),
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
        <Select value={category} onValueChange={(v) => { setCategory(v ?? ""); setPage(1); }}>
          <SelectTrigger className="w-56">
            <SelectValue placeholder={t("allCategories")}>
              {(value: string | null) => (value ? categoryLabel[value] ?? value : t("allCategories"))}
            </SelectValue>
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="policy">{t("categoryPolicy")}</SelectItem>
            <SelectItem value="patient_record">{t("categoryPatientRecord")}</SelectItem>
            <SelectItem value="consent_form">{t("categoryConsentForm")}</SelectItem>
            <SelectItem value="report">{t("categoryReport")}</SelectItem>
            <SelectItem value="lab_result">{t("categoryLabResult")}</SelectItem>
            <SelectItem value="imaging_report">{t("categoryImagingReport")}</SelectItem>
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
            <TableHead>{t("columnTitle")}</TableHead>
            <TableHead>{t("columnCategory")}</TableHead>
            <TableHead>{t("columnPatient")}</TableHead>
            <TableHead>{t("columnUploadedBy")}</TableHead>
            <TableHead>{t("columnUploadedAt")}</TableHead>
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
            data?.items.map((document) => (
              <TableRow key={document.id} className="transition-colors hover:bg-accent/40">
                <TableCell className="font-medium">
                  {document.title}
                  <Badge variant="outline" className="ml-2 uppercase">{document.file_type}</Badge>
                </TableCell>
                <TableCell className="text-sm">{categoryLabel[document.category] ?? document.category}</TableCell>
                <TableCell className="text-sm">{document.patient_name ?? "—"}</TableCell>
                <TableCell className="text-sm">{document.uploaded_by_name ?? "—"}</TableCell>
                <TableCell className="text-sm" dir="ltr">
                  {new Date(document.uploaded_at).toLocaleDateString()}
                </TableCell>
              </TableRow>
            ))}
        </TableBody>
      </Table>
    </ListPageShell>
  );
}
