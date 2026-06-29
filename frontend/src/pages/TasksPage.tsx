import type { Task } from '../types';

export function TasksPage({ tasks }: { tasks: Task[] }) {
  return (
    <section className="panel">
      <h2>Worklist <span>{tasks.length}</span></h2>
      <table>
        <thead><tr><th>Patient</th><th>Task</th><th>Program</th><th>Specialty</th><th>Priority</th><th>Due</th><th>Reason</th></tr></thead>
        <tbody>
          {tasks.map((t) => <tr key={t.id}>
            <td><strong>{t.patient_name}</strong><br/><small>{t.patient_id}</small></td>
            <td><span className={`badge ${t.task_type}`}>{t.task_type}</span></td>
            <td>{t.program_name}<br/><small>{t.risk_tier}</small></td>
            <td>{t.specialty}</td>
            <td><span className={`priority ${t.priority}`}>{t.priority}</span></td>
            <td>{t.due_date ?? '—'}</td>
            <td>{t.reason}</td>
          </tr>)}
        </tbody>
      </table>
      {tasks.length === 0 && <p className="empty">No tasks match the current filters.</p>}
    </section>
  );
}
