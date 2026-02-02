# Educational Platform – Web Application with FastAPI & Flask

## Overview
This project consists of a full-stack web application for an online programming academy. It includes a RESTful API developed with FastAPI, a web application built with Flask as the user interface, and a relational database for data persistence. The system supports user management, course management, enrollments, role-based access control, and system activity logging.

The project demonstrates backend–frontend integration, API consumption, database design, authentication, and authorization mechanisms.

---

## Architecture
The application is structured into three main components:

- **Backend API**: FastAPI-based REST API responsible for business logic and database access.
- **Frontend Web App**: Flask application that renders HTML templates and consumes the API.
- **Database**: Relational database designed using a normalized schema.

---

## Backend API (FastAPI)
The backend API manages users, courses, enrollments, and system logs.

### Key Features
- RESTful endpoints for users and courses
- Data validation with Pydantic models
- Password hashing using SHA-256
- Token-based authentication
- Automatic interactive documentation via Swagger UI

### Main Endpoints
- `GET /users`, `GET /users/{id}`, `POST /users`
- `GET /courses`, `GET /courses/{id}`, `POST /courses`
- Course filtering by availability
- Assignment of professors to courses

---

## Frontend Application (Flask)
The frontend application acts as the user interface and consumes the backend API.

### Key Functionalities
- User registration and authentication
- Session and cookie management
- Course listing and course detail views
- User enrollment and course management
- Role-based access control (user, admin, super admin)

### Role-Based Views
- **User**: browse courses, enroll, manage profile
- **Admin**: manage courses, assign professors
- **Super Admin**: manage users, roles, system logs, and platform statistics

---

## Database Design
The database follows a relational model and includes the following main tables:
- `users`
- `usu_rol`
- `courses`
- `inscriptions`
- `system_logs`

The schema supports role-based permissions, many-to-many relationships between users and courses, and full system traceability through logs.

---

## Security
- Passwords are hashed using SHA-256
- Credentials are managed through environment variables
- Protected routes enforce role-based access control
- System activity is recorded in logs for auditing purposes

---

## Technologies Used
- Python
- FastAPI
- Flask
- SQL (MySQL)
- Pydantic
- HTML, CSS, Bootstrap
- Docker (database environment)
- REST APIs

---

## Academic Context
This repository originates from an academic project. The implementation reflects a complete end-to-end development process, including backend, frontend, database design, and security considerations.

---

## Author
**Lorenzo Ferrer de Oya**  
Data Science and Artificial Intelligence Engineer
