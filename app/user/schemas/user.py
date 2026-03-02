from datetime import datetime

from pydantic import BaseModel, EmailStr


class UserProfileResponse(BaseModel):
    username: str
    email: EmailStr
    first_name: str | None
    last_name: str | None
    total_score: int
    quizzes_completed: int
    current_streak: int
    longest_streak: int
    last_activity_date: datetime | None