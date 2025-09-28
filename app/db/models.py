from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.db.base import Base

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    sub = Column(String, unique=True, nullable=True)
    email = Column(String, nullable=False)
    name = Column(String, nullable=True)

class Document(Base):
    __tablename__ = "documents"
    id = Column(Integer, primary_key=True)
    file_name = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_hash = Column(String, nullable=False)
    uploaded_at = Column(DateTime, default=datetime.now(timezone.utc))

class SignTask(Base):
    __tablename__ = "sign_tasks"
    id = Column(Integer, primary_key=True)
    creator_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    document_id = Column(Integer, ForeignKey('documents.id'), nullable=False)
    mediation_mode = Column(String, default=False)
    signature_mode = Column(String, default=False)
    status = Column(String, default="inital_signature_pending")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    completed_at = Column(DateTime, nullable=True)

    creator = relationship("User")
    document = relationship("Document")
    signers = relationship("Signer", back_populates="task")

class Signer(Base):
    __tablename__ = "signers"
    id = Column(Integer, primary_key=True)
    task_id = Column(Integer, ForeignKey('sign_tasks.id'))
    email = Column(String, nullable=False)
    name = Column(String, nullable=True)
    signed_at = Column(Integer, nullable=False)
    completed = Column(Boolean, nullable=False)

    task = relationship("SignTask", back_populates="signers")

class Field(Base):
    __tablename__ = "fields"
    id = Column(Integer, primary_key=True)
    task_id = Column(Integer, ForeignKey('sign_tasks.id'))
    signer_id = Column(Integer, ForeignKey('signers.id'))
    page = Column(Integer, nullable=False)
    x = Column(Integer, nullable=False)
    y = Column(Integer, nullable=False)
    width = Column(Integer, nullable=False)
    height = Column(Integer, nullable=False)

class Invite(Base):
    __tablename__ = "invites"
    id = Column(Integer, primary_key=True)
    signer_id = Column(Integer, ForeignKey('signers.id'), unique=True)
    token_hash = Column(String, nullable=False, unique=True)
    expires_at = Column(DateTime, nullable=False)
    used = Column(Boolean, default=False)