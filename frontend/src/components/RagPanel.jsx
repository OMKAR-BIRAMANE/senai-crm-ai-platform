export default function RagPanel({ chunks }) {
  return (
    <div className="rag-panel">
      <h3>RAG Context Retrieved</h3>

      {chunks.length === 0 && <p>No RAG chunks retrieved.</p>}

      {chunks.map((chunk, index) => (
        <div className="rag-chunk" key={index}>
          <h4>{chunk.source_doc}</h4>
          <p>{chunk.chunk_text}</p>
          <small>Distance score: {chunk.distance}</small>
        </div>
      ))}
    </div>
  );
}