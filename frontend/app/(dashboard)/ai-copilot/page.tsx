"use client";

import { useQuery } from "@tanstack/react-query";
import { useTranslations } from "next-intl";
import { AlertTriangle, Info, ShieldAlert, Sparkles } from "lucide-react";
import { api } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { PageTransition } from "@/components/motion/page-transition";
import { StaggerContainer, StaggerItem } from "@/components/motion/stagger";
import { cn } from "@/lib/utils";
import type { AIInsightsResponse } from "@/types/ai";

const SEVERITY_STYLES: Record<string, string> = {
  info: "border-primary/30 bg-primary/5",
  warning: "border-warning/30 bg-warning/5",
  critical: "border-destructive/30 bg-destructive/5",
};

const SEVERITY_ICON: Record<string, typeof Info> = {
  info: Info,
  warning: AlertTriangle,
  critical: ShieldAlert,
};

export default function AiCopilotPage() {
  const t = useTranslations("aiCopilot");
  const { data, isLoading, isError } = useQuery<AIInsightsResponse>({
    queryKey: ["ai-insights"],
    queryFn: () => api.get<AIInsightsResponse>("/ai/insights"),
    refetchInterval: 60_000,
  });

  return (
    <PageTransition>
      <div className="flex flex-col gap-6">
        <div className="flex items-center gap-3">
          <div className="rounded-full bg-primary/10 p-2 text-primary">
            <Sparkles className="h-5 w-5" />
          </div>
          <div>
            <h1 className="text-display text-xl">{t("title")}</h1>
            <p className="text-sm text-muted-foreground">{t("subtitle")}</p>
          </div>
        </div>

        <div className="rounded-md border border-primary/20 bg-primary/5 p-3 text-xs text-muted-foreground">
          {t("disclaimer")}
        </div>

        {isError && (
          <div className="rounded-md border border-destructive/30 bg-destructive/10 p-4 text-sm text-destructive">
            {t("loadError")}
          </div>
        )}

        {isLoading && (
          <div className="grid gap-3 sm:grid-cols-2">
            {Array.from({ length: 4 }).map((_, i) => (
              <Skeleton key={i} className="h-24 w-full" />
            ))}
          </div>
        )}

        {!isLoading && data && (
          <StaggerContainer className="grid gap-3 sm:grid-cols-2">
            {data.insights.map((insight) => {
              const Icon = SEVERITY_ICON[insight.severity] ?? Info;
              return (
                <StaggerItem key={insight.id}>
                  <Card className={cn("h-full shadow-soft", SEVERITY_STYLES[insight.severity])}>
                    <CardHeader className="flex flex-row items-start gap-2 space-y-0">
                      <Icon className="mt-0.5 h-4 w-4 shrink-0" />
                      <CardTitle className="text-sm font-semibold leading-snug">{insight.title}</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <p className="text-sm text-muted-foreground">{insight.detail}</p>
                    </CardContent>
                  </Card>
                </StaggerItem>
              );
            })}
          </StaggerContainer>
        )}
      </div>
    </PageTransition>
  );
}
