"use client";

import { useState } from "react";
import { useTranslations } from "next-intl";
import { toast } from "sonner";
import { Check, ChevronsUpDown } from "lucide-react";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import {
  Command,
  CommandEmpty,
  CommandGroup,
  CommandInput,
  CommandItem,
  CommandList,
} from "@/components/ui/command";
import { usePatients } from "@/hooks/use-patients";
import { useCreateAdmission } from "@/hooks/use-admissions";
import { ApiError } from "@/lib/api";
import { cn } from "@/lib/utils";
import type { Bed } from "@/types/bed";
import type { PatientListItem } from "@/types/patient";

export function AdmitPatientDialog({
  bed,
  open,
  onOpenChange,
}: {
  bed: Bed | null;
  open: boolean;
  onOpenChange: (open: boolean) => void;
}) {
  const t = useTranslations("beds");
  const [patientPickerOpen, setPatientPickerOpen] = useState(false);
  const [selectedPatient, setSelectedPatient] = useState<PatientListItem | null>(null);
  const [patientQuery, setPatientQuery] = useState("");
  const [reason, setReason] = useState("");

  const { data } = usePatients({ search: patientQuery || undefined, page: 1, pageSize: 20 });
  const createAdmission = useCreateAdmission();

  function reset() {
    setSelectedPatient(null);
    setPatientQuery("");
    setReason("");
  }

  function handleOpenChange(next: boolean) {
    if (!next) reset();
    onOpenChange(next);
  }

  function handleSubmit() {
    if (!bed || !selectedPatient || !reason.trim()) return;
    createAdmission.mutate(
      { patient_id: selectedPatient.id, bed_id: bed.id, reason: reason.trim() },
      {
        onSuccess: () => {
          toast.success(
            t("admittedToast", {
              name: `${selectedPatient.first_name} ${selectedPatient.last_name}`,
              bed: bed.bed_number,
            }),
          );
          handleOpenChange(false);
        },
        onError: (err) => {
          toast.error(err instanceof ApiError ? err.message : t("admitFailed"));
        },
      },
    );
  }

  return (
    <Dialog open={open} onOpenChange={handleOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>{t("admitTitle", { bed: bed?.bed_number ?? "" })}</DialogTitle>
          <DialogDescription>{t("admitDescription")}</DialogDescription>
        </DialogHeader>

        <div className="space-y-4">
          <div className="space-y-2">
            <Label>{t("selectPatient")}</Label>
            <Popover open={patientPickerOpen} onOpenChange={setPatientPickerOpen}>
              <PopoverTrigger
                render={
                  <Button
                    variant="outline"
                    className="w-full justify-between font-normal"
                  />
                }
              >
                <span className="truncate">
                  {selectedPatient
                    ? `${selectedPatient.first_name} ${selectedPatient.last_name} (${selectedPatient.patient_number})`
                    : t("searchPatientPlaceholder")}
                </span>
                <ChevronsUpDown className="h-4 w-4 shrink-0 opacity-50" />
              </PopoverTrigger>
              <PopoverContent className="w-(--anchor-width) p-0" align="start">
                <Command shouldFilter={false}>
                  <CommandInput
                    placeholder={t("searchPatientPlaceholder")}
                    value={patientQuery}
                    onValueChange={setPatientQuery}
                  />
                  <CommandList>
                    <CommandEmpty>{t("noPatientsFound")}</CommandEmpty>
                    <CommandGroup>
                      {data?.items.map((patient) => (
                        <CommandItem
                          key={patient.id}
                          value={patient.id}
                          onSelect={() => {
                            setSelectedPatient(patient);
                            setPatientPickerOpen(false);
                          }}
                        >
                          <Check
                            className={cn(
                              "h-4 w-4",
                              selectedPatient?.id === patient.id ? "opacity-100" : "opacity-0",
                            )}
                          />
                          <span>
                            {patient.first_name} {patient.last_name}
                          </span>
                          <span className="ml-auto font-mono text-xs text-muted-foreground">
                            {patient.patient_number}
                          </span>
                        </CommandItem>
                      ))}
                    </CommandGroup>
                  </CommandList>
                </Command>
              </PopoverContent>
            </Popover>
          </div>

          <div className="space-y-2">
            <Label htmlFor="admission-reason">{t("reason")}</Label>
            <Textarea
              id="admission-reason"
              value={reason}
              onChange={(event) => setReason(event.target.value)}
              placeholder={t("reasonPlaceholder")}
              rows={3}
            />
          </div>
        </div>

        <DialogFooter>
          <Button variant="outline" onClick={() => handleOpenChange(false)}>
            {t("cancel")}
          </Button>
          <Button
            onClick={handleSubmit}
            disabled={!selectedPatient || !reason.trim() || createAdmission.isPending}
          >
            {createAdmission.isPending ? t("admitting") : t("admit")}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
