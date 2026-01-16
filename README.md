# 🚀 High-Performance Notification Service

A robust, multi-channel notification delivery system built with **Django REST Framework**, **Celery**, and a premium **React** dashboard. This service handles background email processing and real-time WebSocket updates with a state-of-the-art glassmorphism design.

---

## ✨ Features

- **Multi-Channel Delivery**: Support for Email and Real-time WebSocket notifications.
- **Background Processing**: Heavy delivery tasks are offloaded to Celery workers for zero-latency user experience.
- **Real-Time Persistence**: Live status tracking (Pending → Processing → Sent/Failed) via pooling and status broadcasting.
- **Intelligent Retries**: Failed notifications can be triggered manually with a single click.
- **Premium Dashboard**: A stunning React frontend featuring:
  - Dark-mode optimized UI (Slate & Indigo palette).
  - Responsive layout (Side-by-side on desktop, stacked on mobile).
  - Interactive error reporting with hoverable alerts.
  - Glassmorphic design system.

---

## 🛠️ Tech Stack

### Backend
- **Core**: Django 5.x
- **API**: Django REST Framework (DRF)
- **Task Queue**: Celery
- **Broker**: Redis
- **Real-time**: Django Channels (WebSockets)
- **Database**: SQLite (Development) / PostgreSQL (Production ready)

### Frontend
- **Framework**: React 18 (Vite)
- **Icons**: Lucide React
- **Styling**: Vanilla CSS (Custom Design System)
- **HTTP Client**: Axios

---

## 🚦 Prerequisites

- Python 3.10+
- Node.js & npm
- Redis Server (Running on `127.0.0.1:6379`)

---

## ⚙️ Installation

### 1. Backend Setup
```bash
# Clone the repository (if applicable)
cd notification_service

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate
```

### 2. Frontend Setup
```bash
cd frontend
npm install
```

---

## 🚀 Running the Service

The application requires three separate processes to be running simultaneously:

### 1. Django API Server
```bash
python manage.py runserver
# Server will run at http://127.0.0.1:8000
```

### 2. Celery Worker (Background Tasks)
Ensure your Redis server is running first.
```bash
celery -A notification_service worker --loglevel=info --pool=solo
```

### 3. React Development Server
```bash
cd frontend
npm run dev
# Frontend will run at http://localhost:3000
```

---

## 🔗 API Documentation

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/notifications/` | List all notifications |
| `POST` | `/api/notifications/` | Create a new notification (Triggers Celery) |
| `GET` | `/api/notifications/{id}/` | Retrieve specific notification status |
| `POST` | `/api/notifications/{id}/retry/` | Manually re-trigger a failed notification |

---

## 🏗️ Architecture

1.  **Request**: Frontend sends a POST request to the DRF endpoint.
2.  **Queue**: Django saves the notification record and pushes a task to **Redis**.
3.  **Process**: The **Celery Worker** picks up the task and attempts delivery (Email/WS).
4.  **Log**: Any success or failure is logged in the database and updated in the UI.
5.  **Feedback**: The Frontend polls/listens for status changes to provide real-time feedback to the user.

---

## 🛡️ License

MIT License - Built with ❤️ for High Performance.
