export interface AIInsight {
  id: string;
  severity: "info" | "warning" | "critical";
  title: string;
  detail: string;
}

export interface AIInsightsResponse {
  insights: AIInsight[];
  generated_at: string;
}
