"""Tests for marshmallow schema-level validations."""
from datetime import date, timedelta

from marshmallow import ValidationError
import pytest

from schemas import exercise_schema, workout_schema, workout_exercise_schema


# ExerciseSchema 
def test_exercise_schema_valid_load():
    data = exercise_schema.load({"name": "Push Up", "category": "strength"})
    assert data["name"] == "Push Up"


def test_exercise_schema_name_too_short():
    with pytest.raises(ValidationError):
        exercise_schema.load({"name": "A", "category": "strength"})


def test_exercise_schema_invalid_category():
    with pytest.raises(ValidationError):
        exercise_schema.load({"name": "Push Up", "category": "not-a-category"})


#  WorkoutSchema 
def test_workout_schema_valid_load():
    data = workout_schema.load({"date": str(date.today()), "duration_minutes": 30})
    assert data["duration_minutes"] == 30


def test_workout_schema_duration_out_of_range():
    with pytest.raises(ValidationError):
        workout_schema.load({"date": str(date.today()), "duration_minutes": 0})


def test_workout_schema_notes_too_long():
    with pytest.raises(ValidationError):
        workout_schema.load({
            "date": str(date.today()),
            "duration_minutes": 30,
            "notes": "x" * 1001,
        })


def test_workout_schema_future_date_rejected():
    future = str(date.today() + timedelta(days=1))
    with pytest.raises(ValidationError):
        workout_schema.load({"date": future, "duration_minutes": 30})


#  WorkoutExerciseSchema 
def test_workout_exercise_schema_valid_load():
    data = workout_exercise_schema.load({"exercise_id": 1, "reps": 10, "sets": 3})
    assert data["reps"] == 10


def test_workout_exercise_schema_reps_out_of_range():
    with pytest.raises(ValidationError):
        workout_exercise_schema.load({"exercise_id": 1, "reps": 5000})


def test_workout_exercise_schema_missing_exercise_id():
    with pytest.raises(ValidationError):
        workout_exercise_schema.load({"reps": 10})