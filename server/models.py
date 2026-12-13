from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import validates
from sqlalchemy.ext.associationproxy import association_proxy
from marshmallow import Schema, fields, validate, validates_schema, ValidationError

db = SQLAlchemy()


# ---------- MODELS ----------

class Exercise(db.Model):
    __tablename__ = 'exercises'

    # table constraints
    __table_args__ = (
        db.CheckConstraint('length(name) > 0', name='ck_exercise_name_not_empty'),
    )

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    category = db.Column(db.String(50), nullable=False)
    equipment_needed = db.Column(db.Boolean, nullable=False, default=False)

    # exercise has many workout_exercises, and many workouts through them
    workout_exercises = db.relationship(
        'WorkoutExercise', back_populates='exercise', cascade='all, delete-orphan')
    workouts = association_proxy('workout_exercises', 'workout')

    @validates('name')
    def validate_name(self, key, value):
        if not value or not value.strip():
            raise ValueError('Exercise name cannot be empty')
        return value.strip()

    @validates('category')
    def validate_category(self, key, value):
        if not value or not value.strip():
            raise ValueError('Category cannot be empty')
        return value.strip()


class Workout(db.Model):
    __tablename__ = 'workouts'

    __table_args__ = (
        db.CheckConstraint('duration_minutes > 0', name='ck_workout_duration_positive'),
    )

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text)

    # workout has many workout_exercises, and many exercises through them
    workout_exercises = db.relationship(
        'WorkoutExercise', back_populates='workout', cascade='all, delete-orphan')
    exercises = association_proxy('workout_exercises', 'exercise')

    @validates('duration_minutes')
    def validate_duration(self, key, value):
        if value is None or value <= 0:
            raise ValueError('duration_minutes must be greater than 0')
        return value


class WorkoutExercise(db.Model):
    __tablename__ = 'workout_exercises'

    __table_args__ = (
        db.UniqueConstraint('workout_id', 'exercise_id', name='uq_workout_exercise'),
        db.CheckConstraint('reps IS NULL OR reps > 0', name='ck_we_reps_positive'),
        db.CheckConstraint('sets IS NULL OR sets > 0', name='ck_we_sets_positive'),
        db.CheckConstraint('duration_seconds IS NULL OR duration_seconds > 0',
                           name='ck_we_seconds_positive'),
    )

    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(db.Integer, db.ForeignKey('workouts.id'), nullable=False)
    exercise_id = db.Column(db.Integer, db.ForeignKey('exercises.id'), nullable=False)
    reps = db.Column(db.Integer)
    sets = db.Column(db.Integer)
    duration_seconds = db.Column(db.Integer)

    # belongs to a workout and an exercise
    workout = db.relationship('Workout', back_populates='workout_exercises')
    exercise = db.relationship('Exercise', back_populates='workout_exercises')

    @validates('reps', 'sets', 'duration_seconds')
    def validate_numbers(self, key, value):
        if value is not None and value <= 0:
            raise ValueError(f'{key} must be greater than 0')
        return value


# ---------- SCHEMAS ----------

class ExerciseSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    category = fields.Str(required=True, validate=validate.Length(min=1, max=50))
    equipment_needed = fields.Bool(load_default=False)


class WorkoutSchema(Schema):
    id = fields.Int(dump_only=True)
    date = fields.Date(required=True)
    duration_minutes = fields.Int(required=True, validate=validate.Range(min=1))
    notes = fields.Str(allow_none=True)


class WorkoutExerciseSchema(Schema):
    id = fields.Int(dump_only=True)
    workout_id = fields.Int(dump_only=True)
    exercise_id = fields.Int(dump_only=True)
    reps = fields.Int(allow_none=True, validate=validate.Range(min=1))
    sets = fields.Int(allow_none=True, validate=validate.Range(min=1))
    duration_seconds = fields.Int(allow_none=True, validate=validate.Range(min=1))

    @validates_schema
    def check_something_given(self, data, **kwargs):
        # need at least one of reps / sets / duration_seconds
        if (data.get('reps') is None and data.get('sets') is None
                and data.get('duration_seconds') is None):
            raise ValidationError('Give at least one of reps, sets or duration_seconds')


# used when showing a workout (its exercises + reps/sets/duration)
class WorkoutExerciseWithExerciseSchema(Schema):
    id = fields.Int()
    reps = fields.Int()
    sets = fields.Int()
    duration_seconds = fields.Int()
    exercise = fields.Nested(ExerciseSchema)


# used when showing an exercise (its workouts)
class WorkoutExerciseWithWorkoutSchema(Schema):
    id = fields.Int()
    reps = fields.Int()
    sets = fields.Int()
    duration_seconds = fields.Int()
    workout = fields.Nested(WorkoutSchema)


class WorkoutDetailSchema(WorkoutSchema):
    workout_exercises = fields.List(fields.Nested(WorkoutExerciseWithExerciseSchema))


class ExerciseDetailSchema(ExerciseSchema):
    workout_exercises = fields.List(fields.Nested(WorkoutExerciseWithWorkoutSchema))
