from app.utilities.dependencies import get_db, get_current_user
from .utils import *


app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user


def test_get_user_quiz_history(test_user, test_question, test_quiz_completed):

    response = client.get("/quiz/history/")
    assert response.status_code == 200
    assert response.json()['total'] == 1
    assert response.json()['limit'] == 10
    assert response.json()['offset'] == 0
    assert response.json()['data'][0]['id'] == str(test_quiz_completed.id)
    assert response.json()['data'][0]['questions'] == test_quiz_completed.questions
    assert response.json()['data'][0]['answers'] == test_quiz_completed.answers
    # ...

def test_get_quiz(test_user, test_question, test_quiz_completed):

    response = client.get("/quiz/732d972e-bc52-4b7f-9e9d-dbf049630cb6")
    assert response.status_code == 200
    assert response.json()['quiz_attempt']['id'] == "732d972e-bc52-4b7f-9e9d-dbf049630cb6"
    assert response.json()['questions'][0]['id'] == str(test_question.id)


def test_get_quiz_not_found(test_user, test_question, test_quiz_completed):
    # There is no quiz attempt with this ID
    response = client.get("/quiz/7b6b94e4-7e0d-4963-afe6-4547e46bc9ff")

    assert response.status_code == 404
    assert response.json() == {'detail': 'Quiz not found'}


def test_start_quiz(test_user, test_question, test_quiz_completed):
    request = {
        "question_count": 1,
    }


    response = client.post("/quiz/start/", json=request)

    assert response.status_code == 201
    db = TestingSessionLocal()

    count_quiz = db.query(QuizAttempt).count() # Broji redove u tabeli quizattempts
    assert count_quiz == 2 # Imamo 2 reda, prvi kreira test_quiz, a drugi je kroz rutu.

    model = db.query(QuizAttempt).order_by(QuizAttempt.started_at.desc()).first()
    # Da li najnoviji quiz ima ID kao quiz koji je upravo kreiran i vracen u response
    assert str(model.id) == response.json()['quiz_attempt_id']

    assert response.json()['questions'][0]['id'] == str(test_question.id)


def test_submit_quiz(test_user, test_question, test_quiz_not_completed):
    request = {"answers": {"08a1e56c-fa3b-486b-8b80-fad18ab8e5af":"D"}}
    response = client.post("/quiz/5d71f83a-67ae-41a1-98d4-a1f0993ebf8b/submit/", json=request)

    assert response.status_code == 201


