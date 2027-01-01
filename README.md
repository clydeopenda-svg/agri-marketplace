# Agri Marketplace

A full-stack farmer-to-buyer produce marketplace. Farmers list produce directly; buyers browse and order without a middleman.

## Tech Stack

**Backend:** Flask, PostgreSQL, SQLAlchemy, Flask-Migrate (Alembic), Flask-JWT-Extended, Marshmallow, Flask-RESTful, Flask-CORS

**Frontend:** React (Vite), React Router

## Features

- JWT-based authentication (register, login, token refresh)
- Two user roles: **farmer** and **buyer**, with role-based access control
- Farmers can create, edit, delete and mark their listings as sold out
- Buyers can search by crop, filter by category, sort by price, and place orders with a live total
- Public listings never expose a farmer's email or phone number
- Farmers can view incoming orders and update status (confirm / deliver / cancel)
- Buyers can view their order history and cancel pending orders
- Responsive design with a full-screen video hero and a "How It Works" section for new visitors

## Project Structure

```text
backend/
  controllers/   auth, produce and order endpoints
  models/        User, Produce, Order, OrderItem
  migrations/    Alembic database migrations
  scripts/       seed.py (demo accounts and listings)
  tests/         unittest suites
client/
  src/pages/     listings, listing form, orders, login, register
  src/api.js     API client with token refresh
```

## Local Setup

### Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/agri_marketplace"
export FLASK_APP=main.py

# create the database first (if it doesn't exist)
sudo -u postgres createdb agri_marketplace

flask db upgrade
python main.py
```

Backend runs at `http://127.0.0.1:5000`.

Run the backend tests (standard-library `unittest` against an in-memory SQLite database, so PostgreSQL is not needed):

```bash
cd backend
python -m unittest discover -s tests
```

### Frontend

```bash
cd client
npm install
npm run dev
```

Frontend runs at `http://localhost:5173`.

## Environment Variables

**Backend** (`.env` or exported):
- `DATABASE_URL` — PostgreSQL connection string
- `JWT_SECRET_KEY` — secret for signing JWTs (a long random value). If it is missing, a private key is derived from `DATABASE_URL`
- `SECRET_KEY` — Flask secret key
- `DEMO_PASSWORD` — password for the demo accounts, used only by `scripts/seed.py`

**Frontend**:
- `VITE_API_URL` — base URL of the backend API (defaults to `http://localhost:5000/api` for local dev)

## API Overview

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/register` | Create a new user (farmer or buyer) |
| POST | `/api/login` | Log in, receive access + refresh tokens |
| POST | `/api/refresh` | Refresh an expired access token |
| GET | `/api/produce` | List produce. Optional `q`, `category`, `farmer_id`, `sort` (`newest`, `price_low`, `price_high`), `page` and `per_page` |
| POST | `/api/produce` | Create a produce listing (farmer only) |
| PUT | `/api/produce/<id>` | Update your own listing |
| DELETE | `/api/produce/<id>` | Delete your own listing (refused once it has orders) |
| GET | `/api/orders` | List orders (buyer sees own orders, farmer sees orders on their produce) |
| POST | `/api/orders` | Place an order (buyer only) |
| PATCH | `/api/orders/<id>` | Update order status (pending → confirmed → delivered; pending or confirmed → cancelled). Cancelling returns the reserved stock; delivered and cancelled orders are final, and buyers can only cancel while pending |

## Demo Accounts

| Role | Email |
|---|---|
| Farmer | farmer@example.com |
| Buyer | buyer@example.com |

To create these accounts and the demo listings, set `DEMO_PASSWORD` (12 characters or more) in `backend/.env`, then run `python scripts/seed.py` from `backend/`. Run it again with a new value to change the password. More accounts can be created on the Register page.

## Known Limitations

- No payment integration (orders are tracked but not paid for in-app)
- No image upload; produce images are set via URL
- Free-tier hosting (if deployed on Render) means the backend may spin down after inactivity and the database may expire after 30 days
