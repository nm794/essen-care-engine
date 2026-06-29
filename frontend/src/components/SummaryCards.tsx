import type { Summary } from '../types';

export function SummaryCards({ summary }: { summary?: Summary }) {
  const cards = [
    ['Patients', summary?.patients ?? '—'],
    ['Program enrollments', summary?.enrollments ?? '—'],
    ['Active tasks', summary?.tasks ?? '—'],
    ['Referral reviews', summary?.referral_tasks ?? '—'],
  ];
  return <section className="summary-grid">{cards.map(([label, value]) => <div className="summary-card" key={label}><span>{label}</span><strong>{value}</strong></div>)}</section>;
}
