from uuid import UUID

from fastapi import APIRouter, HTTPException
from fastapi.params import Query
from starlette import status

from app.auth.services.auth import get_user_by_id
from app.question.models.question import Question, Difficulty
from app.question.schemas.question import CreateQuestionRequest
from app.question.services.question import fetch_random_questions, get_question_by_id, update_this_question
from app.utilities.dependencies import user_dependency, db_dependency

router = APIRouter(
    prefix="/questions",
    tags=['questions']
)


@router.get("/random", status_code=status.HTTP_200_OK)
async def get_random_questions(db: db_dependency, count: int = Query(gt=0, default=5), category: str = None,
                               difficulty: Difficulty = None):

    questions = fetch_random_questions(count, category, difficulty, db)
    return questions



@router.get("/{question_id}", status_code=status.HTTP_200_OK)
async def read_question(db: db_dependency, question_id: UUID):
    question_model = get_question_by_id(question_id, db)
    if not question_model:
        raise HTTPException(status_code=404, detail="Question not found")
    return question_model



@router.post("", status_code=status.HTTP_201_CREATED)
async def create_question(user: user_dependency, db: db_dependency, create_question_request: CreateQuestionRequest):
    user = get_user_by_id(user['id'], db)
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")

    question_model = Question(**create_question_request.model_dump(), created_by = user.id)
    db.add(question_model)
    db.commit()



@router.put("/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
async def update_question(user: user_dependency, db: db_dependency, question_id: UUID, update_question_request: CreateQuestionRequest):
    user = get_user_by_id(user['id'], db)
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")

    question_model = get_question_by_id(question_id, db)
    if not question_model:
        raise HTTPException(status_code=404, detail="Question not found")

    question_model = update_this_question(question_model, update_question_request)

    db.add(question_model)
    db.commit()




@router.delete("/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_question(user: user_dependency, db: db_dependency, question_id: UUID):
    user = get_user_by_id(user['id'], db)
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")

    question_model = get_question_by_id(question_id, db)
    if not question_model:
        raise HTTPException(status_code=404, detail="Question not found")

    db.delete(question_model)
    db.commit()


