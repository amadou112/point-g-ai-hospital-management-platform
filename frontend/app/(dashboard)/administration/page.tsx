"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { useTranslations } from "next-intl";
import { api, ApiError } from "@/lib/api";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { StatusBadge } from "@/components/shared/status-badge";
import { PageTransition } from "@/components/motion/page-transition";
import { usePaginatedResource } from "@/hooks/use-paginated-resource";
import type { AdminUser, AdminRole, AuditLogEntry } from "@/types/admin";

function AccessDenied({ message }: { message: string }) {
  return (
    <div className="rounded-md border border-destructive/30 bg-destructive/10 p-4 text-sm text-destructive">
      {message}
    </div>
  );
}

export default function AdministrationPage() {
  const [tab, setTab] = useState("users");
  const t = useTranslations("administration");
  const tc = useTranslations("common");

  const usersQuery = usePaginatedResource<AdminUser>("admin-users", "/admin/users", {
    page: 1,
    page_size: 50,
  });
  const rolesQuery = useQuery<AdminRole[]>({
    queryKey: ["admin-roles"],
    queryFn: () => api.get<AdminRole[]>("/admin/roles"),
  });
  const auditQuery = usePaginatedResource<AuditLogEntry>("audit-log", "/admin/audit-log", {
    page: 1,
    page_size: 50,
  });

  const forbidden =
    (usersQuery.error instanceof ApiError && usersQuery.error.status === 403) ||
    (rolesQuery.error instanceof ApiError && rolesQuery.error.status === 403);

  return (
    <PageTransition>
      <div className="flex flex-col gap-6">
        <div>
          <h1 className="text-display text-xl">{t("title")}</h1>
          <p className="text-sm text-muted-foreground">{t("subtitle")}</p>
        </div>

        {forbidden ? (
          <AccessDenied message={t("accessDenied")} />
        ) : (
          <Tabs value={tab} onValueChange={(value) => setTab(String(value))}>
            <TabsList>
              <TabsTrigger value="users">{t("tabUsers")}</TabsTrigger>
              <TabsTrigger value="roles">{t("tabRoles")}</TabsTrigger>
              <TabsTrigger value="auditLog">{t("tabAuditLog")}</TabsTrigger>
            </TabsList>

            <TabsContent value="users" className="mt-4">
              <div className="rounded-lg border">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>{t("columnName")}</TableHead>
                      <TableHead>{t("columnEmail")}</TableHead>
                      <TableHead>{t("columnRole")}</TableHead>
                      <TableHead>{tc("status")}</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {usersQuery.isLoading &&
                      Array.from({ length: 5 }).map((_, i) => (
                        <TableRow key={i}>
                          {Array.from({ length: 4 }).map((__, j) => (
                            <TableCell key={j}>
                              <Skeleton className="h-4 w-full max-w-32" />
                            </TableCell>
                          ))}
                        </TableRow>
                      ))}
                    {!usersQuery.isLoading &&
                      usersQuery.data?.items.map((user) => (
                        <TableRow key={user.id} className="transition-colors hover:bg-accent/40">
                          <TableCell className="font-medium">{user.full_name}</TableCell>
                          <TableCell className="text-sm" dir="ltr">{user.email}</TableCell>
                          <TableCell className="text-sm">{user.role_name}</TableCell>
                          <TableCell>
                            <StatusBadge tone={user.is_active ? "success" : "neutral"}>
                              {user.is_active ? t("statusActiveUser") : t("statusInactiveUser")}
                            </StatusBadge>
                          </TableCell>
                        </TableRow>
                      ))}
                  </TableBody>
                </Table>
              </div>
            </TabsContent>

            <TabsContent value="roles" className="mt-4">
              <div className="rounded-lg border">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>{t("columnRoleName")}</TableHead>
                      <TableHead>{t("columnPermissions")}</TableHead>
                      <TableHead>{t("columnUserCount")}</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {rolesQuery.isLoading &&
                      Array.from({ length: 5 }).map((_, i) => (
                        <TableRow key={i}>
                          {Array.from({ length: 3 }).map((__, j) => (
                            <TableCell key={j}>
                              <Skeleton className="h-4 w-full max-w-32" />
                            </TableCell>
                          ))}
                        </TableRow>
                      ))}
                    {!rolesQuery.isLoading &&
                      rolesQuery.data?.map((role) => (
                        <TableRow key={role.id} className="transition-colors hover:bg-accent/40">
                          <TableCell className="font-medium">{role.name}</TableCell>
                          <TableCell className="max-w-md">
                            <div className="flex flex-wrap gap-1">
                              {role.permission_codes.slice(0, 6).map((code) => (
                                <Badge key={code} variant="secondary" className="font-mono text-[10px]">
                                  {code}
                                </Badge>
                              ))}
                              {role.permission_codes.length > 6 && (
                                <Badge variant="outline">+{role.permission_codes.length - 6}</Badge>
                              )}
                            </div>
                          </TableCell>
                          <TableCell className="text-sm">{role.user_count}</TableCell>
                        </TableRow>
                      ))}
                  </TableBody>
                </Table>
              </div>
            </TabsContent>

            <TabsContent value="auditLog" className="mt-4">
              <div className="rounded-lg border">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>{t("columnActor")}</TableHead>
                      <TableHead>{t("columnAction")}</TableHead>
                      <TableHead>{t("columnEntity")}</TableHead>
                      <TableHead>{t("columnWhen")}</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {auditQuery.isLoading &&
                      Array.from({ length: 5 }).map((_, i) => (
                        <TableRow key={i}>
                          {Array.from({ length: 4 }).map((__, j) => (
                            <TableCell key={j}>
                              <Skeleton className="h-4 w-full max-w-32" />
                            </TableCell>
                          ))}
                        </TableRow>
                      ))}
                    {!auditQuery.isLoading && auditQuery.data?.items.length === 0 && (
                      <TableRow>
                        <TableCell colSpan={4} className="h-24 text-center text-muted-foreground">
                          {tc("noResults")}
                        </TableCell>
                      </TableRow>
                    )}
                    {!auditQuery.isLoading &&
                      auditQuery.data?.items.map((entry) => (
                        <TableRow key={entry.id} className="transition-colors hover:bg-accent/40">
                          <TableCell className="text-sm">{entry.user_name ?? "—"}</TableCell>
                          <TableCell className="font-mono text-xs">{entry.action}</TableCell>
                          <TableCell className="text-sm">{entry.entity_type}</TableCell>
                          <TableCell className="text-sm" dir="ltr">
                            {new Date(entry.created_at).toLocaleString()}
                          </TableCell>
                        </TableRow>
                      ))}
                  </TableBody>
                </Table>
              </div>
            </TabsContent>
          </Tabs>
        )}
      </div>
    </PageTransition>
  );
}
