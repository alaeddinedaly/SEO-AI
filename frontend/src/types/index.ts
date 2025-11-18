export interface AuthUser {
  email: string;
}

export interface TrafficPoint {
  date: string;
  users: number;
  sessions: number;
  pageviews: number;
  bounce_rate: number;
  avg_session_duration: number;
}

export interface MetricCard {
  label: string;
  value: number | string;
  delta: number;
  trend: "up" | "down" | "flat";
}

export interface KeywordRow {
  query: string;
  clicks: number;
  impressions: number;
  ctr: number;
  position: number;
}

export interface Recommendation {
  id?: number;
  title: string;
  description: string;
  priority: "high" | "medium" | "low";
  category: "content" | "technical" | "keywords" | "links";
  estimated_impact: string;
}

export interface AuthContextValue {
  user: AuthUser | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
}

