import os
import socket
import pytest
from app import create_app
from app.config import TestingConfig


def is_mysql_available() -> bool:
    host = os.getenv("MYSQL_HOST", "localhost")
    port = int(os.getenv("MYSQL_PORT", "3306"))
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(1.0)
    try:
        return sock.connect_ex((host, port)) == 0
    finally:
        sock.close()


def pytest_configure(config):
    config.addinivalue_line(
        "markers",
        "mysql: mark test as requiring a live MySQL server connection",
    )


@pytest.fixture
def app():
    application = create_app(TestingConfig)
    return application


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def mysql_required():
    if not is_mysql_available():
        pytest.skip("Pending MySQL setup: MySQL server is not reachable on localhost:3306.")


@pytest.fixture
def mysql_db(mysql_required, app):
    import pymysql
    from app.extensions import db

    host = os.getenv("MYSQL_HOST", "localhost")
    port = int(os.getenv("MYSQL_PORT", "3306"))
    user = os.getenv("MYSQL_USER", "root")
    password = os.getenv("MYSQL_PASSWORD", "")
    test_db = os.getenv("TEST_MYSQL_DATABASE", "fleetflow_test")

    conn = pymysql.connect(host=host, port=port, user=user, password=password)
    with conn.cursor() as cur:
        cur.execute(
            f"CREATE DATABASE IF NOT EXISTS `{test_db}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
    conn.commit()
    conn.close()

    with app.app_context():
        db.drop_all()
        db.create_all()
        yield db
        db.session.remove()
        db.drop_all()
