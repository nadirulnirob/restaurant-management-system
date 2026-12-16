# Restaurant Management System

A full-stack restaurant management application built with Django REST Framework and React.

## Features
- Customer registration, token login/logout, and role-based access (`ADMIN`, `CUSTOMER`)
- Public menu browsing with category filters and availability filtering
- Admin CRUD for food categories, menu items, and restaurant tables
- Customer cart with backend price calculation
- Order placement with database transaction and immutable unit-price snapshots
- Customer order history/status tracking
- Admin order listing and status updates
- Simulated payment (Cash, Card, Mobile Banking) and payment status
- Admin dashboard: counts, today's orders, sales, recent orders
- SQLite database by default; PostgreSQL can be configured through environment variables

## Project structure
- `backend/` Django + DRF API
- `frontend/` React + Vite

## Requirements
- Python 3.10+
- Node.js 18+

## 1. Run backend
```bash
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Backend runs at `http://127.0.0.1:8000/`.

The Django superuser automatically has the `ADMIN` role when created through `createsuperuser` (see `accounts` signal).

## 2. Run frontend
Open another terminal:
```bash
cd frontend
npm install
npm run dev
```
Frontend runs at `http://localhost:5173/`.

## 3. Configure the frontend API URL
The default API URL is `http://127.0.0.1:8000/api`. To override it, create `frontend/.env`:
```env
VITE_API_URL=http://127.0.0.1:8000/api
```

## API overview
| Method | Endpoint | Access |
|---|---|---|
| POST | `/api/auth/register/` | Public |
| POST | `/api/auth/login/` | Public |
| POST | `/api/auth/logout/` | Authenticated |
| GET | `/api/auth/me/` | Authenticated |
| GET | `/api/categories/` | Public |
| CRUD | `/api/admin/categories/` | Admin |
| GET | `/api/foods/` | Public (available foods only) |
| GET | `/api/foods/<id>/` | Public (available foods only) |
| CRUD | `/api/admin/foods/` | Admin |
| GET/POST | `/api/admin/tables/` | Admin |
| PATCH/DELETE | `/api/admin/tables/<id>/` | Admin |
| GET/POST | `/api/cart/` | Customer |
| PATCH/DELETE | `/api/cart/<id>/` | Customer |
| POST | `/api/orders/` | Customer |
| GET | `/api/orders/` | Customer (own orders) |
| GET | `/api/admin/orders/` | Admin |
| PATCH | `/api/admin/orders/<id>/status/` | Admin |
| POST | `/api/orders/<id>/payment/` | Order owner |
| GET | `/api/dashboard/` | Admin |

## Important implementation notes
- The API never accepts a frontend-supplied food price when adding to cart or placing an order.
- Order item prices are copied from the current menu price at checkout.
- Order creation is atomic: order, order lines, payment, and cart clearing succeed or fail together.
- Customers can only read their own orders and cart records.
- Admin-only endpoints are protected on the backend, not merely hidden in the React UI.
- Payment is simulated; no real card or mobile banking transaction is processed.

## First admin account
Create a superuser with `python manage.py createsuperuser`. The account is assigned the `ADMIN` role automatically. You can also promote an existing account using Django admin or shell:
```python
from accounts.models import User
u = User.objects.get(username="your_username")
u.role = "ADMIN"
u.is_staff = True
u.save()
```

## Production checklist
Before deployment, set a strong `SECRET_KEY`, `DEBUG=False`, restrictive `ALLOWED_HOSTS` and CORS origins, use HTTPS, configure PostgreSQL, and serve uploaded media through an appropriate storage service.
