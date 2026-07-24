#!/usr/bin/env python3
from datetime import date

from app import app
from models import db, Exercise, Workout, WorkoutExercise

with app.app_context():
    print("Clearing existing data...")
    WorkoutExercise.query.delete()
    Workout.query.delete()
    Exercise.query.delete()
    db.session.commit()

    print("Seeding exercises...")
    push_up = Exercise(name="Push Up", category="strength", equipment_needed=False)
    squat = Exercise(name="Squat", category="strength", equipment_needed=False)
    bench_press = Exercise(name="Bench Press", category="strength", equipment_needed=True)
    running = Exercise(name="Running", category="cardio", equipment_needed=False)
    cycling = Exercise(name="Cycling", category="cardio", equipment_needed=True)
    hamstring_stretch = Exercise(
        name="Hamstring Stretch", category="flexibility", equipment_needed=False
    )

    exercises = [push_up, squat, bench_press, running, cycling, hamstring_stretch]
    db.session.add_all(exercises)
    db.session.commit()

    print("Seeding workouts...")
    leg_day = Workout(date=date(2026, 7, 20), duration_minutes=45, notes="Leg day, felt strong.")
    upper_body = Workout(
        date=date(2026, 7, 21), duration_minutes=30, notes="Quick upper body session."
    )
    cardio_day = Workout(date=date(2026, 7, 22), duration_minutes=60, notes="Easy cardio + stretch.")

    workouts = [leg_day, upper_body, cardio_day]
    db.session.add_all(workouts)
    db.session.commit()

    print("Linking exercises to workouts...")
    workout_exercises = [
        WorkoutExercise(workout=leg_day, exercise=squat, sets=4, reps=10),
        WorkoutExercise(workout=leg_day, exercise=hamstring_stretch, duration_seconds=120),
        WorkoutExercise(workout=upper_body, exercise=push_up, sets=3, reps=15),
        WorkoutExercise(workout=upper_body, exercise=bench_press, sets=4, reps=8),
        WorkoutExercise(workout=cardio_day, exercise=running, duration_seconds=1800),
        WorkoutExercise(workout=cardio_day, exercise=cycling, duration_seconds=900),
        WorkoutExercise(workout=cardio_day, exercise=hamstring_stretch, duration_seconds=180),
    ]
    db.session.add_all(workout_exercises)
    db.session.commit()

    print("Done seeding!")