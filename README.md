# Workout Application Backend

A RESTful API built with Flask and SQLAlchemy for logging workouts and the exercises done in them. Each exercise added to a workout stores its own reps, sets and duration, so the same exercise can be done differently from one workout to the next. Built for the Moringa School Flask SQLAlchemy summative lab.

## Features

- Create, view and delete workouts
- Create, view and delete exercises
- Add an exercise to a workout with reps, sets and duration
- Deleting a workout or exercise also removes its linked workout exercises
- Validation at the table, model and schema level with clear JSON errors
- Seed script and automated tests

## Tech Stack

Python 3, Flask, Flask-SQLAlchemy, Flask-Migrate, Marshmallow, SQLite, Pytest, Pipenv

## Project Structure

```
Personal-FlaskSQL-backend-Project/
├── Pipfile
├── README.md
└── server/
    ├── app.py          # Flask app and routes
    ├── models.py       # Models and Marshmallow schemas
    ├── seed.py         # Resets and seeds example data
    ├── migrations/     # Database migrations
    └── tests/          # Model and endpoint tests
```

## Data Model

| Model | Fields |
|-------|--------|
| Exercise | `id`, `name`, `category`, `equipment_needed` |
| Workout | `id`, `date`, `duration_minutes`, `notes` |
| WorkoutExercise (join table) | `id`, `workout_id`, `exercise_id`, `reps`, `sets`, `duration_seconds` |

A workout has many exercises through workout exercises, and an exercise has many workouts through workout exercises.

## Installation

Requires Python 3.10+, Git and [Pipenv](https://pipenv.pypa.io/).

```bash
git clone https://github.com/codewithfaith13/Personal-FlaskSQL-backend-Project.git
cd Personal-FlaskSQL-backend-Project
pipenv install
pipenv shell
cd server
flask db upgrade head
python seed.py
```

You can run `python seed.py` again at any time to reset the data.

## Run

From the `server/` folder:

```bash
flask run --port 5555
```

The API runs at `http://127.0.0.1:5555`.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/workouts` | List all workouts |
| GET | `/workouts/<id>` | Show a workout with its exercises, reps, sets and duration |
| POST | `/workouts` | Create a workout (`date`, `duration_minutes`, `notes`) |
| DELETE | `/workouts/<id>` | Delete a workout and its linked workout exercises |
| GET | `/exercises` | List all exercises |
| GET | `/exercises/<id>` | Show an exercise with the workouts it appears in |
| POST | `/exercises` | Create an exercise (`name`, `category`, `equipment_needed`) |
| DELETE | `/exercises/<id>` | Delete an exercise and its linked workout exercises |
| POST | `/workouts/<workout_id>/exercises/<exercise_id>/workout_exercises` | Add an exercise to a workout (`reps`, `sets`, `duration_seconds`) |

Successful creates return `201`. Invalid data returns `400` with an `errors` message, and missing records return `404`.

## Example Request

```bash
curl -X POST http://127.0.0.1:5555/workouts/1/exercises/4/workout_exercises \
  -H "Content-Type: application/json" \
  -d '{"reps": 12, "sets": 3}'
```

Invalid data, such as a negative duration, returns a `400`:

```json
{"errors": {"duration_minutes": ["Must be greater than or equal to 1."]}}
```

## Validations

- **Table constraints:** unique exercise name, NOT NULL columns, duration, reps, sets and seconds must be above 0, and an exercise cannot be added to the same workout twice
- **Model validations:** exercise name and category cannot be blank, and duration, reps, sets and seconds must be above 0
- **Schema validations:** required fields, length limits, minimum values, valid date format, and at least one of reps, sets or duration when adding an exercise to a workout

## Tests

From the `server/` folder:

```bash
python -m pytest -v
```

The tests use a temporary in-memory database, so your real data is never touched.

## Author

Faith ([@codewithfaith13](https://github.com/codewithfaith13))
