"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";

export interface Paginated<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
}

export function usePaginatedResource<T>(
  queryKey: string,
  endpoint: string,
  params: Record<string, string | number | undefined>,
) {
  const search = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined && value !== "") search.set(key, String(value));
  }

  return useQuery<Paginated<T>>({
    queryKey: [queryKey, params],
    queryFn: () => api.get<Paginated<T>>(`${endpoint}?${search.toString()}`),
    placeholderData: (previous) => previous,
  });
}
