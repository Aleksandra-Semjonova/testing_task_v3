import pytest
import os
import tempfile
from app import app, init_db, DB_PATH

@pytest.fixture
def test_client():
    fd, temp_db = tempfile.mkstemp()
    app.config['TESTING'] = True
    global DB_PATH
    DB_PATH = temp_db
    init_db()

    with app.test_client() as client:
        yield client

    os.close(fd)
    os.unlink(temp_db)

def api_register(client, user, pwd):
    return client.post('/api/register', json={'username': user, 'password': pwd})

def api_login(client, user, pwd):
    return client.post('/api/login', json={'username': user, 'password': pwd})

def api_update_password(client, old_pwd, new_pwd):
    return client.post('/api/change-password', json={'old_password': old_pwd, 'new_password': new_pwd})

def api_add_task(client, title, details=''):
    return client.post('/api/todos', json={'title': title, 'description': details})

def api_remove_task(client, task_id):
    return client.delete(f'/api/todos/{task_id}')

def test_user_registration_and_authentication(test_client):
    res = api_register(test_client, 'tester1', 'pass123')
    assert res.status_code == 200
    data = res.get_json()
    assert data['success'] is True

    # Попытка зарегистрировать того же пользователя повторно
    res = api_register(test_client, 'tester1', 'pass123')
    data = res.get_json()
    assert data['success'] is False

    res = api_login(test_client, 'tester1', 'pass123')
    data = res.get_json()
    assert data['success'] is True

    res = api_login(test_client, 'tester1', 'badpass')
    data = res.get_json()
    assert data['success'] is False

def test_password_change_procedure(test_client):
    api_register(test_client, 'tester2', 'oldpass')
    api_login(test_client, 'tester2', 'oldpass')

    res = api_update_password(test_client, 'oldpass', 'newpass')
    data = res.get_json()
    assert data['success'] is True

    test_client.post('/api/logout')
    res = api_login(test_client, 'tester2', 'oldpass')
    data = res.get_json()
    assert data['success'] is False

    res = api_login(test_client, 'tester2', 'newpass')
    data = res.get_json()
    assert data['success'] is True

def test_task_creation_and_deletion(test_client):
    api_register(test_client, 'tester3', 'mypassword')
    api_login(test_client, 'tester3', 'mypassword')

    res = api_add_task(test_client, 'Test Task', 'Task details here')
    data = res.get_json()
    assert data['success'] is True

    res = test_client.get('/api/todos')
    data = res.get_json()
    assert len(data['todos']) == 1
    task_id = data['todos'][0]['id']

    res = api_remove_task(test_client, task_id)
    data = res.get_json()
    assert data['success'] is True

    res = test_client.get('/api/todos')
    data = res.get_json()
    assert len(data['todos']) == 0
