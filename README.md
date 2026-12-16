# Restaurant Management System

A full-stack restaurant management application built using **Django REST Framework** and **React**.

## Features

- Customer registration, login, and logout with token authentication.
- Role-based access control (Admin and Customer).
- Public food menu with category and availability filters.
- Admin CRUD operations for food categories, food items, and restaurant tables.
- Customer shopping cart with server-side price calculation.
- Order placement and order history.
- Order status tracking and management.
- Simulated payment (Cash, Card, Mobile Banking).
- Admin dashboard with sales, order counts, and recent orders.
- SQLite database by default, with optional PostgreSQL configuration.

## Technologies Used

**Backend:**
- Python
- Django
- Django REST Framework
- SQLite / PostgreSQL

**Frontend:**
- React
- Vite
- JavaScript
- CSS
- Axios
- React Router

## Project Structure

```text
restaurant_management_system/
├── backend/
│   ├── accounts/
│   ├── restaurant/
│   ├── config/
│   ├── manage.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
├── Screenshots/
└── README.md
```

## Requirements

- Python 3.10+
- Node.js 18+
- npm
- Git

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/nadirulnirob/restaurant-management-system.git
cd restaurant-management-system
```

### 2. Backend Setup

Open a terminal:

```bash
cd backend
python -m venv venv
```

Activate the virtual environment.

**Windows:**
```bash
venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Apply database migrations:

```bash
python manage.py migrate
```

Create an admin account:

```bash
python manage.py createsuperuser
```

Start the Django development server:

```bash
python manage.py runserver
```

Backend URL: http://127.0.0.1:8000/

Django Admin URL: http://127.0.0.1:8000/django-admin/

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend URL: http://localhost:5173/

### 4. API Configuration

The default API URL is:

```text
http://127.0.0.1:8000/api
```

To override it, create a `.env` file inside the frontend directory:

```env
VITE_API_URL=http://127.0.0.1:8000/api
```

## REST API Overview

| Method | Endpoint | Access |
|---|---|---|
| POST | `/api/auth/register/` | Public |
| POST | `/api/auth/login/` | Public |
| POST | `/api/auth/logout/` | Authenticated |
| GET | `/api/auth/me/` | Authenticated |
| GET | `/api/categories/` | Public |
| CRUD | `/api/admin/categories/` | Admin |
| GET | `/api/foods/` | Public |
| GET | `/api/foods/<id>/` | Public |
| CRUD | `/api/admin/foods/` | Admin |
| GET/POST | `/api/admin/tables/` | Admin |
| PATCH/DELETE | `/api/admin/tables/<id>/` | Admin |
| GET/POST | `/api/cart/` | Customer |
| PATCH/DELETE | `/api/cart/<id>/` | Customer |
| POST | `/api/orders/` | Customer |
| GET | `/api/orders/` | Customer |
| GET | `/api/admin/orders/` | Admin |
| PATCH | `/api/admin/orders/<id>/status/` | Admin |
| POST | `/api/orders/<id>/payment/` | Order Owner |
| GET | `/api/dashboard/` | Admin |

## Database and Security

- Database models and migrations are included in the backend source code.
- Food prices are calculated on the backend.
- Order item prices are stored as snapshots during checkout.
- Order creation uses database transactions.
- Customers can only access their own cart and orders.
- Admin-only API endpoints are protected using backend permissions.
- Payment functionality is simulated; no real financial transaction is processed.

## Admin Account

Create an administrator account using:

```bash
python manage.py createsuperuser
```

The superuser receives the Admin role automatically.

## Screenshots

Application screenshots are available in the `Screenshots/` directory.

## Demonstration

A short project demonstration video can be provided separately as part of the assignment submission.

## GitHub Repository

https://github.com/nadirulnirob/restaurant-management-system

## Production Considerations

Before production deployment:

- Configure a secure `SECRET_KEY`.
- Set `DEBUG=False`.
- Configure appropriate `ALLOWED_HOSTS`.
- Restrict CORS origins.
- Use HTTPS.
- Configure PostgreSQL.
- Configure suitable media file storage.

## Conclusion

The Restaurant Management System provides a complete restaurant ordering and management solution with a React frontend and Django REST API backend.