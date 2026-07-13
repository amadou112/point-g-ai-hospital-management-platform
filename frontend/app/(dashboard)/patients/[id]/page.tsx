"use client";

import { use } from "react";
import Link from "next/link";
import { ArrowLeft, Calendar, MapPin, Phone, Wallet } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { usePatient } from "@/hooks/use-patient";
import { PageTransition } from "@/components/motion/page-transition";

const INSURANCE_LABEL: Record<string, string> = {
  cash: "Cash",
  insurance: "Insurance",
  government: "Government",
  charity: "Charity",
};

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

  return (
    <PageTransition>
    <div className="mx-auto flex w-full max-w-3xl flex-col gap-6">
      <div>
        <Button variant="ghost" size="sm" render={<Link href="/patients" />} nativeButton={false}>
          <ArrowLeft className="h-4 w-4" />
          Back to Patients
        </Button>
      </div>

      {isError && (
        <div className="rounded-md border border-destructive/30 bg-destructive/10 p-4 text-sm text-destructive">
          Could not load this patient record.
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
                <p className="mt-1 font-mono text-xs text-muted-foreground">
                  {patient.patient_number}
                </p>
              </div>
              <Badge variant="secondary">
                {INSURANCE_LABEL[patient.insurance_category] ?? patient.insurance_category}
              </Badge>
            </CardHeader>
            <CardContent>
              <dl className="grid gap-4 sm:grid-cols-2">
                <div className="flex items-start gap-2">
                  <Calendar className="mt-0.5 h-4 w-4 text-muted-foreground" />
                  <div>
                    <dt className="text-xs text-muted-foreground">Date of birth</dt>
                    <dd className="text-sm">
                      {patient.date_of_birth} ({calculateAge(patient.date_of_birth)} yrs, {patient.gender})
                    </dd>
                  </div>
                </div>
                <div className="flex items-start gap-2">
                  <Phone className="mt-0.5 h-4 w-4 text-muted-foreground" />
                  <div>
                    <dt className="text-xs text-muted-foreground">Phone</dt>
                    <dd className="text-sm">{patient.phone ?? "—"}</dd>
                  </div>
                </div>
                <div className="flex items-start gap-2">
                  <MapPin className="mt-0.5 h-4 w-4 text-muted-foreground" />
                  <div>
                    <dt className="text-xs text-muted-foreground">Region / Address</dt>
                    <dd className="text-sm">
                      {patient.region ?? "—"}
                      {patient.address ? ` · ${patient.address}` : ""}
                    </dd>
                  </div>
                </div>
                <div className="flex items-start gap-2">
                  <Wallet className="mt-0.5 h-4 w-4 text-muted-foreground" />
                  <div>
                    <dt className="text-xs text-muted-foreground">Registered</dt>
                    <dd className="text-sm">
                      {new Date(patient.created_at).toLocaleDateString()}
                    </dd>
                  </div>
                </div>
              </dl>
            </CardContent>
          </Card>

          <div className="rounded-lg border border-dashed p-8 text-center text-sm text-muted-foreground">
            Clinical history, allergies, medications, and the full patient
            timeline will appear here once the EMR module is built
            (CLAUDE.md §5.2).
          </div>
        </>
      )}
    </div>
    </PageTransition>
  );
}
