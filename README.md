# 🚀 FastAPI User Management API

## 📌 Overview

This project is a backend API built using **FastAPI**, **PostgreSQL**, and **Docker**.
It provides a structured and scalable foundation for handling user-related operations such as creation, retrieval, and deletion.

The goal of this project is to demonstrate:

* Clean backend architecture
* RESTful API design
* Containerized development using Docker
* Database integration with PostgreSQL

---

## 🧱 Tech Stack

* **Backend Framework:** FastAPI
* **Database:** PostgreSQL
* **ORM:** SQLAlchemy
* **Containerization:** Docker & Docker Compose
* **Validation:** Pydantic

---

## 📂 Project Structure

```
backend/
│
├── app/
│   ├── api/
│   │   └── routes/        # API endpoints (user routes, etc.)
│   ├── core/              # Core configs (database connection, settings)
│   ├── models/            # SQLAlchemy models
│   ├── schemas/           # Pydantic schemas (request/response validation)
│   ├── crud/              # Database operations (business logic)
│   └── deps/              # Dependencies (e.g., DB session)
│
├── main.py                # Entry point of the application
│
docker-compose.yml         # Multi-container setup
README.md
.gitignore
```

---

## ⚙️ Getting Started

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd <your-repo-name>
```

---

### 2. Set Up Environment Variables

Create a `.env` file in the `backend/` directory:

```env
DATABASE_URL=postgresql://user:password@db:5432/dbname
```

> ⚠️ Note: `.env` is ignored by Git for security reasons.

---

### 3. Run the Application (Docker)

```bash
docker-compose up --build
```

---

### 4. Access the API

* Swagger Docs: http://localhost:8000/docs
* ReDoc Docs: http://localhost:8000/redoc

---

## 📡 API Endpoints

### 👤 User Routes

| Method | Endpoint             | Description        |
| ------ | -------------------- | ------------------ |
| POST   | `/users/create_user` | Create a new user  |
| GET    | `/users/get_users`   | Retrieve all users |
| UPDATE | `/users/update_user` | Update a user      |
| DELETE | `/users/delete_user` | Delete a user      |

---

## 🧪 Testing the API

You can test the API using:

* Swagger UI (`/docs`)
* Postman
* Any API client

### Example Request (Create User)

```json
{
  "name": "shekinah",
  "email": "shekinahl@mip.co.za",
  "password": "12345",
  "role": "main"
}
```

---

## 🧠 Key Concepts Implemented

* **Layered Architecture**

  * Routes → Handle HTTP requests
  * CRUD → Business logic
  * Models → Database structure
  * Schemas → Data validation

* **Dependency Injection**

  * Database sessions managed via `Depends`

* **Data Validation**

  * Request and response validation using Pydantic

* **Containerization**

  * Application and database run in isolated containers

---

## ⚠️ Important Notes

* The database service may take a few seconds to start initially.
* Ensure Docker is running before starting the application.
* Do not commit `.env` files or sensitive credentials.

---

## 🚀 Future Improvements

* 🔐 JWT Authentication & Authorization
* 📄 Pagination & Filtering
* 🧪 Unit & Integration Testing
* 🌐 Deployment (AWS / Docker Hub)
* 📊 Logging & Monitoring

---

## 👨‍💻 Author

**Shekinah**
Junior Software Engineer | Backend Developer

---

## ⭐ Acknowledgements

This project was built as part of a learning journey to master backend development, API design, and scalable system architecture.
