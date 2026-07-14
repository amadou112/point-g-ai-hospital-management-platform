"use client";

import { use } from "react";
import Link from "next/link";
import { ArrowLeft, BedDouble, Calendar, MapPin, Phone, Wallet } from "lucide-react";
import { useTranslations } from "next-intl";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { usePatient } from "@/hooks/use-patient";
import { useActiveAdmissionForPatient } from "@/hooks/use-admissions";
import { PageTransition } from "@/components/motion/page-transition";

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

export default function PatientProfilePage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = use(params);
  const { data: patient, isLoading, isError } = usePatient(id);
  const { data: activeAdmissions } = useActiveAdmissionForPatient(patient?.id);
  const t = useTranslations("patientProfile");
  const tPatients = useTranslations("patients");
  const tForm = useTranslations("patientForm");
  const tBeds = useTranslations("beds");

  const admission = activeAdmissions?.items[0];

  const insuranceLabel: Record<string, string> = {
    cash: tPatients("insuranceCash"),
    insurance: tPatients("insuranceInsurance"),
    government: tPatients("insuranceGovernment"),
    charity: tPatients("insuranceCharity"),
  };

  const genderLabel: Record<string, string> = {
    female: tForm("genderFemale"),
    male: tForm("genderMale"),
    other: tForm("genderOther"),
  };

  return (
    <PageTransition>
    <div className="mx-auto flex w-full max-w-3xl flex-col gap-6">
      <div>
        <Button variant="ghost" size="sm" render={<Link href="/patients" />} nativeButton={false}>
          <ArrowLeft className="h-4 w-4" />
          {t("back")}
        </Button>
      </div>

      {isError && (
        <div className="rounded-md border border-destructive/30 bg-destructive/10 p-4 text-sm text-destructive">
          {t("loadError")}
        </div>
      )}

      {isLoading && (
        <Card>
          <CardContent className="space-y-3 pt-6">
            <Skeleton className="h-6 w-48" />
            <Skeleton className="h-4 w-64" />
            <Skeleton className="h-4 w-40" />
          </CardContent>
        </Card>
      )}

      {patient && (
        <>
          <Card>
            <CardHeader className="flex flex-row items-start justify-between gap-4 space-y-0">
              <div>
                <CardTitle className="text-display text-xl">
                  {patient.first_name} {patient.last_name}
                </CardTitle>
                <p className="mt-1 font-mono text-xs text-muted-foreground" dir="ltr">
                  {patient.patient_number}
                </p>
              </div>
              <Badge variant="secondary">
                {insuranceLabel[patient.insurance_category] ?? patient.insurance_category}
              </Badge>
            </CardHeader>
            <CardContent>
              <dl className="grid gap-4 sm:grid-cols-2">
                <div className="flex items-start gap-2">
                  <Calendar className="mt-0.5 h-4 w-4 text-muted-foreground" />
                  <div>
                    <dt className="text-xs text-muted-foreground">{t("dateOfBirth")}</dt>
                    <dd className="text-sm">
                      {patient.date_of_birth} ({tPatients("yearsOld", { age: calculateAge(patient.date_of_birth) })}, {genderLabel[patient.gender] ?? patient.gender})
                    </dd>
                  </div>
                </div>
                <div className="flex items-start gap-2">
                  <Phone className="mt-0.5 h-4 w-4 text-muted-foreground" />
                  <div>
                    <dt className="text-xs text-muted-foreground">{t("phone")}</dt>
                    <dd className="text-sm" dir="ltr">{patient.phone ?? "—"}</dd>
                  </div>
                </div>
                <div className="flex items-start gap-2">
                  <MapPin className="mt-0.5 h-4 w-4 text-muted-foreground" />
                  <div>
                    <dt className="text-xs text-muted-foreground">{t("regionAddress")}</dt>
                    <dd className="text-sm">
                      {patient.region ?? "—"}
                      {patient.address ? ` · ${patient.address}` : ""}
                    </dd>
                  </div>
                </div>
                <div className="flex items-start gap-2">
                  <Wallet className="mt-0.5 h-4 w-4 text-muted-foreground" />
                  <div>
                    <dt className="text-xs text-muted-foreground">{t("registered")}</dt>
                    <dd className="text-sm">
                      {new Date(patient.created_at).toLocaleDateString()}
                    </dd>
                  </div>
                </div>
              </dl>
            </CardContent>
          </Card>

          <Card className={admission ? "border-primary/30 bg-primary/5" : undefined}>
            <CardContent className="flex items-center gap-3 pt-6">
              <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-primary/10 text-primary">
                <BedDouble className="h-4 w-4" />
              </div>
              {admission ? (
                <div className="flex-1 text-sm">
                  <p className="font-medium">
                    {t("currentlyAdmitted", {
                      department: admission.department_name,
                      bed: admission.bed.bed_number,
                    })}
                  </p>
                  <p className="text-xs text-muted-foreground">
                    {admission.reason} ·{" "}
                    {t("admittedSince", {
                      date: new Date(admission.admitted_at).toLocaleDateString(),
                    })}
                  </p>
                </div>
              ) : (
                <p className="flex-1 text-sm text-muted-foreground">{t("notAdmitted")}</p>
              )}
              <Button variant="outline" size="sm" render={<Link href="/beds" />} nativeButton={false}>
                {tBeds("title")}
              </Button>
            </CardContent>
          </Card>

          <div className="rounded-lg border border-dashed p-8 text-center text-sm text-muted-foreground">
            {t("timelineNote")}
          </div>
        </>
      )}
    </div>
    </PageTransition>
  );
}
