"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Image from "next/image";
import { motion } from "framer-motion";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useTranslations } from "next-intl";
import { HeartPulse } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { DemoBanner } from "@/components/layout/demo-banner";
import { LanguageSwitcher } from "@/components/layout/language-switcher";
import { api, ApiError } from "@/lib/api";

type LoginFormValues = { email: string; password: string };

export default function LoginPage() {
  const router = useRouter();
  const t = useTranslations("auth");
  const [serverError, setServerError] = useState<string | null>(null);

  const loginSchema = z.object({
    email: z.string().email(t("emailInvalid")),
    password: z.string().min(1, t("passwordRequired")),
  });

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<LoginFormValues>({ resolver: zodResolver(loginSchema) });

  async function onSubmit(values: LoginFormValues) {
    setServerError(null);
    try {
      await api.post("/auth/login", values);
      router.replace("/dashboard");
      router.refresh();
    } catch (err) {
      setServerError(err instanceof ApiError ? err.message : t("genericError"));
    }
  }

  return (
    <div className="flex min-h-screen flex-col">
      <DemoBanner />
      <div className="flex justify-end px-4 py-2">
        <LanguageSwitcher />
      </div>
      <div className="grid flex-1 md:grid-cols-2">
        <div className="flex items-center justify-center px-4 py-12">
          <motion.div
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.4, ease: [0.22, 1, 0.36, 1] }}
            className="w-full max-w-sm space-y-6"
          >
            <div className="flex flex-col items-center gap-2 text-center">
              <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-primary/10">
                <HeartPulse className="h-8 w-8 text-primary" />
              </div>
              <h1 className="text-display text-xl">{t("title")}</h1>
              <p className="text-sm text-muted-foreground">{t("subtitle")}</p>
            </div>

            <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="email">{t("email")}</Label>
                <Input
                  id="email"
                  type="email"
                  autoComplete="username"
                  placeholder="you@pointg-hospital.ml"
                  className="transition-shadow focus-visible:shadow-glow-primary"
                  {...register("email")}
                />
                {errors.email && (
                  <p className="text-xs text-destructive">{errors.email.message}</p>
                )}
              </div>

              <div className="space-y-2">
                <Label htmlFor="password">{t("password")}</Label>
                <Input
                  id="password"
                  type="password"
                  autoComplete="current-password"
                  className="transition-shadow focus-visible:shadow-glow-primary"
                  {...register("password")}
                />
                {errors.password && (
                  <p className="text-xs text-destructive">
                    {errors.password.message}
                  </p>
                )}
              </div>

              {serverError && (
                <p className="text-sm text-destructive">{serverError}</p>
              )}

              <Button
                type="submit"
                className="w-full transition-transform duration-200 hover:scale-[1.02] active:scale-[0.98]"
                disabled={isSubmitting}
              >
                {isSubmitting ? t("signingIn") : t("signIn")}
              </Button>
            </form>
          </motion.div>
        </div>

        <div className="relative hidden overflow-hidden bg-sidebar md:block">
          <div className="absolute inset-0 bg-dot-grid text-sidebar-foreground/[0.04]" />
          <Image
            src="/brand/baobab-community.png"
            alt="Illustration of a baobab tree with a community gathered underneath"
            fill
            priority
            sizes="50vw"
            className="object-cover object-center opacity-90 mix-blend-luminosity"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-sidebar via-sidebar/40 to-sidebar/10" />
          <div className="absolute inset-x-0 bottom-0 p-10">
            <p className="text-display text-2xl text-sidebar-foreground">
              {t("heroTitle")}
            </p>
            <p className="mt-2 max-w-sm text-sm text-sidebar-foreground/60">
              {t("heroSubtitle")}
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
