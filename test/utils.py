from uuid import UUID

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from app.config.database import Base
from app.config.settings import settings
from app.main import app
from app.question.models.question import Question
from app.quiz.models.quiz_attempt import QuizAttempt
from app.user.models.user import User
from app.utilities.security import bcrypt_context


SQLALCHEMY_DATABASE_URL = settings.TEST_DATABASE_URL

engine = create_engine(
    SQLALCHEMY_DATABASE_URL
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

def override_get_current_user():
    return {'username': 'anelgr1', 'id': '952b1124-9d32-4beb-9cbd-4aa787ad9686'}

client = TestClient(app)

@pytest.fixture
def test_user():
    user = User(
        id= UUID("952b1124-9d32-4beb-9cbd-4aa787ad9686"),
        username= "anelgr1",
        email = "anelgr1@email.com",
        password_hash = bcrypt_context.hash("String1!"),
        first_name = "Ime",
        last_name = "Prezime",
        total_score = 0,
        quizzes_completed = 0,
        current_streak = 0,
        longest_streak = 0,
        last_activity_date = None,
        total_xp = 0,
        current_level = 1
    )
    db = TestingSessionLocal()
    db.add(user)
    db.commit()
    yield user
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM users;"))
        connection.commit()


@pytest.fixture
def test_question():
    question = Question(
        id=UUID("08a1e56c-fa3b-486b-8b80-fad18ab8e5af"),
        category="Geografija",
        question_text="Koji je glavni grad Crne Gore?",
        option_a="Beograd", option_b="Budva",
        option_c="Cetinje", option_d="Podgorica",
        correct_answer="D", difficulty="EASY",
        created_by=UUID("952b1124-9d32-4beb-9cbd-4aa787ad9686")
    )

    db = TestingSessionLocal()
    db.add(question)
    db.commit()

    yield question
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM questions;"))
        connection.commit()

@pytest.fixture
def test_quiz_completed():
    quiz_attempt = QuizAttempt(
        id = UUID("732d972e-bc52-4b7f-9e9d-dbf049630cb6"),
        user_id = UUID("952b1124-9d32-4beb-9cbd-4aa787ad9686"),
        questions = ["08a1e56c-fa3b-486b-8b80-fad18ab8e5af"],
        answers = {"08a1e56c-fa3b-486b-8b80-fad18ab8e5af": "D"},
        score = 15,
        total_questions = 1,
        completed = True
    )

    db = TestingSessionLocal()
    db.add(quiz_attempt)
    db.commit()

    yield quiz_attempt
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM quiz_attempts;"))
        connection.commit()


@pytest.fixture
def test_quiz_not_completed():
    quiz_attempt = QuizAttempt(
        id=UUID("5d71f83a-67ae-41a1-98d4-a1f0993ebf8b"),
        user_id=UUID("952b1124-9d32-4beb-9cbd-4aa787ad9686"),
        questions= ["08a1e56c-fa3b-486b-8b80-fad18ab8e5af"],
        answers={},
        score=0,
        total_questions=1
    )

    db = TestingSessionLocal()
    db.add(quiz_attempt)
    db.commit()

    yield quiz_attempt
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM quiz_attempts;"))
        connection.commit()