from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Float, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from .db import Base

class Member(Base):
    __tablename__ = "members"
    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False)
    email = Column(String(120), nullable=True, unique=False)
    phone = Column(String(50), nullable=True)
    birthday = Column(String(20), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    embeddings = relationship("MemberEmbedding", back_populates="member", cascade="all, delete-orphan")
    logs = relationship("AccessLog", back_populates="member")

class MemberEmbedding(Base):
    __tablename__ = "member_embeddings"
    id = Column(Integer, primary_key=True)
    member_id = Column(Integer, ForeignKey("members.id", ondelete="CASCADE"))
    embedding = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    member = relationship("Member", back_populates="embeddings")

class AccessLog(Base):
    __tablename__ = "access_logs"
    id = Column(Integer, primary_key=True)
    member_id = Column(Integer, ForeignKey("members.id", ondelete="SET NULL"), nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    decision = Column(String(16), nullable=False)
    score = Column(Float, nullable=True)
    source = Column(String(64), nullable=True)
    note = Column(String(255), nullable=True)

    member = relationship("Member", back_populates="logs")
