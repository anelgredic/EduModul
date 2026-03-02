from app.utilities.dependencies import get_db, get_current_user
from .utils import *

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user

def test_get_random_questions(test_user, test_question):

    response = client.get("/questions/random?count=5")

    assert response.status_code == 200
    data = response.json()

    # proveri da je response lista
    assert isinstance(data, list)
    assert len(data) > 0



def test_read_question(test_user, test_question):

    response = client.get("/questions/08a1e56c-fa3b-486b-8b80-fad18ab8e5af")

    assert response.status_code == 200
    assert response.json()['question_text'] == "Koji je glavni grad Crne Gore?"
    assert response.json()['correct_answer'] == "D"


def test_read_question_not_found(test_user, test_question):
    # There is no question with this id
    response = client.get("/questions/12a1aab0-fa3b-486b-8b80-fad18ab8e5af")

    assert response.status_code == 404
    assert response.json() == {"detail": "Question not found"}


def test_create_question(test_user):
    request_data = {
        "category": "Internet",
        "question_text": "Sta je od navedenog programski jezik?",
        "option_a": "Python",
        "option_b": "React",
        "option_c": "HTML",
        "option_d": "MYSQL",
        "correct_answer": "A",
        "difficulty": "MEDIUM"
    }

    response = client.post("/questions", json=request_data )

    assert response.status_code == 201

    db = TestingSessionLocal()
    model = db.query(Question).filter(Question.question_text == request_data["question_text"]).first()
    assert model is not None
    assert model.correct_answer == "A"
    assert model.option_a == "Python"


def test_update_question(test_user, test_question):
    request_data = {
        "category": "Geografija",
        "question_text": "Koji je najveci grad na sjeveru Crne Gore?",
        "option_a": "Rozaje",
        "option_b": "Mojkovac",
        "option_c": "Plav",
        "option_d": "Bijelo Polje",
        "correct_answer": "D",
        "difficulty": "HARD"
    }

    response = client.put("/questions/08a1e56c-fa3b-486b-8b80-fad18ab8e5af", json= request_data)

    assert response.status_code == 204

    db = TestingSessionLocal()
    model = db.query(Question).filter(Question.id == "08a1e56c-fa3b-486b-8b80-fad18ab8e5af").first()

    assert model is not None
    assert model.category == "Geografija"
    assert model.question_text == request_data["question_text"]
    assert model.option_a == "Rozaje"
    assert model.option_d == request_data["option_d"]
    assert model.correct_answer == "D"
    assert model.difficulty == "HARD"

def test_update_question_not_found(test_user, test_question):

    request_data = {
        "category": "Geografija",
        "question_text": "Koji je najveci grad na sjeveru Crne Gore?",
        "option_a": "Rozaje",
        "option_b": "Mojkovac",
        "option_c": "Plav",
        "option_d": "Bijelo Polje",
        "correct_answer": "D",
        "difficulty": "HARD"
    }
    # There is no question with this id in db
    response = client.put("/questions/1645f7f8-c52c-4cb5-bdb0-67a7da6ec78f", json= request_data)

    assert response.status_code == 404
    assert response.json() == {"detail": "Question not found"}



def test_delete_question(test_user, test_question):

    response = client.delete("/questions/08a1e56c-fa3b-486b-8b80-fad18ab8e5af")

    assert response.status_code == 204

    db = TestingSessionLocal()

    model = db.query(Question).filter(Question.id == "08a1e56c-fa3b-486b-8b80-fad18ab8e5af").first()
    assert model is None


def test_delete_question_not_found(test_user, test_question):
    # There is no question with this id in db
    response = client.delete("/questions/20f9af21-284c-446d-930e-d368ddfcbc3c")

    assert response.status_code == 404
    assert response.json() == {"detail": "Question not found"}