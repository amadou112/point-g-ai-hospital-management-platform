"use client";

import { useState } from "react";
import Link from "next/link";
import { Plus, Search } from "lucide-react";
import { useTranslations } from "next-intl";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { usePatients } from "@/hooks/use-patients";
import { PageTransition } from "@/components/motion/page-transition";

const PAGE_SIZE = 20;

function calculateAge(dateOfBirth: string): number {
  const dob = new Date(dateOfBirth);
  const today = new Date();
  let age = today.getFullYear() - dob.getFullYear();
  const monthDiff = today.getMonth() - dob.getMonth();
  if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < dob.getDate())) {
    age -= 1;
  }
  return age;
}

export default function PatientsPage() {
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const { data, isLoading, isFetching, isError } = usePatients({
    search: search || undefined,
    page,
    pageSize: PAGE_SIZE,
  });
  const t = useTranslations("patients");
  const tForm = useTranslations("patientForm");

  const insuranceLabel: Record<string, string> = {
    cash: t("insuranceCash"),
    insurance: t("insuranceInsurance"),
    government: t("insuranceGovernment"),
    charity: t("insuranceCharity"),
  };

  const genderLabel: Record<string, string> = {
    female: tForm("genderFemale"),
    male: tForm("genderMale"),
    other: tForm("genderOther"),
  };

  const totalPages = data ? Math.max(1, Math.ceil(data.total / PAGE_SIZE)) : 1;

  return (
    <PageTransition>
    <div className="flex flex-col gap-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-display text-xl">{t("title")}</h1>
          <p className="text-sm text-muted-foreground">{t("subtitle")}</p>
        </div>
        <Button
          render={<Link href="/patients/new" />}
          nativeButton={false}
          className="transition-transform duration-200 hover:scale-[1.03] active:scale-[0.98]"
        >
          <Plus className="h-4 w-4" />
          {t("newPatient")}
        </Button>
      </div>

      <div className="relative max-w-sm">
        <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
        <Input
          placeholder={t("searchPlaceholder")}
          className="pl-9"
          value={search}
          onChange={(event) => {
            setSearch(event.target.value);
            setPage(1);
          }}
        />
      </div>

      {isError && (
        <div className="rounded-md border border-destructive/30 bg-destructive/10 p-4 text-sm text-destructive">
          {t("loadError")}
        </div>
      )}

      <div className="rounded-lg border">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>{t("columnNumber")}</TableHead>
              <TableHead>{t("columnName")}</TableHead>
              <TableHead>{t("columnAgeGender")}</TableHead>
              <TableHead>{t("columnPhone")}</TableHead>
              <TableHead>{t("columnRegion")}</TableHead>
              <TableHead>{t("columnCoverage")}</TableHead>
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
                  {t("noPatients")}
                </TableCell>
              </TableRow>
            )}

            {!isLoading &&
              data?.items.map((patient) => (
                <TableRow key={patient.id} className="transition-colors hover:bg-accent/40">
                  <TableCell className="font-mono text-xs" dir="ltr">
                    <Link
                      href={`/patients/${patient.id}`}
                      className="hover:underline"
                    >
                      {patient.patient_number}
                    </Link>
                  </TableCell>
                  <TableCell>
                    <Link href={`/patients/${patient.id}`} className="font-medium hover:underline">
                      {patient.first_name} {patient.last_name}
                    </Link>
                  </TableCell>
                  <TableCell className="text-sm text-muted-foreground">
                    {t("yearsOld", { age: calculateAge(patient.date_of_birth) })} · {genderLabel[patient.gender] ?? patient.gender}
                  </TableCell>
                  <TableCell className="text-sm" dir="ltr">{patient.phone ?? "—"}</TableCell>
                  <TableCell className="text-sm">{patient.region ?? "—"}</TableCell>
                  <TableCell>
                    <Badge variant="secondary">
                      {insuranceLabel[patient.insurance_category] ?? patient.insurance_category}
                    </Badge>
                  </TableCell>
                </TableRow>
              ))}
          </TableBody>
        </Table>
      </div>

      <div className="flex items-center justify-between text-sm text-muted-foreground">
        <span>
          {data ? t("totalCount", { count: data.total }) : ""}
          {isFetching && !isLoading ? ` · ${t("refreshing")}` : ""}
        </span>
        <div className="flex items-center gap-2">
          <Button
            variant="outline"
            size="sm"
            disabled={page <= 1}
            onClick={() => setPage((p) => Math.max(1, p - 1))}
          >
            {t("previous")}
          </Button>
          <span>
            {t("pageOf", { page, total: totalPages })}
          </span>
          <Button
            variant="outline"
            size="sm"
            disabled={page >= totalPages}
            onClick={() => setPage((p) => p + 1)}
          >
            {t("next")}
          </Button>
        </div>
      </div>
    </div>
    </PageTransition>
  );
}
