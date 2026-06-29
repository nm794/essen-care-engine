import type { Patient, Role, Summary, Task, TaskType } from '../types';

const DEFAULT_API_BASE = `${window.location.protocol}//${window.location.hostname}:8000/api`;
const API_BASE = (import.meta.env.VITE_API_BASE ?? DEFAULT_API_BASE).replace(/\/$/, '');

export interface Filters {
  role: Role;
  specialty?: string;
  taskType?: TaskType;
  search?: string;
}

function params(filters: Filters, options: { includeSearch?: boolean } = {}): URLSearchParams {
  const p = new URLSearchParams();
  p.set('role', filters.role);
  if (filters.specialty) p.set('specialty', filters.specialty);
  if (filters.taskType) p.set('task_type', filters.taskType);
  if (options.includeSearch && filters.search) p.set('search', filters.search);
  return p;
}

async function getJson<T>(url: string, init?: RequestInit): Promise<T> {
  try {
    const response = await fetch(url, init);
    if (!response.ok) throw new Error(`${response.status}: ${response.statusText}`);
    return response.json();
  } catch (err) {
    const message = err instanceof Error ? err.message : 'Unknown error';
    throw new Error(`Failed to fetch ${url}: ${message}`);
  }
}

export const api = {
  summary: () => getJson<Summary>(`${API_BASE}/summary`),
  tasks: (filters: Filters) => getJson<Task[]>(`${API_BASE}/tasks?${params(filters, { includeSearch: true })}`),
  patients: (filters: Filters) => getJson<Patient[]>(`${API_BASE}/patients?${params(filters, { includeSearch: true })}`),
  reload: async () => {
    return getJson<Summary>(`${API_BASE}/reload`, { method: 'POST' });
  },
};
