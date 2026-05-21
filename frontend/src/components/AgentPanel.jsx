import RagPanel from "./RagPanel";

export default function AgentPanel({ selectedEmail, agentTrace }) {
  if (!selectedEmail || !agentTrace) {
    return (
      <div className="card">
        <h2>Thread Workspace</h2>
        <p>Select an email and click Dry Run to view the agent reasoning trace.</p>
      </div>
    );
  }

  return (
    <div className="card">
      <div className="section-header">
        <h2>Thread Workspace</h2>
        <p>Agent decision, reasoning trace, and retrieved RAG context.</p>
      </div>

      <div className="email-detail">
        <h3>{selectedEmail.subject}</h3>
        <p>
          <b>Sender:</b> {selectedEmail.sender}
        </p>
        <p>
          <b>Category:</b> {selectedEmail.category}
        </p>
        <p>
          <b>Urgency:</b> {selectedEmail.urgency}
        </p>
        <p>
          <b>Status:</b> {selectedEmail.status}
        </p>
      </div>

      <div className="decision-box">
        <h3>Agent Final Decision</h3>
        <p>
          <b>Action:</b> {agentTrace.final_action}
        </p>
        <p>
          <b>Priority:</b> {agentTrace.priority}
        </p>

        {agentTrace.proposed_reply && (
          <div className="reply-box">
            <b>Proposed Reply:</b>
            <p>{agentTrace.proposed_reply}</p>
          </div>
        )}
      </div>

      <h3>Agent Reasoning Trace</h3>

      {agentTrace.reasoning_trace?.map((step, index) => (
        <div className="trace-step" key={index}>
          <p>
            <b>Thought:</b> {step.thought}
          </p>
          <p>
            <b>Action:</b> {step.action}
          </p>
          <p>
            <b>Observation:</b> {step.observation}
          </p>
          <p>
            <b>Next:</b> {step.next}
          </p>
        </div>
      ))}

      <RagPanel chunks={agentTrace.rag_context || []} />
    </div>
  );
}