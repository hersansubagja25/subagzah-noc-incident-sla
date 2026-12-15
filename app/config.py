import os

BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "subagzah-dev-key-change-me")
    SQLALCHEMY_DATABASE_URI = (
        f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'noc_incident.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
