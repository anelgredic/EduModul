from uuid import UUID

from fastapi import APIRouter, HTTPException
from fastapi.params import Query
from sqlalchemy import Null
from starlette import status

from app.auth.services.auth import get_user_by_id
from app.question.services.question import fetch_random_questions
from app.quiz.schemas.quiz import QuizRequest, StartQuizResponse, SubmitQuizRequest
from app.quiz.services.quiz import create_question_ids_list, validate_quiz_questions, get_correct_answers, \
    calculate_score, update_quiz_attempt, get_quiz_attempt, is_quiz_completed, \
    get_quiz_questions, format_questions_for_response, get_user_quiz_attempts, update_user_streaks, update_user_stats, \
    create_quiz
from app.utilities.dependencies import user_dependency, db_dependency

router = APIRouter(
    prefix="/quiz",
    tags=["quiz"],
)


@router.get("/history/", status_code=status.HTTP_200_OK)
async def get_user_quiz_history(user: user_dependency, db: db_dependency,
                                limit: int = Query(ge=1, default=10), offset: int = Query(ge=0, default=0) ):
    user = get_user_by_id(user['id'], db)
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")

    total, quiz_attempts = get_user_quiz_attempts(db=db,user_id=user.id,limit=limit,offset=offset)

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "data": quiz_attempts
    }


@router.get("/{attempt_id}", status_code=status.HTTP_200_OK)
async def get_quiz(user: user_dependency, db: db_dependency, attempt_id: UUID):

    user = get_user_by_id(user['id'], db)
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")

    quiz_attempt = get_quiz_attempt(attempt_id, user.id, db)
    if quiz_attempt is None:
        raise HTTPException(status_code=404, detail="Quiz not found")

    questions = get_quiz_questions(quiz_attempt.questions, db)

    questions_response = format_questions_for_response(questions, quiz_attempt)

    return {"quiz_attempt": quiz_attempt, "questions": questions_response}


@router.post("/start", response_model=StartQuizResponse, status_code=status.HTTP_201_CREATED)
async def start_quiz(user: user_dependency, db: db_dependency, quiz_request: QuizRequest):

    user = get_user_by_id(user['id'], db)
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")

    questions = fetch_random_questions(quiz_request.question_count, quiz_request.category, None, db)

    if len(questions) == 0:
        raise HTTPException(status_code=404, detail="No questions found")

    question_ids = create_question_ids_list(questions)

    quiz_attempt_model = create_quiz(user.id, question_ids, len(questions))


    db.add(quiz_attempt_model)
    db.commit()
    db.refresh(quiz_attempt_model)

    return {
        "quiz_attempt_id": quiz_attempt_model.id,
        "questions": questions
    }


@router.post("/{attempt_id}/submit", status_code=status.HTTP_201_CREATED)
async def submit_quiz(user: user_dependency, db: db_dependency, attempt_id: UUID , submit_request: SubmitQuizRequest):

    user = get_user_by_id(user['id'], db)
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")

    quiz_attempt = get_quiz_attempt(attempt_id, user.id, db)
    if quiz_attempt is None:
        raise HTTPException(status_code=404, detail="Quiz not found")

    if is_quiz_completed(quiz_attempt):
        raise HTTPException(status_code=400, detail="Quiz is already submitted")

    question_ids = quiz_attempt.questions
    submitted_question_ids = submit_request.answers.keys()

    valid_quiz_questions = validate_quiz_questions(question_ids, submitted_question_ids)
    if not valid_quiz_questions:
        raise HTTPException(status_code=400, detail="Submitted answers do not match quiz questions.")

    correct_answers = get_correct_answers(question_ids , db)
    score = calculate_score(correct_answers, submit_request.answers)

    user = update_user_stats(user, score)
    user = update_user_streaks(user)
    db.add(user)

    quiz_attempt = update_quiz_attempt(quiz_attempt, submit_request.answers, score)

    db.add(quiz_attempt)
    db.commit()
    return {"score": score, "total_questions": quiz_attempt.total_questions , "correct_answers": correct_answers}