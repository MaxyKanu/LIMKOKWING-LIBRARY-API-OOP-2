# Limkokwing University Library API

## PROG315 - Object-Oriented Programming 2
### Individual Assignment: Basic API Structure with Open-Software

---


5.4 README.md Conten

## 📚 Project Information

| Field | Details |
|-------|---------|
| **Course** | PROG315 - Object-Oriented Programming 2 |
| **Semester** | March 2026 - July 2026 |
| **Assignment** | Basic API Structure with Open-Software |
| **Student Name** | MOMOH KANU |
| **Student ID** | [905005349] |
| **Examiner** | Amandus Benjamin Coker |

---

## 🔄 API Versioning

This API implements **URL Path Versioning** with the `/v1` prefix.

### What Does `/v1` Mean?

The `/v1` in the URL stands for **Version 1** of the API. It indicates that this is the first released version of the library API. This is a professional REST API design pattern that enables:

- **Backward Compatibility**: Future updates (v2, v3) won't break existing applications
- **Graceful Evolution**: The API can grow while supporting older clients
- **Professional Standards**: Follows industry best practices

### Where Is `/v1` Defined?

The `/v1` prefix is defined directly in the route decorators in `main.py`:

```python
@app.get("/api/v1/books")                    # /v1 is part of the URL string
@app.post("/api/v1/borrow")                  # /v1 is part of the URL string
@app.post("/api/v1/return")                  # /v1 is part of the URL string
@app.get("/api/v1/users/{user_id}/overdue")  # /v1 is part of the URL string

---
---

## 🎯 Project Description


Project Description:
This project implements a RESTful API for the Limkokwing University Library system. The API enables users to search for books by title, author, or category; borrow and return books with automatic due date assignment; and track overdue items with fine calculation at Le 5.00 per day. The system handles multiple concurrent requests using Python's asynchronous programming features and implements concurrency control via asyncio.Lock to prevent race conditions. The project demonstrates key Object-Oriented Programming principles including encapsulation, type safety through Pydantic models, and professional API design patterns such as URL path versioning.

- **Search** for books by title, author, or category
- **Borrow** books with automatic due date assignment
- **Return** books with automated overdue fine calculation
- **Track** overdue books and accumulated fines per user
- **Handle** multiple simultaneous requests safely using asynchronous programming

The system is built with **FastAPI** (Python) and demonstrates key Object-Oriented Programming principles including encapsulation, type safety, and concurrent request handling.

---

## 🚀 Features

| Feature | Description |
|---------|-------------|
| 🔍 **Book Search** | Filter books by title, author, or category with case-insensitive partial matching |
| 📖 **Borrow System** | Thread-safe borrowing with race condition protection using `asyncio.Lock` |
| 🔄 **Return Processing** | Automatic fine calculation at Le 5.00 per day overdue |
| ⏰ **Overdue Tracking** | View all overdue items and total fines per user |
| ⚡ **Async Concurrency** | Handles multiple simultaneous requests without data corruption |
| ✅ **Type Safety** | Complete type annotations using Pydantic models |
| 📝 **Auto Documentation** | Interactive Swagger UI and ReDoc automatically generated |

---

## 🛠️ Technology Stack

| Technology | Version | Purpose |
|------------|---------|---------|
| Python | 3.10+ | Core programming language |
| FastAPI | 0.115.11 | Web framework for building APIs |
| Uvicorn | 0.34.0 | ASGI server for async support |
| Pydantic | 2.10.6 | Data validation and type annotations |
| asyncio | Built-in | Concurrent request handling |

---

## 📦 Installation Guide

### Prerequisites
- Python 3.10 or higher installed on your system
- pip (Python package installer)
- Git (for cloning the repository)

### Step 1: Clone the Repository
```bash
git clone https://github.com/[YOUR_USERNAME]/limkokwing-library-api.git
cd limkokwing-library-api