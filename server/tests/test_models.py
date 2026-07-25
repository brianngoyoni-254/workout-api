"""Tests for model validations, constraints, and relationships."""
from datetime import date, timedelta

import pytest
from sqlalchemy.exc import IntegrityError

from models import Exercise, Workout, WorkoutExercise


# Exercise 
def test_exercise_valid_creation(db):
    ex = Exercise(name="Push Up", category="strength", equipment_needed=False)
    db.session.add(ex)
    db.session.commit()
    assert ex.id is not None


def test_exercise_empty_name_rejected(db):
    with pytest.raises(ValueError):
        Exercise(name="  ", category="strength", equipment_needed=False)


def test_exercise_invalid_category_rejected(db):
    with pytest.raises(ValueError):
        Exercise(name="Push Up", category="magic", equipment_needed=False)


def test_exercise_equipment_needed_must_be_bool(db):
    with pytest.raises(ValueError):
        Exercise(name="Push Up", category="strength", equipment_needed="yes")


def test_exercise_name_unique_constraint(db):
    db.session.add(Exercise(name="Push Up", category="strength"))
    db.session.commit()
    db.session.add(Exercise(name="Push Up", category="cardio"))
    with pytest.raises(IntegrityError):
        db.session.commit()


# Workout 
def test_workout_valid_creation(db):
    w = Workout(date=date.today(), duration_minutes=30, notes="ok")
    db.session.add(w)
    db.session.commit()
    assert w.id is not None


def test_workout_future_date_rejected(db):
    with pytest.raises(ValueError):
        Workout(date=date.today() + timedelta(days=1), duration_minutes=30)


def test_workout_nonpositive_duration_rejected(db):
    with pytest.raises(ValueError):
        Workout(date=date.today(), duration_minutes=0)


def test_workout_duration_constraint_at_db_level(db):
    # bypass @validates via bulk update to hit the CHECK constraint directly
    w = Workout(date=date.today(), duration_minutes=10)
    db.session.add(w)
    db.session.commit()
    with pytest.raises(IntegrityError):
        db.session.execute(
            Workout.__table__.update().where(Workout.id == w.id).values(duration_minutes=-5)
        )
        db.session.commit()
    db.session.rollback()


# WorkoutExercise + relationships 
def test_workout_exercise_negative_values_rejected(db):
    w = Workout(date=date.today(), duration_minutes=30)
    ex = Exercise(name="Squat", category="strength")
    db.session.add_all([w, ex])
    db.session.commit()
    with pytest.raises(ValueError):
        WorkoutExercise(workout=w, exercise=ex, reps=-5)


def test_workout_has_many_exercises_through_join(db):
    w = Workout(date=date.today(), duration_minutes=30)
    ex1 = Exercise(name="Squat", category="strength")
    ex2 = Exercise(name="Running", category="cardio")
    db.session.add_all([w, ex1, ex2])
    db.session.commit()

    db.session.add_all([
        WorkoutExercise(workout=w, exercise=ex1, sets=3, reps=10),
        WorkoutExercise(workout=w, exercise=ex2, duration_seconds=600),
    ])
    db.session.commit()

    assert len(w.workout_exercises) == 2
    assert {e.name for e in w.exercises} == {"Squat", "Running"}
    assert w in ex1.workouts


def test_deleting_workout_cascades_workout_exercises(db):
    w = Workout(date=date.today(), duration_minutes=30)
    ex = Exercise(name="Squat", category="strength")
    db.session.add_all([w, ex])
    db.session.commit()
    db.session.add(WorkoutExercise(workout=w, exercise=ex, sets=3, reps=10))
    db.session.commit()

    db.session.delete(w)
    db.session.commit()
    assert WorkoutExercise.query.count() == 0