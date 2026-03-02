from sqlalchemy import Column, String, Integer, DateTime, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.config.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid())
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    first_name = Column(String, nullable=True)
    last_name = Column(String, nullable=True)
    total_score = Column(Integer, server_default='0', nullable=False)
    quizzes_completed = Column(Integer, server_default='0', nullable=False)
    current_streak = Column(Integer, server_default='0', nullable=False)
    longest_streak = Column(Integer, server_default='0', nullable=False)
    last_activity_date = Column(DateTime(timezone=True), nullable=True)
    total_xp = Column(Integer, server_default='0', nullable=False)
    current_level = Column(Integer, server_default='1', nullable=False)
    created_at = Column(DateTime(timezone=True),server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())



    # RELATIONSHIPS

    questions = relationship(
        "Question",
        back_populates="creator",
        passive_deletes=True
    )

    quiz_attempts = relationship(
        "QuizAttempt",
        back_populates="user",
        cascade="all, delete-orphan"
    )