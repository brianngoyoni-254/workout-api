from datetime import date as date_type

from sqlalchemy import CheckConstraint, UniqueConstraint
from sqlalchemy.orm import validates
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

VALID_CATEGORIES = {"strength", "cardio", "flexibility", "balance", "sports"}


class Exercise(db.Model):
    __tablename__ = "exercises"

    # ---- Table constraints -------------------------------------------------
    __table_args__ = (
        # Table constraint #1: exercise names must be unique (case aside)
        UniqueConstraint("name", name="uq_exercise_name"),
        # Table constraint #2: category must be one of the known values
        CheckConstraint(
            "category IN ('strength', 'cardio', 'flexibility', 'balance', 'sports')",
            name="ck_exercise_category_valid",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    category = db.Column(db.String, nullable=False)
    equipment_needed = db.Column(db.Boolean, nullable=False, default=False)

    # ---- Relationships -------------------------------------------------------
    workout_exercises = db.relationship(
        "WorkoutExercise",
        back_populates="exercise",
        cascade="all, delete-orphan",
    )
    workouts = db.relationship(
        "Workout",
        secondary="workout_exercises",
        back_populates="exercises",
        viewonly=True,
    )

    # ---- Model validations -----------------------------------------------
    @validates("name")
    def validate_name(self, key, value):
        # Model validation #1: name must be present and non-trivial
        if not value or not value.strip():
            raise ValueError("Exercise name must not be empty.")
        if len(value.strip()) < 2:
            raise ValueError("Exercise name must be at least 2 characters long.")
        return value.strip()

    @validates("category")
    def validate_category(self, key, value):
        # Model validation #2: category must be one of the allowed values
        if value not in VALID_CATEGORIES:
            raise ValueError(
                f"Category must be one of: {', '.join(sorted(VALID_CATEGORIES))}."
            )
        return value

    @validates("equipment_needed")
    def validate_equipment_needed(self, key, value):
        # Model validation #3: equipment_needed must be a real boolean
        if not isinstance(value, bool):
            raise ValueError("equipment_needed must be a boolean (true/false).")
        return value

    def __repr__(self):
        return f"<Exercise {self.id} {self.name} ({self.category})>"


class Workout(db.Model):
    __tablename__ = "workouts"

    # ---- Table constraints -------------------------------------------------
    __table_args__ = (
        # Table constraint #1: duration must be a positive number of minutes
        CheckConstraint("duration_minutes > 0", name="ck_workout_duration_positive"),
    )

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text)

    # ---- Relationships -------------------------------------------------------
    workout_exercises = db.relationship(
        "WorkoutExercise",
        back_populates="workout",
        cascade="all, delete-orphan",
    )
    exercises = db.relationship(
        "Exercise",
        secondary="workout_exercises",
        back_populates="workouts",
        viewonly=True,
    )

    # ---- Model validations -----------------------------------------------
    @validates("date")
    def validate_date(self, key, value):
        # Model validation #1: workout date cannot be in the future
        if value is None:
            raise ValueError("Workout date is required.")
        if value > date_type.today():
            raise ValueError("Workout date cannot be in the future.")
        return value

    @validates("duration_minutes")
    def validate_duration_minutes(self, key, value):
        # Model validation #2: duration must be a sane, positive integer
        if value is None:
            raise ValueError("duration_minutes is required.")
        if not isinstance(value, int) or isinstance(value, bool):
            raise ValueError("duration_minutes must be an integer.")
        if value <= 0:
            raise ValueError("duration_minutes must be greater than 0.")
        if value > 600:
            raise ValueError("duration_minutes must be 600 or less.")
        return value

    def __repr__(self):
        return f"<Workout {self.id} {self.date} ({self.duration_minutes} min)>"


class WorkoutExercise(db.Model):
    __tablename__ = "workout_exercises"

    # ---- Table constraints -------------------------------------------------
    __table_args__ = (
        # Table constraint #1: reps must be non-negative when present
        CheckConstraint("reps IS NULL OR reps >= 0", name="ck_we_reps_nonneg"),
        # Table constraint #2: sets must be non-negative when present
        CheckConstraint("sets IS NULL OR sets >= 0", name="ck_we_sets_nonneg"),
        # Table constraint #3: duration_seconds must be non-negative when present
        CheckConstraint(
            "duration_seconds IS NULL OR duration_seconds >= 0",
            name="ck_we_duration_seconds_nonneg",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(db.Integer, db.ForeignKey("workouts.id"), nullable=False)
    exercise_id = db.Column(db.Integer, db.ForeignKey("exercises.id"), nullable=False)
    reps = db.Column(db.Integer)
    sets = db.Column(db.Integer)
    duration_seconds = db.Column(db.Integer)

    # ---- Relationships -------------------------------------------------------
    workout = db.relationship("Workout", back_populates="workout_exercises")
    exercise = db.relationship("Exercise", back_populates="workout_exercises")

    # ---- Model validations -----------------------------------------------
    @validates("reps", "sets", "duration_seconds")
    def validate_nonnegative_numbers(self, key, value):
        # Model validation #1 (covers reps/sets/duration_seconds): must be
        # non-negative integers when provided.
        if value is None:
            return value
        if not isinstance(value, int) or isinstance(value, bool):
            raise ValueError(f"{key} must be an integer.")
        if value < 0:
            raise ValueError(f"{key} must not be negative.")
        return value

    @validates("workout_id", "exercise_id")
    def validate_ids_present(self, key, value):
        # Model validation #2 (covers both foreign keys): must be present
        if value is None:
            raise ValueError(f"{key} is required.")
        return value

    def __repr__(self):
        return (
            f"<WorkoutExercise workout={self.workout_id} "
            f"exercise={self.exercise_id} sets={self.sets} reps={self.reps} "
            f"duration_seconds={self.duration_seconds}>"
        )