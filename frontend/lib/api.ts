const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) throw new Error(`API error ${res.status}: ${await res.text()}`);
  return res.json();
}

export const api = {
  // Robôs
  robots: {
    list: () => request<Robot[]>("/api/robots/"),
    get: (id: string) => request<Robot>(`/api/robots/${id}`),
    create: (data: Partial<Robot>) => request<Robot>("/api/robots/", { method: "POST", body: JSON.stringify(data) }),
    update: (id: string, data: Partial<Robot>) => request<Robot>(`/api/robots/${id}`, { method: "PATCH", body: JSON.stringify(data) }),
    delete: (id: string) => request(`/api/robots/${id}`, { method: "DELETE" }),
    run: (id: string, params?: Record<string, unknown>) => request(`/api/robots/${id}/run`, { method: "POST", body: JSON.stringify(params || {}) }),
  },

  // Execuções
  executions: {
    list: (robotId?: string) => request<Execution[]>(`/api/executions/${robotId ? `?robot_id=${robotId}` : ""}`),
    get: (id: string) => request<Execution>(`/api/executions/${id}`),
    logs: (id: string) => request(`/api/executions/${id}/logs`),
  },

  // Agendamentos
  schedules: {
    list: () => request<Schedule[]>("/api/schedules/"),
    create: (data: Partial<Schedule>) => request<Schedule>("/api/schedules/", { method: "POST", body: JSON.stringify(data) }),
    toggle: (id: string) => request(`/api/schedules/${id}/toggle`, { method: "PATCH" }),
    delete: (id: string) => request(`/api/schedules/${id}`, { method: "DELETE" }),
  },

  // Webhooks
  webhooks: {
    list: () => request("/api/webhooks/"),
    create: (data: Record<string, unknown>) => request("/api/webhooks/", { method: "POST", body: JSON.stringify(data) }),
  },

  // Bibliotecas
  libraries: {
    list: () => request("/api/libraries/"),
  },
};

// Tipos
export interface Robot {
  id: string;
  name: string;
  description?: string;
  category: string;
  avatar: string;
  personality?: string;
  status: "idle" | "running" | "success" | "error" | "scheduled" | "disabled";
  libraries: string[];
  total_executions: number;
  successful_executions: number;
  failed_executions: number;
  script?: string;
  created_at: string;
  updated_at: string;
}

export interface Execution {
  id: string;
  robot_id: string;
  status: string;
  params: Record<string, unknown>;
  result?: Record<string, unknown>;
  error_message?: string;
  started_at: string;
  finished_at?: string;
  duration_seconds?: number;
}

export interface Schedule {
  id: string;
  robot_id: string;
  name: string;
  cron_expression: string;
  is_active: boolean;
  params: Record<string, unknown>;
  created_at: string;
}
