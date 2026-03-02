from sqlalchemy import func
from sqlalchemy.orm import Session
from datetime import datetime, date, timedelta
from uuid import UUID
from app.question.models.question import Question, CorrectAnswer
from app.quiz.models.quiz_attempt import QuizAttempt
from app.user.models.user import User


def create_question_ids_list(list_questions: list[Question]) -> list[str]:
    question_ids = []
    for question in list_questions:
        question_ids.append(str(question.id))
    return question_ids


def create_quiz(user_id: UUID, question_ids, total_questions):
    quiz_attempt_model = QuizAttempt(
        user_id=user_id,
        questions=question_ids,
        answers={},
        score=0,
        total_questions=total_questions,
    )
    return quiz_attempt_model


def get_quiz_attempt(attempt_id: UUID, user_id: UUID, db: Session) -> QuizAttempt | None:
    return db.query(QuizAttempt).filter(QuizAttempt.id == attempt_id,
                                 QuizAttempt.user_id == user_id).first()


def is_quiz_completed(quiz_attempt: type[QuizAttempt]) -> bool:
    if quiz_attempt.completed:
        return True
    return False


def validate_quiz_questions(question_ids, submitted_question_ids) -> bool:
    return set(question_ids) == set(submitted_question_ids)


def get_correct_answers(question_ids: list[str] , db: Session) -> dict[str, CorrectAnswer]:
    questions = db.query(Question).filter(Question.id.in_(question_ids)).all()

    correct_answers: dict[str, CorrectAnswer] = {}

    for question in questions:
        correct_answers[str(question.id)] = question.correct_answer
    return correct_answers



def calculate_score(correct_answers: dict[str, CorrectAnswer], submitted_answers: dict[str, CorrectAnswer]) -> int:
    score = 0
    for question_id, correct_answer in correct_answers.items():
        if submitted_answers.get(question_id) == correct_answer:
            score = score + 1
    return score


def update_quiz_attempt(quiz_attempt: QuizAttempt, submitted_answers: dict[str, CorrectAnswer],
                        score: int) -> QuizAttempt:

    quiz_attempt.score = score
    quiz_attempt.answers = submitted_answers
    quiz_attempt.completed = True
    quiz_attempt.completed_at = datetime.now()
    return quiz_attempt


def get_quiz_questions(question_ids: list[str], db: Session) -> list[Question]:
    return db.query(Question).filter(Question.id.in_(question_ids)).all()


def format_questions_for_response(questions: list[Question], quiz_attempt: QuizAttempt) -> list:
    questions_data = []
    for question in questions:
        q = {
            "id": question.id,
            "question_text": question.question_text,
            "option_a": question.option_a,
            "option_b": question.option_b,
            "option_c": question.option_c,
            "option_d": question.option_d,
            "category": question.category,
            "difficulty": question.difficulty,
        }

        if quiz_attempt.completed:
            q["correct_answer"] = question.correct_answer
            q["user_answer"] = quiz_attempt.answers.get(str(question.id))

        questions_data.append(q)
    return questions_data


def get_user_quiz_attempts(user_id: UUID, limit: int, offset: int, db: Session) -> tuple[int, list[QuizAttempt]]:
    base_query = db.query(QuizAttempt)\
        .filter(QuizAttempt.user_id == user_id,QuizAttempt.completed == True)

    total = base_query.with_entities(func.count()).scalar()

    data = base_query.order_by(QuizAttempt.completed_at.desc()).offset(offset).limit(limit).all()


    return total, data


def update_user_streaks(user: User) -> User:
    if user.last_activity_date is not None:
        last_activity_date = user.last_activity_date.date()
    else:
        user.last_activity_date = datetime.now()
        user.current_streak = 1
        user.longest_streak = 1
        return user

    today = date.today()
    if last_activity_date == today:
        user.last_activity_date = datetime.now()
        return user

    yesterday = today - timedelta(days=1)

    if last_activity_date == yesterday:
        user.current_streak += 1
        if user.current_streak > user.longest_streak:
            user.longest_streak = user.current_streak
    else:
        user.current_streak = 1
    user.last_activity_date = datetime.now()
    return user


def update_user_stats(user: User, score: int) -> User:
    user.total_score += score
    user.total_xp = user.total_xp + (score * 15)
    user.current_level = (user.total_xp // 1500) + 1
    user.quizzes_completed += 1
    return user