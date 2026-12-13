import pytest
from datetime import date
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from models import db, Exercise, Workout, WorkoutExercise


# model validations
def test_exercise_empty_name_rejected():
    with pytest.raises(ValueError):
        Exercise(name='', category='Strength')


def test_workout_negative_duration_rejected():
    with pytest.raises(ValueError):
        Workout(date=date(2026, 12, 1), duration_minutes=-5)


def test_workout_exercise_zero_reps_rejected():
    with pytest.raises(ValueError):
        WorkoutExercise(workout_id=1, exercise_id=1, reps=0)


# table constraints
def test_duplicate_exercise_name_rejected(client):
    db.session.add(Exercise(name='Squat', category='Strength'))
    db.session.commit()
    db.session.add(Exercise(name='Squat', category='Strength'))
    with pytest.raises(IntegrityError):
        db.session.commit()
    db.session.rollback()


def test_check_constraint_blocks_bad_duration(client):
    # raw sql skips the model validation, so the database itself must say no
    with pytest.raises(IntegrityError):
        db.session.execute(text(
            "INSERT INTO workouts (date, duration_minutes) VALUES ('2026-12-01', -5)"))
        db.session.commit()
    db.session.rollback()


def test_same_exercise_twice_in_workout_rejected(client):
    workout = Workout(date=date(2026, 12, 1), duration_minutes=30)
    exercise = Exercise(name='Plank', category='Core')
    db.session.add_all([workout, exercise])
    db.session.commit()
    db.session.add(WorkoutExercise(workout_id=workout.id, exercise_id=exercise.id, reps=5))
    db.session.commit()
    db.session.add(WorkoutExercise(workout_id=workout.id, exercise_id=exercise.id, reps=6))
    with pytest.raises(IntegrityError):
        db.session.commit()
    db.session.rollback()


# relationships
def test_workout_has_exercises_through_join(client):
    workout = Workout(date=date(2026, 12, 1), duration_minutes=30)
    exercise = Exercise(name='Plank', category='Core')
    db.session.add_all([workout, exercise])
    db.session.commit()
    db.session.add(WorkoutExercise(workout_id=workout.id, exercise_id=exercise.id, sets=3))
    db.session.commit()
    assert exercise in workout.exercises
    assert workout in exercise.workouts
