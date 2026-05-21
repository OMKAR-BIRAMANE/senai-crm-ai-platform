export default function Badge({ text }) {
  const value = text || "Unknown";

  const className =
    value === "Critical"
      ? "badge badge-red"
      : value === "High"
      ? "badge badge-orange"
      : value === "Medium"
      ? "badge badge-yellow"
      : value === "Low"
      ? "badge badge-green"
      : value === "Spam"
      ? "badge badge-gray"
      : value === "Escalated"
      ? "badge badge-purple"
      : "badge badge-blue";

  return <span className={className}>{value}</span>;
}