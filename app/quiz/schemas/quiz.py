from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, field_validator, Field
from app.question.models.question import Difficulty, CorrectAnswer


class QuizRequest(BaseModel):
    question_count: int | None = 5
    category: str | None = None


class QuestionPublic(BaseModel):
    id: UUID
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    category: str
    difficulty: Difficulty

    class ConfigDict:
        from_attributes = True


class StartQuizResponse(BaseModel):
    quiz_attempt_id: UUID
    questions: list[QuestionPublic]


class SubmitQuizRequest(BaseModel):
    answers: dict[str, CorrectAnswer]

    # @field_validator("answers")
    # @classmethod
    # def convert_keys_to_str(cls, v: dict[UUID, CorrectAnswer]) -> dict[str, CorrectAnswer]:
    #     return {str(key): value for key, value in v.items()}


class QuizBasicData(BaseModel):
    id: UUID
    score: int
    total_questions: int
    completed_at: datetime