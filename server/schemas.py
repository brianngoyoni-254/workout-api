from datetime import date as date_type

from marshmallow import Schema, fields, validate, validates, ValidationError

from models import VALID_CATEGORIES


class WorkoutExerciseSchema(Schema):
    """Serializes a WorkoutExercise, including a nested summary of its
    Exercise so a workout's exercise list is self-describing."""

    id = fields.Int(dump_only=True)
    workout_id = fields.Int(load_only=True)
    exercise_id = fields.Int(required=True)

    # Schema validation #1: reps must be within a believable range
    reps = fields.Int(
        allow_none=True,
        validate=validate.Range(min=0, max=1000, error="reps must be between 0 and 1000."),
    )
    # Schema validation #2: sets must be within a believable range
    sets = fields.Int(
        allow_none=True,
        validate=validate.Range(min=0, max=50, error="sets must be between 0 and 50."),
    )
    # Schema validation #3: duration_seconds must be within a believable range
    duration_seconds = fields.Int(
        allow_none=True,
        validate=validate.Range(
            min=0, max=36000, error="duration_seconds must be between 0 and 36000."
        ),
    )

    exercise = fields.Nested(
        "ExerciseSummarySchema", dump_only=True, allow_none=True
    )


class ExerciseSummarySchema(Schema):
    """Small, non-recursive view of an Exercise, safe to nest inside a
    Workout without pulling in that exercise's full workout history."""

    id = fields.Int(dump_only=True)
    name = fields.Str(dump_only=True)
    category = fields.Str(dump_only=True)
    equipment_needed = fields.Bool(dump_only=True)


class WorkoutSummarySchema(Schema):
    """Small, non-recursive view of a Workout, safe to nest inside an
    Exercise without pulling in that workout's full exercise list."""

    id = fields.Int(dump_only=True)
    date = fields.Date(dump_only=True)
    duration_minutes = fields.Int(dump_only=True)
    notes = fields.Str(dump_only=True, allow_none=True)


class ExerciseSchema(Schema):
    id = fields.Int(dump_only=True)

    # Schema validation #1: name is required and must be reasonably long
    name = fields.Str(
        required=True,
        validate=validate.Length(
            min=2, max=80, error="name must be between 2 and 80 characters."
        ),
    )
    # Schema validation #2: category restricted to a known set of values
    category = fields.Str(
        required=True,
        validate=validate.OneOf(
            sorted(VALID_CATEGORIES),
            error="category must be one of: {choices}.",
        ),
    )
    equipment_needed = fields.Bool(load_default=False)

    workout_exercises = fields.List(
        fields.Nested(WorkoutExerciseSchema, exclude=("exercise",)),
        dump_only=True,
    )
    workouts = fields.List(fields.Nested(WorkoutSummarySchema), dump_only=True)


class WorkoutSchema(Schema):
    id = fields.Int(dump_only=True)

    date = fields.Date(required=True)
    # Schema validation #1: duration must be a small, positive integer
    duration_minutes = fields.Int(
        required=True,
        validate=validate.Range(
            min=1, max=600, error="duration_minutes must be between 1 and 600."
        ),
    )
    # Schema validation #2: notes capped at a reasonable length
    notes = fields.Str(
        allow_none=True,
        validate=validate.Length(max=1000, error="notes must be 1000 characters or fewer."),
    )

    workout_exercises = fields.List(
        fields.Nested(WorkoutExerciseSchema),
        dump_only=True,
    )

    @validates("date")
    def validate_not_future(self, value, **kwargs):
        # Schema validation #3: reject future-dated workouts before they
        # ever reach the model layer.
        if value and value > date_type.today():
            raise ValidationError("date cannot be in the future.")


# Instances used by the routes
exercise_schema = ExerciseSchema()
exercises_schema = ExerciseSchema(many=True)

workout_schema = WorkoutSchema()
workouts_schema = WorkoutSchema(many=True, exclude=("workout_exercises",))

workout_exercise_schema = WorkoutExerciseSchema()