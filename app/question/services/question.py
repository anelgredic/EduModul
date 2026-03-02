from uuid import UUID

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.question.models.question import Question, Difficulty


def get_question_by_id(question_id: UUID, db: Session):
   return db.query(Question).filter(Question.id == question_id).first()


def fetch_random_questions(count: int, category: str | None, difficulty: Difficulty | None, db: Session) -> list[Question]:
    query = db.query(Question)

    if category:
        query = query.filter(Question.category == category)

    if difficulty:
        query = query.filter(Question.difficulty == difficulty)

    questions = query.order_by(func.random()).limit(count).all()

    return questions


def update_this_question(question_model: Question, update_question_request) -> Question:

    question_model.question = update_question_request.category
    question_model.question_text = update_question_request.question_text
    question_model.option_a = update_question_request.option_a
    question_model.option_b = update_question_request.option_b
    question_model.option_c = update_question_request.option_c
    question_model.option_d = update_question_request.option_d
    question_model.correct_answer = update_question_request.correct_answer
    question_model.difficulty = update_question_request.difficulty

    return question_model
