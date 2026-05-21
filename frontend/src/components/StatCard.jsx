export default function StatCard({ title, value }) {
  return (
    <div className="stat-card">
      <p>{title}</p>
      <h2>{value ?? 0}</h2>
    </div>
  );
}