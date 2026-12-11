import pytest
from app import create_app
from app.extensions import db as _db

@pytest.fixture
def app():
    # Создаем приложение с тестовой конфигурацией
    app = create_app()
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:", # База в оперативной памяти
        "WTF_CSRF_ENABLED": False, # Отключаем CSRF для удобства тестов форм
    })

    with app.app_context():
        _db.create_all() # Создаем таблицы
        yield app
        _db.drop_all() # Удаляем после тестов

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def runner(app):
    return app.test_cli_runner()