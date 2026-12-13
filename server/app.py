import os
from flask import Flask, request, jsonify
from flask_migrate import Migrate
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError

from models import *

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URI', 'sqlite:///app.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

migrate = Migrate(app, db)
db.init_app(app)

DB_ERROR = 'Could not save. It may already exist or break a table rule.'


# ---------- WORKOUTS ----------

@app.route('/workouts', methods=['GET'])
def get_workouts():
    workouts = Workout.query.all()
    return jsonify(WorkoutSchema(many=True).dump(workouts)), 200


@app.route('/workouts/<int:id>', methods=['GET'])
def get_workout(id):
    workout = db.session.get(Workout, id)
    if not workout:
        return jsonify({'error': 'Workout not found'}), 404
    return jsonify(WorkoutDetailSchema().dump(workout)), 200


@app.route('/workouts', methods=['POST'])
def create_workout():
    json_data = request.get_json(silent=True) or {}
    try:
        data = WorkoutSchema().load(json_data)
        workout = Workout(**data)
        db.session.add(workout)
        db.session.commit()
    except ValidationError as err:
        return jsonify({'errors': err.messages}), 400
    except ValueError as err:
        db.session.rollback()
        return jsonify({'errors': [str(err)]}), 400
    except IntegrityError:
        db.session.rollback()
        return jsonify({'errors': [DB_ERROR]}), 400
    return jsonify(WorkoutSchema().dump(workout)), 201


@app.route('/workouts/<int:id>', methods=['DELETE'])
def delete_workout(id):
    workout = db.session.get(Workout, id)
    if not workout:
        return jsonify({'error': 'Workout not found'}), 404
    # its workout_exercises get deleted too (cascade)
    db.session.delete(workout)
    db.session.commit()
    return jsonify({'message': 'Workout deleted'}), 200


# ---------- EXERCISES ----------

@app.route('/exercises', methods=['GET'])
def get_exercises():
    exercises = Exercise.query.all()
    return jsonify(ExerciseSchema(many=True).dump(exercises)), 200


@app.route('/exercises/<int:id>', methods=['GET'])
def get_exercise(id):
    exercise = db.session.get(Exercise, id)
    if not exercise:
        return jsonify({'error': 'Exercise not found'}), 404
    return jsonify(ExerciseDetailSchema().dump(exercise)), 200


@app.route('/exercises', methods=['POST'])
def create_exercise():
    json_data = request.get_json(silent=True) or {}
    try:
        data = ExerciseSchema().load(json_data)
        exercise = Exercise(**data)
        db.session.add(exercise)
        db.session.commit()
    except ValidationError as err:
        return jsonify({'errors': err.messages}), 400
    except ValueError as err:
        db.session.rollback()
        return jsonify({'errors': [str(err)]}), 400
    except IntegrityError:
        db.session.rollback()
        return jsonify({'errors': [DB_ERROR]}), 400
    return jsonify(ExerciseSchema().dump(exercise)), 201


@app.route('/exercises/<int:id>', methods=['DELETE'])
def delete_exercise(id):
    exercise = db.session.get(Exercise, id)
    if not exercise:
        return jsonify({'error': 'Exercise not found'}), 404
    db.session.delete(exercise)
    db.session.commit()
    return jsonify({'message': 'Exercise deleted'}), 200


# ---------- ADD EXERCISE TO WORKOUT ----------

@app.route('/workouts/<int:workout_id>/exercises/<int:exercise_id>/workout_exercises',
           methods=['POST'])
def add_exercise_to_workout(workout_id, exercise_id):
    workout = db.session.get(Workout, workout_id)
    exercise = db.session.get(Exercise, exercise_id)
    if not workout:
        return jsonify({'error': 'Workout not found'}), 404
    if not exercise:
        return jsonify({'error': 'Exercise not found'}), 404

    json_data = request.get_json(silent=True) or {}
    try:
        data = WorkoutExerciseSchema().load(json_data)
        workout_exercise = WorkoutExercise(
            workout_id=workout_id, exercise_id=exercise_id, **data)
        db.session.add(workout_exercise)
        db.session.commit()
    except ValidationError as err:
        return jsonify({'errors': err.messages}), 400
    except ValueError as err:
        db.session.rollback()
        return jsonify({'errors': [str(err)]}), 400
    except IntegrityError:
        db.session.rollback()
        return jsonify({'errors': ['That exercise is already in this workout']}), 400
    return jsonify(WorkoutExerciseSchema().dump(workout_exercise)), 201


if __name__ == '__main__':
    app.run(port=5555, debug=True)
