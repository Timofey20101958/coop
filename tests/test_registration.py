import pytest
import sqlite3
import os
from registration.registration import create_db, add_user, authenticate_user, display_users

@pytest.fixture(scope="module")
def setup_database():
    """Фикстура для настройки базы данных перед тестами и её очистки после."""
    create_db()
    yield
    try:
        os.remove('users.db')
    except PermissionError:
        pass

@pytest.fixture
def connection():
    """Фикстура для получения соединения с базой данных и его закрытия после теста."""
    conn = sqlite3.connect('users.db')
    yield conn
    conn.close()


def test_create_db(setup_database, connection):
    """Тест создания базы данных и таблицы пользователей."""
    cursor = connection.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users';")
    table_exists = cursor.fetchone()
    assert table_exists, "Таблица 'users' должна существовать в базе данных."

def test_add_new_user(setup_database, connection):
    """Тест добавления нового пользователя."""
    add_user('testuser', 'testuser@example.com', 'password123')
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE username='testuser';")
    user = cursor.fetchone()
    assert user, "Пользователь должен быть добавлен в базу данных."

# Возможные варианты тестов:
"""
Тест добавления пользователя с существующим логином.
Тест успешной аутентификации пользователя.
Тест аутентификации несуществующего пользователя.
Тест аутентификации пользователя с неправильным паролем.
Тест отображения списка пользователей.
"""

def test_add_existing_user(setup_database, connection):
    """Тест добавления пользователя с существующим логином (проверка обработки IntegrityError)."""
    # Сначала добавляем пользователя
    add_user('testuser', 'testuser@example.com', 'password123')
    # Пытаемся добавить того же пользователя снова
    result = add_user('testuser', 'another@example.com', 'anotherpassword')
    assert not result, "Функция должна вернуть False при попытке добавить пользователя с существующим логином."

def test_authenticate_success(setup_database, connection):
    """Тест успешной аутентификации пользователя."""
    add_user('testuser', 'testuser@example.com', 'password123')
    is_authenticated = authenticate_user('testuser', 'password123')
    assert is_authenticated, "Аутентификация должна быть успешной при верных логине и пароле."

def test_authenticate_nonexistent_user(setup_database, connection):
    """Тест аутентификации несуществующего пользователя."""
    is_authenticated = authenticate_user('nonexistent', 'password123')
    assert not is_authenticated, "Аутентификация должна завершиться неудачей для несуществующего пользователя."

def test_authenticate_wrong_password(setup_database, connection):
    """Тест аутентификации пользователя с неправильным паролем."""
    add_user('testuser', 'testuser@example.com', 'password123')
    is_authenticated = authenticate_user('testuser', 'wrongpassword')
    assert not is_authenticated, "Аутентификация должна завершиться неудачей при неверном пароле."

def test_display_users(setup_database, connection, capsys):
    """Тест отображения списка пользователей (проверка вывода в консоль)."""
    add_user('testuser1', 'user1@example.com', 'pass1')
    add_user('testuser2', 'user2@example.com', 'pass2')
    
    display_users()
    
    captured = capsys.readouterr()
    output = captured.out
    
    assert 'Логин: testuser1' in output, "Вывод должен содержать информацию о первом пользователе."
    assert 'Логин: testuser2' in output, "Вывод должен содержать информацию о втором пользователе."
    assert 'Электронная почта: user1@example.com' in output, "Вывод должен содержать email первого пользователя."
    assert 'Электронная почта: user2@example.com' in output, "Вывод должен содержать email второго пользователя."