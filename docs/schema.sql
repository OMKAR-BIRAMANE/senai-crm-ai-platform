CREATE TABLE contacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email VARCHAR UNIQUE NOT NULL,
    name VARCHAR,
    company VARCHAR,
    status VARCHAR DEFAULT 'Active',
    account_value FLOAT DEFAULT 0.0,
    churn_risk_score FLOAT DEFAULT 0.0,
    created_at DATETIME,
    last_contact_at DATETIME
);

CREATE INDEX idx_contacts_email ON contacts(email);

CREATE TABLE threads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    thread_id VARCHAR UNIQUE NOT NULL,
    subject VARCHAR,
    sender_email VARCHAR,
    first_seen_at DATETIME,
    last_updated_at DATETIME,
    status VARCHAR DEFAULT 'Open',
    assigned_to VARCHAR
);

CREATE INDEX idx_threads_thread_id ON threads(thread_id);
CREATE INDEX idx_threads_sender_email ON threads(sender_email);

CREATE TABLE emails (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    thread_id_fk INTEGER,
    message_id VARCHAR UNIQUE NOT NULL,
    external_thread_id VARCHAR,
    sender VARCHAR,
    subject VARCHAR,
    body TEXT,
    timestamp DATETIME,
    priority_score INTEGER DEFAULT 0,
    sentiment VARCHAR,
    sentiment_score FLOAT DEFAULT 0.0,
    category VARCHAR DEFAULT 'Other',
    urgency VARCHAR DEFAULT 'Low',
    requires_human BOOLEAN DEFAULT 0,
    confidence FLOAT DEFAULT 0.0,
    raw_entities JSON,
    status VARCHAR DEFAULT 'Received',
    FOREIGN KEY(thread_id_fk) REFERENCES threads(id)
);

CREATE INDEX idx_emails_message_id ON emails(message_id);
CREATE INDEX idx_emails_sender ON emails(sender);
CREATE INDEX idx_emails_external_thread_id ON emails(external_thread_id);
CREATE INDEX idx_emails_timestamp ON emails(timestamp);
CREATE INDEX idx_emails_category ON emails(category);
CREATE INDEX idx_emails_urgency ON emails(urgency);
CREATE INDEX idx_emails_status ON emails(status);
CREATE INDEX idx_emails_sender_timestamp ON emails(sender, timestamp);

CREATE TABLE actions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email_id INTEGER,
    agent_reasoning_log JSON,
    action_type VARCHAR,
    proposed_content TEXT,
    is_approved BOOLEAN DEFAULT 0,
    approved_by VARCHAR,
    executed_at DATETIME,
    FOREIGN KEY(email_id) REFERENCES emails(id)
);

CREATE INDEX idx_actions_email_id ON actions(email_id);
CREATE INDEX idx_actions_action_type ON actions(action_type);

CREATE TABLE knowledge_chunks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_doc VARCHAR,
    chunk_text TEXT,
    embedding_id VARCHAR,
    created_at DATETIME
);

CREATE INDEX idx_knowledge_source_doc ON knowledge_chunks(source_doc);

CREATE TABLE web_intelligence_cache (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_url VARCHAR,
    target_entity VARCHAR,
    scraped_data JSON,
    scraped_at DATETIME,
    expires_at DATETIME
);

CREATE INDEX idx_web_cache_entity ON web_intelligence_cache(target_entity);
CREATE INDEX idx_web_cache_expires ON web_intelligence_cache(expires_at);

CREATE TABLE audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_type VARCHAR,
    entity_id INTEGER,
    action VARCHAR,
    performed_by VARCHAR,
    timestamp DATETIME,
    diff JSON
);

CREATE INDEX idx_audit_entity ON audit_log(entity_type, entity_id);
CREATE INDEX idx_audit_timestamp ON audit_log(timestamp);
