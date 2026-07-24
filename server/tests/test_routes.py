"""Tests for all API endpoints."""
from datetime import date

from models import Exercise, Workout


def make_exercise(db, name="Push Up", category="strength"):
    ex = Exercise(name=name, category=category)
    db.session.add(ex)
    db.session.commit()
    return ex


def make_workout(db, duration=30):
    w = Workout(date=date.today(), duration_minutes=duration)
    db.session.add(w)
    db.session.commit()
    return w


#  Workouts 
def test_get_workouts_empty(client):
    res = client.get("/workouts")
    assert res.status_code == 200
    assert res.json == []


def test_post_workout_success(client):
    res = client.post("/workouts", json={"date": str(date.today()), "duration_minutes": 45})
    assert res.status_code == 201
    assert res.json["duration_minutes"] == 45


def test_post_workout_invalid_returns_422(client):
    res = client.post("/workouts", json={"date": str(date.today()), "duration_minutes": -5})
    assert res.status_code == 422


def test_get_single_workout_not_found(client):
    res = client.get("/workouts/999")
    assert res.status_code == 404


def test_get_single_workout_includes_exercises(client, db):
    w = make_workout(db)
    ex = make_exercise(db)
    client.post(f"/workouts/{w.id}/exercises/{ex.id}/workout_exercises", json={"reps": 10, "sets": 3})
    res = client.get(f"/workouts/{w.id}")
    assert res.status_code == 200
    assert len(res.json["workout_exercises"]) == 1


def test_delete_workout(client, db):
    w = make_workout(db)
    res = client.delete(f"/workouts/{w.id}")
    assert res.status_code == 204
    assert client.get(f"/workouts/{w.id}").status_code == 404


# Exercises 
def test_post_exercise_success(client):
    res = client.post("/exercises", json={"name": "Squat", "category": "strength"})
    assert res.status_code == 201
    assert res.json["category"] == "strength"


def test_post_exercise_invalid_category_returns_422(client):
    res = client.post("/exercises", json={"name": "Squat", "category": "invalid"})
    assert res.status_code == 422


def test_post_exercise_duplicate_name_returns_422(client, db):
    make_exercise(db, name="Squat")
    res = client.post("/exercises", json={"name": "Squat", "category": "cardio"})
    assert res.status_code == 422


def test_get_exercise_not_found(client):
    res = client.get("/exercises/999")
    assert res.status_code == 404


def test_delete_exercise(client, db):
    ex = make_exercise(db)
    res = client.delete(f"/exercises/{ex.id}")
    assert res.status_code == 204
    assert client.get(f"/exercises/{ex.id}").status_code == 404


# Add exercise to workout 
def test_add_exercise_to_workout_success(client, db):
    w = make_workout(db)
    ex = make_exercise(db)
    res = client.post(
        f"/workouts/{w.id}/exercises/{ex.id}/workout_exercises",
        json={"sets": 4, "reps": 8},
    )
    assert res.status_code == 201
    assert len(res.json["workout_exercises"]) == 1


def test_add_exercise_to_workout_missing_workout(client, db):
    ex = make_exercise(db)
    res = client.post(f"/workouts/999/exercises/{ex.id}/workout_exercises", json={})
    assert res.status_code == 404


def test_add_exercise_to_workout_missing_exercise(client, db):
    w = make_workout(db)
    res = client.post(f"/workouts/{w.id}/exercises/999/workout_exercises", json={})
    assert res.status_code == 404


def test_add_exercise_to_workout_invalid_reps(client, db):
    w = make_workout(db)
    ex = make_exercise(db)
    res = client.post(
        f"/workouts/{w.id}/exercises/{ex.id}/workout_exercises",
        json={"reps": 99999},
    )
    assert res.status_code == 422