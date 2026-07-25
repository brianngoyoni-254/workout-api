# Workout Tracker API

A Flask + SQLAlchemy backend for tracking workouts and the exercises within
them. Exercises are reusable across workouts through a join table
(`WorkoutExercise`) that stores per-workout `reps`, `sets`, and
`duration_seconds`.

---

## Table of Contents

- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
- [Project Structure](#project-structure)
- [Data Model](#data-model)
- [Validations](#validations)
- [API Reference](#api-reference)
- [Testing](#testing)

---

## Tech Stack

| Layer | Tool |
|---|---|
| Web framework | Flask 2.2.2 |
| ORM | Flask-SQLAlchemy 3.0.3 |
| Migrations | Flask-Migrate 3.1.0 |
| Serialization / validation | Marshmallow 3.20.1 |
| Database | SQLite (`app.db`) |
| Testing | Pytest |

## Getting Started

### Prerequisites
- Python 3.11
- [pipenv](https://pipenv.pypa.io/)

### Installation

```bash
pipenv install
pipenv shell
```

### Database setup

```bash
flask db init      # first time only
flask db migrate -m "initial migration"
flask db upgrade
```

### Load sample data

```bash
python seed.py
```

### Run the server

```bash
python app.py
# Server runs at http://localhost:5555
```

> **Note:** `app.py` currently hardcodes the SQLite URI, so `.env` is used
> for the `flask` CLI (`FLASK_APP`, port, debug) rather than the database
> connection itself.

## Project Structure

```
server/
├── app.py                  # Flask app + routes
├── models.py                # SQLAlchemy models, table constraints, model validations
├── schemas.py                # Marshmallow schemas + schema validations
├── seed.py                  # Resets and reseeds sample data
├── migrations/                # Flask-Migrate / Alembic migration scripts
├── instance/                  # Instance-local SQLite DB
├── tests/
│   ├── conftest.py              # Pytest fixtures (db, client)
│   ├── test_models.py            # Model validation / constraint / relationship tests
│   ├── test_schemas.py            # Marshmallow schema validation tests
│   └── test_routes.py             # Endpoint tests
├── Pipfile / Pipfile.lock
├── .env                     # Flask CLI config
└── .gitignore
```

## Data Model

| Entity | Fields |
|---|---|
| `Exercise` | `id`, `name`, `category`, `equipment_needed` |
| `Workout` | `id`, `date`, `duration_minutes`, `notes` |
| `WorkoutExercise` | `id`, `workout_id` (FK), `exercise_id` (FK), `reps`, `sets`, `duration_seconds` |

**Relationships**

- `Workout` ↔ `Exercise` is many-to-many, through `WorkoutExercise`
- `WorkoutExercise` belongs to one `Workout` and one `Exercise`
- Deleting a `Workout` or `Exercise` cascades and removes its related
  `WorkoutExercise` rows

## Validations

<details>
<summary><strong>Table constraints (database level)</strong></summary>

| Table | Constraint |
|---|---|
| `exercises` | `name` is unique |
| `exercises` | `category` restricted via `CHECK` to a fixed set of categories |
| `workouts` | `duration_minutes` `CHECK > 0` |
| `workout_exercises` | `reps` / `sets` / `duration_seconds` `CHECK` non-negative when present |

</details>

<details>
<summary><strong>Model validations (SQLAlchemy <code>@validates</code>)</strong></summary>

| Model | Field | Rule |
|---|---|---|
| `Exercise` | `name` | required, non-empty, min 2 characters |
| `Exercise` | `category` | must be one of the allowed categories |
| `Exercise` | `equipment_needed` | must be a real boolean |
| `Workout` | `date` | required, cannot be in the future |
| `Workout` | `duration_minutes` | required integer, `0 < value <= 600` |
| `WorkoutExercise` | `reps` / `sets` / `duration_seconds` | non-negative integers when provided |
| `WorkoutExercise` | `workout_id` / `exercise_id` | required |

</details>

<details>
<summary><strong>Schema validations (Marshmallow)</strong></summary>

| Schema | Field | Rule |
|---|---|---|
| `ExerciseSchema` | `name` | length 2–80 |
| `ExerciseSchema` | `category` | must be one of the allowed categories |
| `WorkoutSchema` | `duration_minutes` | range 1–600 |
| `WorkoutSchema` | `notes` | max 1000 characters |
| `WorkoutSchema` | `date` | custom validator rejects future dates |
| `WorkoutExerciseSchema` | `reps` | range 0–1000 |
| `WorkoutExerciseSchema` | `sets` | range 0–50 |
| `WorkoutExerciseSchema` | `duration_seconds` | range 0–36000 |

</details>

## API Reference

All error responses return `{"errors": ["..."]}`.

### Workouts

| Method | Route | Description | Success | Errors |
|---|---|---|---|---|
| GET | `/workouts` | List all workouts | 200 | — |
| GET | `/workouts/<id>` | Get a workout, including its exercises (reps/sets/duration) | 200 | 404 |
| POST | `/workouts` | Create a workout | 201 | 422 |
| DELETE | `/workouts/<id>` | Delete a workout (cascades its `WorkoutExercise` rows) | 204 | 404 |

### Exercises

| Method | Route | Description | Success | Errors |
|---|---|---|---|---|
| GET | `/exercises` | List all exercises | 200 | — |
| GET | `/exercises/<id>` | Get an exercise, including its associated workouts | 200 | 404 |
| POST | `/exercises` | Create an exercise | 201 | 422 |
| DELETE | `/exercises/<id>` | Delete an exercise (cascades its `WorkoutExercise` rows) | 204 | 404 |

### Workout Exercises

| Method | Route | Description | Success | Errors |
|---|---|---|---|---|
| POST | `/workouts/<workout_id>/exercises/<exercise_id>/workout_exercises` | Add an exercise to a workout with reps/sets/duration | 201 | 404, 422 |

### Example requests

```bash
# Create an exercise
curl -X POST localhost:5555/exercises \
  -H "Content-Type: application/json" \
  -d '{"name": "Squat", "category": "strength", "equipment_needed": false}'

# Create a workout
curl -X POST localhost:5555/workouts \
  -H "Content-Type: application/json" \
  -d '{"date": "2026-07-20", "duration_minutes": 45, "notes": "Leg day"}'

# Add exercise 1 to workout 1
curl -X POST localhost:5555/workouts/1/exercises/1/workout_exercises \
  -H "Content-Type: application/json" \
  -d '{"sets": 4, "reps": 10}'
```

## Testing

Tests use an in-memory SQLite database and never touch `app.db`.

```bash
pipenv run pytest -v
```

| File | Covers |
|---|---|
| `tests/conftest.py` | Fixtures: fresh in-memory DB (`db`), Flask test client (`client`) |
| `tests/test_models.py` | Model validations, table constraints, relationships, cascade deletes |
| `tests/test_schemas.py` | Marshmallow schema validations (length, range, category, future-date) |
| `tests/test_routes.py` | All endpoints — success paths, 404s, and 422 validation errors |

**37 tests, all passing.**