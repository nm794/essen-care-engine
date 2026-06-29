export type Role = 'scheduler' | 'clinical';
export type TaskType = 'scheduling' | 'referral';

export interface Need {
  program_id: string;
  program_name: string;
  risk_tier: string;
  need_type: string;
  specialty: string;
  cadence_days: number;
  priority: string;
  reason: string;
}

export interface Enrollment {
  program_id: string;
  program_name: string;
  risk_tier: string;
  needs: Need[];
}

export interface Task {
  id: string;
  patient_id: string;
  patient_name: string;
  task_type: TaskType;
  assigned_role: Role;
  program_id: string;
  program_name: string;
  risk_tier: string;
  need_type: string;
  specialty: string;
  priority: string;
  due_date: string | null;
  reason: string;
}

export interface Patient {
  patient_id: string;
  name: string;
  age: number;
  gender: string;
  phone: string;
  language: string;
  enrollments: Enrollment[];
  tasks: Task[];
}

export interface Summary {
  patients: number;
  enrollments: number;
  tasks: number;
  scheduling_tasks: number;
  referral_tasks: number;
  specialties: string[];
  programs: string[];
}
