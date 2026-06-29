import type { Role, Summary, TaskType } from '../types';
import type { Filters as FilterState } from '../api/client';

interface Props {
  filters: FilterState;
  summary?: Summary;
  onChange: (next: FilterState) => void;
  onReload: () => void;
}

export function Filters({ filters, summary, onChange, onReload }: Props) {
  const set = (patch: Partial<FilterState>) => onChange({ ...filters, ...patch });
  return (
    <section className="panel filters">
      <div>
        <label>Role view</label>
        <select value={filters.role} onChange={(e) => set({ role: e.target.value as Role })}>
          <option value="scheduler">Scheduler: scheduling only</option>
          <option value="clinical">Clinical team: all tasks</option>
        </select>
      </div>
      <div>
        <label>Specialty / need</label>
        <select value={filters.specialty ?? ''} onChange={(e) => set({ specialty: e.target.value || undefined })}>
          <option value="">All specialties</option>
          {(summary?.specialties ?? []).map((s) => <option key={s} value={s}>{s}</option>)}
        </select>
      </div>
      <div>
        <label>Task type</label>
        <select value={filters.taskType ?? ''} onChange={(e) => set({ taskType: (e.target.value || undefined) as TaskType | undefined })}>
          <option value="">All task types</option>
          <option value="scheduling">Scheduling</option>
          <option value="referral">Referral</option>
        </select>
      </div>
      <div>
        <label>Patient search</label>
        <input placeholder="Name or patient ID" value={filters.search ?? ''} onChange={(e) => set({ search: e.target.value || undefined })} />
      </div>
      <button onClick={() => onChange({ role: filters.role })}>Clear filters</button>
      <button onClick={onReload}>Reload CSVs</button>
    </section>
  );
}
