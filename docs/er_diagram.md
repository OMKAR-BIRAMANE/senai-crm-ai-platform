# ER Diagram

```mermaid
erDiagram
    CONTACTS ||--o{ THREADS : owns
    THREADS ||--o{ EMAILS : contains
    EMAILS ||--o{ ACTIONS : triggers
    EMAILS ||--o{ AUDIT_LOG : records

    CONTACTS {
        int id
        string email
        string name
        string company
        string status
        float account_value
        float churn_risk_score
        datetime created_at
        datetime last_contact_at
    }

    THREADS {
        int id
        string thread_id
        string subject
        string sender_email
        datetime first_seen_at
        datetime last_updated_at
        string status
        string assigned_to
    }

    EMAILS {
        int id
        int thread_id_fk
        string message_id
        string external_thread_id
        string sender
        string subject
        text body
        datetime timestamp
        int priority_score
        string sentiment
        float sentiment_score
        string category
        string urgency
        boolean requires_human
        float confidence
        json raw_entities
        string status
    }

    ACTIONS {
        int id
        int email_id
        json agent_reasoning_log
        string action_type
        text proposed_content
        boolean is_approved
        string approved_by
        datetime executed_at
    }

    KNOWLEDGE_CHUNKS {
        int id
        string source_doc
        text chunk_text
        string embedding_id
        datetime created_at
    }

    WEB_INTELLIGENCE_CACHE {
        int id
        string source_url
        string target_entity
        json scraped_data
        datetime scraped_at
        datetime expires_at
    }

    AUDIT_LOG {
        int id
        string entity_type
        int entity_id
        string action
        string performed_by
        datetime timestamp
        json diff
    }
```
