import os
import sys
import pytest

# use a throwaway in-memory database for tests
os.environ['DATABASE_URI'] = 'sqlite:///:memory:'
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app import app
from models import db


@pytest.fixture
def client():
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()
