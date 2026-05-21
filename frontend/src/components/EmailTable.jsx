import Badge from "./Badge";

export default function EmailTable({ emails, onDryRun }) {
  return (
    <div className="card">
      <div className="section-header">
        <h2>Mission Control Inbox</h2>
        <p>All ingested emails with category, urgency, sentiment, and status.</p>
      </div>

      <div className="table-wrapper">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Sender</th>
              <th>Subject</th>
              <th>Category</th>
              <th>Urgency</th>
              <th>Status</th>
              <th>Sentiment</th>
              <th>Confidence</th>
              <th>Agent</th>
            </tr>
          </thead>

          <tbody>
            {emails.map((email) => (
              <tr key={email.id}>
                <td>{email.id}</td>
                <td>{email.sender}</td>
                <td className="subject-cell">{email.subject}</td>
                <td>{email.category}</td>
                <td>
                  <Badge text={email.urgency} />
                </td>
                <td>{email.status}</td>
                <td>{email.sentiment || "N/A"}</td>
                <td>{email.confidence}</td>
                <td>
                  <button onClick={() => onDryRun(email)}>
                    Dry Run
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>

        {emails.length === 0 && (
          <p className="empty-text">No emails found. Run the simulation first.</p>
        )}
      </div>
    </div>
  );
}