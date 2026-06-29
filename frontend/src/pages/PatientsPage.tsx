import type { Patient } from '../types';

export function PatientsPage({ patients, specialty }: { patients: Patient[]; specialty?: string }) {
  return (
    <section className="panel">
      <h2>Patients <span>{patients.length}</span></h2>
      <table>
        <thead><tr><th>Patient</th><th>Demographics</th><th>Programs</th><th>Clinical needs</th><th>Visible tasks</th></tr></thead>
        <tbody>
          {patients.map((p) => <tr key={p.patient_id}>
            <td><strong>{p.name}</strong><br/><small>{p.patient_id}</small></td>
            <td>{p.age} yrs · {p.gender}<br/><small>{p.language} · {p.phone}</small></td>
            <td>{p.enrollments.map((e) => <div key={e.program_id}>{e.program_name}: <strong>{e.risk_tier}</strong></div>)}</td>
            <td>{p.enrollments.flatMap((e) => e.needs).filter((need) => !specialty || need.specialty === specialty).map((need) => <div key={`${need.program_id}-${need.need_type}-${need.specialty}`}>{need.specialty} <small>every {need.cadence_days} days</small></div>)}</td>
            <td>{p.tasks.length ? p.tasks.map((t) => <div key={t.id}>{t.specialty} · <span className={`badge ${t.task_type}`}>{t.task_type}</span></div>) : <small>No visible tasks</small>}</td>
          </tr>)}
        </tbody>
      </table>
    </section>
  );
}
