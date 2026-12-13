from models import db, WorkoutExercise


def make_workout(client):
    res = client.post('/workouts', json={
        'date': '2026-12-01', 'duration_minutes': 30, 'notes': 'test'})
    return res.get_json()['id']


def make_exercise(client, name='Squat'):
    res = client.post('/exercises', json={
        'name': name, 'category': 'Strength', 'equipment_needed': True})
    return res.get_json()['id']


def test_create_and_list_workouts(client):
    res = client.post('/workouts', json={'date': '2026-12-01', 'duration_minutes': 30})
    assert res.status_code == 201
    res = client.get('/workouts')
    assert len(res.get_json()) == 1


def test_create_workout_bad_duration(client):
    res = client.post('/workouts', json={'date': '2026-12-01', 'duration_minutes': -5})
    assert res.status_code == 400


def test_create_workout_missing_date(client):
    res = client.post('/workouts', json={'duration_minutes': 30})
    assert res.status_code == 400


def test_get_workout_not_found(client):
    assert client.get('/workouts/999').status_code == 404


def test_create_exercise_and_duplicate(client):
    assert client.post('/exercises', json={'name': 'Squat', 'category': 'Strength'}).status_code == 201
    assert client.post('/exercises', json={'name': 'Squat', 'category': 'Strength'}).status_code == 400


def test_add_exercise_to_workout_and_view(client):
    workout_id = make_workout(client)
    exercise_id = make_exercise(client)
    url = f'/workouts/{workout_id}/exercises/{exercise_id}/workout_exercises'
    res = client.post(url, json={'reps': 10, 'sets': 3})
    assert res.status_code == 201

    workout = client.get(f'/workouts/{workout_id}').get_json()
    assert workout['workout_exercises'][0]['reps'] == 10
    assert workout['workout_exercises'][0]['exercise']['name'] == 'Squat'

    exercise = client.get(f'/exercises/{exercise_id}').get_json()
    assert exercise['workout_exercises'][0]['workout']['id'] == workout_id


def test_add_exercise_needs_some_data(client):
    workout_id = make_workout(client)
    exercise_id = make_exercise(client)
    url = f'/workouts/{workout_id}/exercises/{exercise_id}/workout_exercises'
    assert client.post(url, json={}).status_code == 400


def test_add_exercise_missing_workout(client):
    exercise_id = make_exercise(client)
    url = f'/workouts/999/exercises/{exercise_id}/workout_exercises'
    assert client.post(url, json={'reps': 5}).status_code == 404


def test_delete_workout_removes_join_rows(client):
    workout_id = make_workout(client)
    exercise_id = make_exercise(client)
    client.post(f'/workouts/{workout_id}/exercises/{exercise_id}/workout_exercises',
                json={'reps': 5})
    assert client.delete(f'/workouts/{workout_id}').status_code == 200
    assert WorkoutExercise.query.count() == 0
    assert client.get(f'/workouts/{workout_id}').status_code == 404


def test_delete_exercise(client):
    exercise_id = make_exercise(client)
    assert client.delete(f'/exercises/{exercise_id}').status_code == 200
    assert client.delete(f'/exercises/{exercise_id}').status_code == 404
