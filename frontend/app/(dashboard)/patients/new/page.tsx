"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Controller, useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { toast } from "sonner";
import { useTranslations } from "next-intl";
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

type FormValues = {
  first_name: string;
  last_name: string;
  date_of_birth: string;
  gender: "male" | "female" | "other";
  phone?: string;
  region?: string;
  address?: string;
  insurance_category: "cash" | "insurance" | "government" | "charity";
};

export default function NewPatientPage() {
  const router = useRouter();
  const t = useTranslations("patientForm");
  const createPatient = useCreatePatient();
  const [duplicates, setDuplicates] = useState<DuplicateCandidate[] | null>(null);
  const [pendingValues, setPendingValues] = useState<PatientFormValues | null>(null);

  const genderLabel: Record<string, string> = {
    female: t("genderFemale"),
    male: t("genderMale"),
    other: t("genderOther"),
  };
  const paymentLabel: Record<string, string> = {
    cash: t("cash"),
    insurance: t("insurance"),
    government: t("government"),
    charity: t("charity"),
  };

  const patientSchema = z.object({
    first_name: z.string().min(1, t("firstNameRequired")).max(150),
    last_name: z.string().min(1, t("lastNameRequired")).max(150),
    date_of_birth: z.string().min(1, t("dobRequired")),
    gender: z.enum(["male", "female", "other"]),
    phone: z.string().max(30).optional().or(z.literal("")),
    region: z.string().max(100).optional().or(z.literal("")),
    address: z.string().max(500).optional().or(z.literal("")),
    insurance_category: z.enum(["cash", "insurance", "government", "charity"]),
  });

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
          toast.success(t("registeredToast", { name: `${patient.first_name} ${patient.last_name}` }));
          router.push(`/patients/${patient.id}`);
        },
        onError: (err) => {
          if (err instanceof ApiError && err.status === 409) {
            const detail = err.detail as { candidates?: DuplicateCandidate[] } | undefined;
            setDuplicates(detail?.candidates ?? []);
            setPendingValues(values);
            return;
          }
          toast.error(err instanceof ApiError ? err.message : t("registerFailed"));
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
        <h1 className="text-display text-xl">{t("title")}</h1>
        <p className="text-sm text-muted-foreground">{t("subtitle")}</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">{t("demographics")}</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit(onSubmit)} className="grid gap-4 sm:grid-cols-2">
            <div className="space-y-2">
              <Label htmlFor="first_name">{t("firstName")}</Label>
              <Input id="first_name" {...register("first_name")} />
              {errors.first_name && (
                <p className="text-xs text-destructive">{errors.first_name.message}</p>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="last_name">{t("lastName")}</Label>
              <Input id="last_name" {...register("last_name")} />
              {errors.last_name && (
                <p className="text-xs text-destructive">{errors.last_name.message}</p>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="date_of_birth">{t("dateOfBirth")}</Label>
              <Input id="date_of_birth" type="date" {...register("date_of_birth")} />
              {errors.date_of_birth && (
                <p className="text-xs text-destructive">{errors.date_of_birth.message}</p>
              )}
            </div>

            <div className="space-y-2">
              <Label htmlFor="gender">{t("gender")}</Label>
              <Controller
                control={control}
                name="gender"
                render={({ field }) => (
                  <Select value={field.value} onValueChange={field.onChange}>
                    <SelectTrigger id="gender" className="w-full">
                      <SelectValue placeholder={t("selectGender")}>
                        {(value: string | null) =>
                          value ? genderLabel[value] ?? value : t("selectGender")
                        }
                      </SelectValue>
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="female">{t("genderFemale")}</SelectItem>
                      <SelectItem value="male">{t("genderMale")}</SelectItem>
                      <SelectItem value="other">{t("genderOther")}</SelectItem>
                    </SelectContent>
                  </Select>
                )}
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="phone">{t("phone")}</Label>
              <Input id="phone" dir="ltr" placeholder="+223 …" {...register("phone")} />
            </div>

            <div className="space-y-2">
              <Label htmlFor="region">{t("region")}</Label>
              <Input id="region" placeholder={t("regionPlaceholder")} {...register("region")} />
            </div>

            <div className="space-y-2 sm:col-span-2">
              <Label htmlFor="address">{t("address")}</Label>
              <Input id="address" {...register("address")} />
            </div>

            <div className="space-y-2 sm:col-span-2">
              <Label htmlFor="insurance_category">{t("paymentCategory")}</Label>
              <Controller
                control={control}
                name="insurance_category"
                render={({ field }) => (
                  <Select value={field.value} onValueChange={field.onChange}>
                    <SelectTrigger id="insurance_category" className="w-full">
                      <SelectValue placeholder={t("selectPaymentCategory")}>
                        {(value: string | null) =>
                          value ? paymentLabel[value] ?? value : t("selectPaymentCategory")
                        }
                      </SelectValue>
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="cash">{t("cash")}</SelectItem>
                      <SelectItem value="insurance">{t("insurance")}</SelectItem>
                      <SelectItem value="government">{t("government")}</SelectItem>
                      <SelectItem value="charity">{t("charity")}</SelectItem>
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
                {t("cancel")}
              </Button>
              <Button
                type="submit"
                disabled={isSubmitting}
                className="transition-transform duration-200 hover:scale-[1.03] active:scale-[0.98]"
              >
                {isSubmitting ? t("registering") : t("register")}
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>

      <AlertDialog open={duplicates !== null} onOpenChange={(open) => !open && setDuplicates(null)}>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>{t("duplicateTitle")}</AlertDialogTitle>
            <AlertDialogDescription>{t("duplicateDescription")}</AlertDialogDescription>
          </AlertDialogHeader>
          <div className="space-y-2 text-sm">
            <ul className="list-disc pl-5">
              {duplicates?.map((candidate) => (
                <li key={candidate.id} className="font-mono text-xs">
                  {candidate.patient_number} — {candidate.first_name} {candidate.last_name}
                </li>
              ))}
            </ul>
            <p>{t("duplicateConfirm")}</p>
          </div>
          <AlertDialogFooter>
            <AlertDialogCancel onClick={() => setDuplicates(null)}>{t("cancel")}</AlertDialogCancel>
            <AlertDialogAction
              onClick={() => {
                if (pendingValues) submit(pendingValues, true);
                setDuplicates(null);
              }}
            >
              {t("registerAnyway")}
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
    </PageTransition>
  );
}
