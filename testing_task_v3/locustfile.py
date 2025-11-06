from locust import HttpUser, task, between
import random

class WebsiteUser(HttpUser):
    wait_time = between(1, 3)

    # Сценарии stress testing
    @task(3)
    def view_home(self):
        self.client.get("/")

    @task(2)
    def view_about(self):
        self.client.get("/about")

    @task(2)
    def get_todos(self):
        self.client.get("/api/todos")

    @task(1)
    def get_todo_detail(self):
        todo_id = random.randint(1, 10)
        self.client.get(f"/api/todos/{todo_id}")

    @task(2)
    def login(self):
        self.client.post("/api/login", json={"username": "user1", "password": "password123"})

    @task(1)
    def register(self):
        user_id = random.randint(1000, 9999)
        self.client.post("/api/register", json={"username": f"user{user_id}", "password": "pass123"})

    @task(1)
    def create_todo(self):
        self.client.post("/api/todos", json={"title": "Task", "description": "Load test"})

    @task(1)
    def change_password(self):
        self.client.post("/api/change-password", json={"old_password": "password123", "new_password": "newpass123"})

    @task(1)
    def logout(self):
        self.client.post("/api/logout")

    @task(1)
    def random_endpoint(self):
        endpoints = ["/", "/about", "/api/todos"]
        self.client.get(random.choice(endpoints))
