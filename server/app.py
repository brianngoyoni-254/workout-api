import os

from flask import Flask, make_response, request, jsonify
from flask_migrate import Migrate
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError

from models import db, Exercise, Workout, WorkoutExercise
from schemas import (
    exercise_schema,
    exercises_schema,
    workout_schema,
    workouts_schema,
    workout_exercise_schema,
)

app = Flask(__name__)
# DATABASE_URL lets tests point at an in-memory DB; defaults to the same
# sqlite file used before if the env var isn't set.
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///app.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.json.compact = False

migrate = Migrate(app, db)
db.init_app(app)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def error_response(message, status=400):
    return make_response(jsonify({"errors": message if isinstance(message, list) else [message]}), status)


# ---------------------------------------------------------------------------
# Workouts
# ---------------------------------------------------------------------------
@app.get("/workouts")
def get_workouts():
    workouts = Workout.query.all()
    return make_response(jsonify(workouts_schema.dump(workouts)), 200)


@app.get("/workouts/<int:id>")
def get_workout(id):
    workout = db.session.get(Workout, id)
    if not workout:
        return error_response(f"Workout {id} not found.", 404)
    return make_response(jsonify(workout_schema.dump(workout)), 200)


@app.post("/workouts")
def create_workout():
    json_data = request.get_json(silent=True)
    if json_data is None:
        return error_response("Request body must be JSON.", 400)

    try:
        data = workout_schema.load(json_data)
    except ValidationError as err:
        return error_response(err.messages, 422)

    try:
        workout = Workout(
            date=data["date"],
            duration_minutes=data["duration_minutes"],
            notes=data.get("notes"),
        )
        db.session.add(workout)
        db.session.commit()
    except (ValueError, IntegrityError) as err:
        db.session.rollback()
        return error_response(str(getattr(err, "orig", err)), 422)

    return make_response(jsonify(workout_schema.dump(workout)), 201)


@app.delete("/workouts/<int:id>")
def delete_workout(id):
    workout = db.session.get(Workout, id)
    if not workout:
        return error_response(f"Workout {id} not found.", 404)

    # Stretch goal: associated WorkoutExercises are removed via the
    # cascade="all, delete-orphan" relationship defined on Workout.
    db.session.delete(workout)
    db.session.commit()
    return make_response("", 204)


# ---------------------------------------------------------------------------
# Exercises
# ---------------------------------------------------------------------------
@app.get("/exercises")
def get_exercises():
    exercises = Exercise.query.all()
    return make_response(jsonify(exercises_schema.dump(exercises)), 200)


@app.get("/exercises/<int:id>")
def get_exercise(id):
    exercise = db.session.get(Exercise, id)
    if not exercise:
        return error_response(f"Exercise {id} not found.", 404)
    return make_response(jsonify(exercise_schema.dump(exercise)), 200)


@app.post("/exercises")
def create_exercise():
    json_data = request.get_json(silent=True)
    if json_data is None:
        return error_response("Request body must be JSON.", 400)

    try:
        data = exercise_schema.load(json_data)
    except ValidationError as err:
        return error_response(err.messages, 422)

    try:
        exercise = Exercise(
            name=data["name"],
            category=data["category"],
            equipment_needed=data.get("equipment_needed", False),
        )
        db.session.add(exercise)
        db.session.commit()
    except (ValueError, IntegrityError) as err:
        db.session.rollback()
        return error_response(str(getattr(err, "orig", err)), 422)

    return make_response(jsonify(exercise_schema.dump(exercise)), 201)


@app.delete("/exercises/<int:id>")
def delete_exercise(id):
    exercise = db.session.get(Exercise, id)
    if not exercise:
        return error_response(f"Exercise {id} not found.", 404)

    # Stretch goal: associated WorkoutExercises are removed via the
    # cascade="all, delete-orphan" relationship defined on Exercise.
    db.session.delete(exercise)
    db.session.commit()
    return make_response("", 204)


# ---------------------------------------------------------------------------
# Adding an exercise to a workout
# ---------------------------------------------------------------------------
@app.post("/workouts/<int:workout_id>/exercises/<int:exercise_id>/workout_exercises")
def add_exercise_to_workout(workout_id, exercise_id):
    workout = db.session.get(Workout, workout_id)
    if not workout:
        return error_response(f"Workout {workout_id} not found.", 404)

    exercise = db.session.get(Exercise, exercise_id)
    if not exercise:
        return error_response(f"Exercise {exercise_id} not found.", 404)

    json_data = request.get_json(silent=True) or {}
    # workout_id/exercise_id come from the URL, not the body
    json_data = {**json_data, "workout_id": workout_id, "exercise_id": exercise_id}

    try:
        data = workout_exercise_schema.load(json_data)
    except ValidationError as err:
        return error_response(err.messages, 422)

    try:
        workout_exercise = WorkoutExercise(
            workout_id=workout_id,
            exercise_id=exercise_id,
            reps=data.get("reps"),
            sets=data.get("sets"),
            duration_seconds=data.get("duration_seconds"),
        )
        db.session.add(workout_exercise)
        db.session.commit()
    except (ValueError, IntegrityError) as err:
        db.session.rollback()
        return error_response(str(getattr(err, "orig", err)), 422)

    return make_response(jsonify(workout_schema.dump(workout)), 201)


if __name__ == "__main__":
    app.run(port=5555, debug=True)