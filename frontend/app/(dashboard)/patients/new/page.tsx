"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Controller, useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/components/ui/alert-dialog";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useCreatePatient } from "@/hooks/use-create-patient";
import { ApiError } from "@/lib/api";
import type { DuplicateCandidate, PatientFormValues } from "@/types/patient";
import { PageTransition } from "@/components/motion/page-transition";

const patientSchema = z.object({
  first_name: z.string().min(1, "First name is required").max(150),
  last_name: z.string().min(1, "Last name is required").max(150),
  date_of_birth: z.string().min(1, "Date of birth is required"),
  gender: z.enum(["male", "female", "other"]),
  phone: z.string().max(30).optional().or(z.literal("")),
  region: z.string().max(100).optional().or(z.literal("")),
  address: z.string().max(500).optional().or(z.literal("")),
  insurance_category: z.enum(["cash", "insurance", "government", "charity"]),
});

type FormValues = z.infer<typeof patientSchema>;

export default function NewPatientPage() {
  const router = useRouter();
  const createPatient = useCreatePatient();
  const [duplicates, setDuplicates] = useState<DuplicateCandidate[] | null>(null);
  const [pendingValues, setPendingValues] = useState<PatientFormValues | null>(null);

  const {
    register,
    control,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<FormValues>({
    resolver: zodResolver(patientSchema),
    defaultValues: { gender: "female", insurance_category: "cash" },
  });

  function submit(values: PatientFormValues, force: boolean) {
    createPatient.mutate(
      { values, force },
      {
        onSuccess: (patient) => {
          toast.success(`${patient.first_name} ${patient.last_name} registered`);
          router.push(`/patients/${patient.id}`);
        },
        onError: (err) => {
          if (err instanceof ApiError && err.status === 409) {
            const detail = err.detail as { candidates?: DuplicateCandidate[] } | undefined;
            setDuplicates(detail?.candidates ?? []);
            setPendingValues(values);
            return;
          }
          toast.error(
            err instanceof ApiError ? err.message : "Failed to register patient",
          );
        },
      },
    );
  }

  function onSubmit(values: FormValues) {
    submit(
      {
        ...values,
        phone: values.phone || undefined,
        region: values.region || undefined,
        address: values.address || undefined,
      },
      false,
    );
  }

  return (
    <PageTransition>
    <div className="mx-auto flex w-full max-w-2xl flex-col gap-6">
      <div>
        <h1 className="text-display text-xl">Register New Patient</h1>
        <p className="text-sm text-muted-foreground">
          A unique patient number is generated automatically. Synthetic demonstration data only.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Demographics</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit(onSubmit)} className="grid gap-4 sm:grid-cols-2">
            <div className="space-y-2">
              <Label htmlFor="first_name">First name</Label>
              <Input id="first_name" {...register("first_name")} />
              {errors.first_name && (
                <p className="text-xs text-destructive">{errors.first_name.message}</p>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="last_name">Last name</Label>
              <Input id="last_name" {...register("last_name")} />
              {errors.last_name && (
                <p className="text-xs text-destructive">{errors.last_name.message}</p>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="date_of_birth">Date of birth</Label>
              <Input id="date_of_birth" type="date" {...register("date_of_birth")} />
              {errors.date_of_birth && (
                <p className="text-xs text-destructive">{errors.date_of_birth.message}</p>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="gender">Gender</Label>
              <Controller
                control={control}
                name="gender"
                render={({ field }) => (
                  <Select value={field.value} onValueChange={field.onChange}>
                    <SelectTrigger id="gender" className="w-full">
                      <SelectValue placeholder="Select gender" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="female">Female</SelectItem>
                      <SelectItem value="male">Male</SelectItem>
                      <SelectItem value="other">Other</SelectItem>
                    </SelectContent>
                  </Select>
                )}
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="phone">Phone</Label>
              <Input id="phone" placeholder="+223 …" {...register("phone")} />
            </div>

            <div className="space-y-2">
              <Label htmlFor="region">Region</Label>
              <Input id="region" placeholder="Bamako, Sikasso, …" {...register("region")} />
            </div>

            <div className="space-y-2 sm:col-span-2">
              <Label htmlFor="address">Address</Label>
              <Input id="address" {...register("address")} />
            </div>

            <div className="space-y-2 sm:col-span-2">
              <Label htmlFor="insurance_category">Payment category</Label>
              <Controller
                control={control}
                name="insurance_category"
                render={({ field }) => (
                  <Select value={field.value} onValueChange={field.onChange}>
                    <SelectTrigger id="insurance_category" className="w-full">
                      <SelectValue placeholder="Select payment category" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="cash">Cash</SelectItem>
                      <SelectItem value="insurance">Insurance</SelectItem>
                      <SelectItem value="government">Government</SelectItem>
                      <SelectItem value="charity">Charity</SelectItem>
                    </SelectContent>
                  </Select>
                )}
              />
            </div>

            <div className="flex justify-end gap-2 sm:col-span-2">
              <Button
                type="button"
                variant="outline"
                onClick={() => router.push("/patients")}
              >
                Cancel
              </Button>
              <Button
                type="submit"
                disabled={isSubmitting}
                className="transition-transform duration-200 hover:scale-[1.03] active:scale-[0.98]"
              >
                {isSubmitting ? "Registering…" : "Register Patient"}
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>

      <AlertDialog open={duplicates !== null} onOpenChange={(open) => !open && setDuplicates(null)}>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>Possible duplicate patient</AlertDialogTitle>
            <AlertDialogDescription>
              A patient with the same name and date of birth already exists.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <div className="space-y-2 text-sm">
            <ul className="list-disc pl-5">
              {duplicates?.map((candidate) => (
                <li key={candidate.id} className="font-mono text-xs">
                  {candidate.patient_number} — {candidate.first_name} {candidate.last_name}
                </li>
              ))}
            </ul>
            <p>Register this patient as a new, separate record anyway?</p>
          </div>
          <AlertDialogFooter>
            <AlertDialogCancel onClick={() => setDuplicates(null)}>Cancel</AlertDialogCancel>
            <AlertDialogAction
              onClick={() => {
                if (pendingValues) submit(pendingValues, true);
                setDuplicates(null);
              }}
            >
              Register anyway
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
    </PageTransition>
  );
}
