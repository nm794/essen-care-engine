import { useEffect, useRef, useState } from 'react';
import { api, type Filters as FilterState } from './api/client';
import { Filters } from './components/Filters';
import { SummaryCards } from './components/SummaryCards';
import { PatientsPage } from './pages/PatientsPage';
import { TasksPage } from './pages/TasksPage';
import type { Patient, Summary, Task } from './types';
import './styles.css';

export default function App() {
  const [tab, setTab] = useState<'tasks' | 'patients'>('tasks');
  const [filters, setFilters] = useState<FilterState>({ role: 'scheduler' });
  const [summary, setSummary] = useState<Summary>();
  const [tasks, setTasks] = useState<Task[]>([]);
  const [patients, setPatients] = useState<Patient[]>([]);
  const [error, setError] = useState<string>();
  const [loading, setLoading] = useState(true);
  const latestRequest = useRef(0);
  const filtersRef = useRef(filters);
  filtersRef.current = filters;

  async function load() {
    const requestId = ++latestRequest.current;
    const activeFilters = filtersRef.current;
    setLoading(true);
    setError(undefined);
    try {
      const [nextSummary, nextTasks, nextPatients] = await Promise.all([api.summary(), api.tasks(activeFilters), api.patients(activeFilters)]);
      if (requestId !== latestRequest.current) return;
      setSummary(nextSummary);
      setTasks(nextTasks);
      setPatients(nextPatients);
    } catch (err) {
      if (requestId !== latestRequest.current) return;
      setError(err instanceof Error ? err.message : 'Unable to load data');
    } finally {
      if (requestId === latestRequest.current) setLoading(false);
    }
  }

  useEffect(() => { load(); }, [filters.role, filters.specialty, filters.taskType, filters.search]);

  async function reloadCsvs() {
    try {
      setLoading(true);
      setError(undefined);
      await api.reload();
      await load();
    } catch (err) {
      setLoading(false);
      setError(err instanceof Error ? err.message : 'Unable to reload CSV data');
    }
  }

  return (
    <main>
      <header className="hero">
        <div>
          <p className="eyebrow">Essen Health / ecares assessment</p>
          <h1>Model of Care Worklist</h1>
          <p>Clinical rules engine for enrollment, risk stratification, care needs, and role-aware tasks.</p>
        </div>
      </header>
      <SummaryCards summary={summary} />
      <Filters filters={filters} summary={summary} onChange={setFilters} onReload={reloadCsvs} />
      {loading && <div className="loading" role="status">Loading worklist…</div>}
      {error && <div className="error">{error}</div>}
      <nav className="tabs"><button className={tab === 'tasks' ? 'active' : ''} onClick={() => setTab('tasks')}>Worklist ({tasks.length})</button><button className={tab === 'patients' ? 'active' : ''} onClick={() => setTab('patients')}>Patients ({patients.length})</button></nav>
      {tab === 'tasks' ? <TasksPage tasks={tasks} /> : <PatientsPage patients={patients} specialty={filters.specialty} />}
    </main>
  );
}
