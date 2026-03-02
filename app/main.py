from fastapi import FastAPI
from app.auth import auth
from app.quiz import quiz
from app.user import user
from app.question import question

app = FastAPI()


@app.get("/")
def test_app():
    return {"Hello": "World"}

app.include_router(auth.router)
app.include_router(user.router)
app.include_router(question.router)
app.include_router(quiz.router)