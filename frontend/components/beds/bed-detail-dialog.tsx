"use client";

import { useState } from "react";
import Link from "next/link";
import { useTranslations } from "next-intl";
import { toast } from "sonner";
import { ArrowRightLeft, LogOut } from "lucide-react";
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
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group";
import { useActiveAdmissionForPatient, useDischargeAdmission, useTransferAdmission } from "@/hooks/use-admissions";
import { useBeds } from "@/hooks/use-beds";
import { ApiError } from "@/lib/api";
import type { Bed } from "@/types/bed";

type View = "detail" | "transfer" | "discharge";

export function BedDetailDialog({
  bed,
  open,
  onOpenChange,
}: {
  bed: Bed | null;
  open: boolean;
  onOpenChange: (open: boolean) => void;
}) {
  const t = useTranslations("beds");
  const [view, setView] = useState<View>("detail");
  const [selectedNewBedId, setSelectedNewBedId] = useState("");
  const [dischargeNotes, setDischargeNotes] = useState("");

  const { data: activeAdmissions } = useActiveAdmissionForPatient(bed?.current_patient?.id);
  const { data: allBeds } = useBeds();
  const transferAdmission = useTransferAdmission();
  const dischargeAdmission = useDischargeAdmission();

  const admission = activeAdmissions?.items[0];
  const otherAvailableBeds = (allBeds ?? []).filter(
    (candidate) => candidate.status === "available" && candidate.id !== bed?.id,
  );

  function handleOpenChange(next: boolean) {
    if (!next) {
      setView("detail");
      setSelectedNewBedId("");
      setDischargeNotes("");
    }
    onOpenChange(next);
  }

  function handleTransfer() {
    if (!admission || !selectedNewBedId) return;
    transferAdmission.mutate(
      { admissionId: admission.id, bedId: selectedNewBedId },
      {
        onSuccess: () => {
          toast.success(t("transferredToast"));
          handleOpenChange(false);
        },
        onError: (err) => {
          toast.error(err instanceof ApiError ? err.message : t("transferFailed"));
        },
      },
    );
  }

  function handleDischarge() {
    if (!admission) return;
    dischargeAdmission.mutate(
      { admissionId: admission.id, dischargeNotes: dischargeNotes.trim() || undefined },
      {
        onSuccess: () => {
          toast.success(t("dischargedToast"));
          handleOpenChange(false);
        },
        onError: (err) => {
          toast.error(err instanceof ApiError ? err.message : t("dischargeFailed"));
        },
      },
    );
  }

  if (!bed?.current_patient) return null;
  const patient = bed.current_patient;

  return (
    <Dialog open={open} onOpenChange={handleOpenChange}>
      <DialogContent>
        {view === "detail" && (
          <>
            <DialogHeader>
              <DialogTitle>
                <Link href={`/patients/${patient.id}`} className="hover:underline">
                  {patient.first_name} {patient.last_name}
                </Link>
              </DialogTitle>
              <DialogDescription dir="ltr" className="text-left">
                {patient.patient_number} · {t("bedLabel", { bed: bed.bed_number, room: bed.room_number })}
              </DialogDescription>
            </DialogHeader>

            {admission && (
              <div className="space-y-2 text-sm">
                <p>
                  <span className="text-muted-foreground">{t("reason")}: </span>
                  {admission.reason}
                </p>
                <p>
                  <span className="text-muted-foreground">{t("admittedAt")}: </span>
                  {new Date(admission.admitted_at).toLocaleString()}
                </p>
              </div>
            )}

            <DialogFooter className="sm:justify-start">
              <Button variant="outline" onClick={() => setView("transfer")} disabled={!admission}>
                <ArrowRightLeft className="h-4 w-4" />
                {t("transfer")}
              </Button>
              <Button variant="outline" onClick={() => setView("discharge")} disabled={!admission}>
                <LogOut className="h-4 w-4" />
                {t("discharge")}
              </Button>
            </DialogFooter>
          </>
        )}

        {view === "transfer" && (
          <>
            <DialogHeader>
              <DialogTitle>{t("transferTitle")}</DialogTitle>
              <DialogDescription>{t("transferDescription")}</DialogDescription>
            </DialogHeader>

            <RadioGroup value={selectedNewBedId} onValueChange={setSelectedNewBedId}>
              <div className="max-h-64 space-y-1 overflow-y-auto">
                {otherAvailableBeds.length === 0 && (
                  <p className="text-sm text-muted-foreground">{t("noAvailableBeds")}</p>
                )}
                {otherAvailableBeds.map((candidate) => (
                  <label
                    key={candidate.id}
                    className="flex cursor-pointer items-center gap-2 rounded-md border p-2 text-sm hover:bg-accent/40"
                  >
                    <RadioGroupItem value={candidate.id} />
                    <span className="font-mono text-xs">{candidate.bed_number}</span>
                    <span className="text-muted-foreground">
                      {candidate.department_name} · {candidate.room_number}
                    </span>
                  </label>
                ))}
              </div>
            </RadioGroup>

            <DialogFooter>
              <Button variant="outline" onClick={() => setView("detail")}>
                {t("cancel")}
              </Button>
              <Button
                onClick={handleTransfer}
                disabled={!selectedNewBedId || transferAdmission.isPending}
              >
                {transferAdmission.isPending ? t("transferring") : t("confirmTransfer")}
              </Button>
            </DialogFooter>
          </>
        )}

        {view === "discharge" && (
          <>
            <DialogHeader>
              <DialogTitle>{t("dischargeTitle")}</DialogTitle>
              <DialogDescription>
                {t("dischargeDescription", { name: `${patient.first_name} ${patient.last_name}` })}
              </DialogDescription>
            </DialogHeader>

            <div className="space-y-2">
              <Label htmlFor="discharge-notes">{t("dischargeNotes")}</Label>
              <Textarea
                id="discharge-notes"
                rows={3}
                value={dischargeNotes}
                onChange={(event) => setDischargeNotes(event.target.value)}
                placeholder={t("dischargeNotesPlaceholder")}
              />
            </div>

            <DialogFooter>
              <Button variant="outline" onClick={() => setView("detail")}>
                {t("cancel")}
              </Button>
              <Button onClick={handleDischarge} disabled={dischargeAdmission.isPending}>
                {dischargeAdmission.isPending ? t("discharging") : t("confirmDischarge")}
              </Button>
            </DialogFooter>
          </>
        )}
      </DialogContent>
    </Dialog>
  );
}
