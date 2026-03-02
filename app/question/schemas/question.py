from pydantic import BaseModel, Field
from app.question.models.question import CorrectAnswer, Difficulty


class CreateQuestionRequest(BaseModel):
    category: str = Field(min_length=3, max_length=30)
    question_text: str = Field(min_length=5, max_length=300)
    option_a: str = Field(min_length=1, max_length=100)
    option_b: str = Field(min_length=1, max_length=100)
    option_c: str = Field(min_length=1, max_length=100)
    option_d: str = Field(min_length=1, max_length=100)
    correct_answer: CorrectAnswer
    difficulty: Difficulty | None =  Difficulty.MEDIUM










