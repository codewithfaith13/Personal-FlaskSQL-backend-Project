#!/usr/bin/env python3

from datetime import date
from app import app
from models import db, Exercise, Workout, WorkoutExercise

with app.app_context():
    print('Clearing old data...')
    WorkoutExercise.query.delete()
    Workout.query.delete()
    Exercise.query.delete()

    print('Adding exercises...')
    squat = Exercise(name='Squat', category='Strength', equipment_needed=True)
    pushup = Exercise(name='Push-up', category='Strength', equipment_needed=False)
    plank = Exercise(name='Plank', category='Core', equipment_needed=False)
    running = Exercise(name='Running', category='Cardio', equipment_needed=False)
    db.session.add_all([squat, pushup, plank, running])

    print('Adding workouts...')
    w1 = Workout(date=date(2026, 12, 1), duration_minutes=45, notes='Leg day')
    w2 = Workout(date=date(2026, 12, 3), duration_minutes=30, notes='Quick morning workout')
    w3 = Workout(date=date(2026, 12, 5), duration_minutes=60, notes='Full body')
    db.session.add_all([w1, w2, w3])
    db.session.commit()

    print('Adding workout exercises...')
    db.session.add_all([
        WorkoutExercise(workout_id=w1.id, exercise_id=squat.id, reps=10, sets=4),
        WorkoutExercise(workout_id=w1.id, exercise_id=plank.id, duration_seconds=60, sets=3),
        WorkoutExercise(workout_id=w2.id, exercise_id=running.id, duration_seconds=1200),
        WorkoutExercise(workout_id=w2.id, exercise_id=pushup.id, reps=15, sets=3),
        WorkoutExercise(workout_id=w3.id, exercise_id=squat.id, reps=8, sets=5),
        WorkoutExercise(workout_id=w3.id, exercise_id=pushup.id, reps=20, sets=3),
    ])
    db.session.commit()

    print('Done seeding!')
