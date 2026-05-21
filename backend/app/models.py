from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class Contact(Base):
    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=True)
    company = Column(String, nullable=True)
    status = Column(String, default="Active")  # VIP, Blocked, Active, Churned
    account_value = Column(Float, default=0.0)
    churn_risk_score = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_contact_at = Column(DateTime, nullable=True)


class Thread(Base):
    __tablename__ = "threads"

    id = Column(Integer, primary_key=True, index=True)
    thread_id = Column(String, unique=True, index=True, nullable=False)
    subject = Column(String, nullable=True)
    sender_email = Column(String, index=True)
    first_seen_at = Column(DateTime, default=datetime.utcnow)
    last_updated_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default="Open")  # Open, Resolved, Escalated, Ignored
    assigned_to = Column(String, nullable=True)

    emails = relationship("Email", back_populates="thread")


class Email(Base):
    __tablename__ = "emails"

    id = Column(Integer, primary_key=True, index=True)
    thread_id_fk = Column(Integer, ForeignKey("threads.id"))
    message_id = Column(String, unique=True, index=True, nullable=False)
    external_thread_id = Column(String, index=True)
    sender = Column(String, index=True)
    subject = Column(String)
    body = Column(Text)
    timestamp = Column(DateTime)
    priority_score = Column(Integer, default=0)

    sentiment = Column(String, nullable=True)
    sentiment_score = Column(Float, default=0.0)
    category = Column(String, default="Other")
    urgency = Column(String, default="Low")
    requires_human = Column(Boolean, default=False)
    confidence = Column(Float, default=0.0)
    raw_entities = Column(JSON, nullable=True)

    status = Column(String, default="Received")  # Received, Processing, Replied, Escalated, Ignored

    thread = relationship("Thread", back_populates="emails")
    actions = relationship("Action", back_populates="email")


class Action(Base):
    __tablename__ = "actions"

    id = Column(Integer, primary_key=True, index=True)
    email_id = Column(Integer, ForeignKey("emails.id"))
    agent_reasoning_log = Column(JSON)
    action_type = Column(String)
    proposed_content = Column(Text, nullable=True)
    is_approved = Column(Boolean, default=False)
    approved_by = Column(String, nullable=True)
    executed_at = Column(DateTime, nullable=True)

    email = relationship("Email", back_populates="actions")


class KnowledgeChunk(Base):
    __tablename__ = "knowledge_chunks"

    id = Column(Integer, primary_key=True, index=True)
    source_doc = Column(String)
    chunk_text = Column(Text)
    embedding_id = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class WebIntelligenceCache(Base):
    __tablename__ = "web_intelligence_cache"

    id = Column(Integer, primary_key=True, index=True)
    source_url = Column(String)
    target_entity = Column(String)
    scraped_data = Column(JSON)
    scraped_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime)


class AuditLog(Base):
    __tablename__ = "audit_log"

    id = Column(Integer, primary_key=True, index=True)
    entity_type = Column(String)
    entity_id = Column(Integer)
    action = Column(String)
    performed_by = Column(String, default="agent")
    timestamp = Column(DateTime, default=datetime.utcnow)
    diff = Column(JSON, nullable=True)