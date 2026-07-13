"use client";

import { useState } from "react";
import Link from "next/link";
import { Plus, Search } from "lucide-react";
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

export default function PatientsPage() {
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const { data, isLoading, isFetching, isError } = usePatients({
    search: search || undefined,
    page,
    pageSize: PAGE_SIZE,
  });

  const totalPages = data ? Math.max(1, Math.ceil(data.total / PAGE_SIZE)) : 1;

  return (
    <PageTransition>
    <div className="flex flex-col gap-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-display text-xl">Patients</h1>
          <p className="text-sm text-muted-foreground">
            Search by name, patient number, or phone. Synthetic demonstration data only.
          </p>
        </div>
        <Button
          render={<Link href="/patients/new" />}
          nativeButton={false}
          className="transition-transform duration-200 hover:scale-[1.03] active:scale-[0.98]"
        >
          <Plus className="h-4 w-4" />
          New Patient
        </Button>
      </div>

      <div className="relative max-w-sm">
        <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
        <Input
          placeholder="Search patients..."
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
          Could not load patients from the API.
        </div>
      )}

      <div className="rounded-lg border">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Patient #</TableHead>
              <TableHead>Name</TableHead>
              <TableHead>Age / Gender</TableHead>
              <TableHead>Phone</TableHead>
              <TableHead>Region</TableHead>
              <TableHead>Coverage</TableHead>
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
                  No patients found.
                </TableCell>
              </TableRow>
            )}

            {!isLoading &&
              data?.items.map((patient) => (
                <TableRow key={patient.id} className="transition-colors hover:bg-accent/40">
                  <TableCell className="font-mono text-xs">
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
                    {calculateAge(patient.date_of_birth)} yrs · {patient.gender}
                  </TableCell>
                  <TableCell className="text-sm">{patient.phone ?? "—"}</TableCell>
                  <TableCell className="text-sm">{patient.region ?? "—"}</TableCell>
                  <TableCell>
                    <Badge variant="secondary">
                      {INSURANCE_LABEL[patient.insurance_category] ?? patient.insurance_category}
                    </Badge>
                  </TableCell>
                </TableRow>
              ))}
          </TableBody>
        </Table>
      </div>

      <div className="flex items-center justify-between text-sm text-muted-foreground">
        <span>
          {data ? `${data.total} patient${data.total === 1 ? "" : "s"} total` : ""}
          {isFetching && !isLoading ? " · refreshing…" : ""}
        </span>
        <div className="flex items-center gap-2">
          <Button
            variant="outline"
            size="sm"
            disabled={page <= 1}
            onClick={() => setPage((p) => Math.max(1, p - 1))}
          >
            Previous
          </Button>
          <span>
            Page {page} of {totalPages}
          </span>
          <Button
            variant="outline"
            size="sm"
            disabled={page >= totalPages}
            onClick={() => setPage((p) => p + 1)}
          >
            Next
          </Button>
        </div>
      </div>
    </div>
    </PageTransition>
  );
}
