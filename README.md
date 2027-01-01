# Agri Marketplace

A website where farmers sell their produce directly to buyers, with no middleman.
Farmers list what they have, and buyers search, compare prices and order.

**Try it:** <https://agri-marketplace-1-flia.onrender.com>
(the free server sleeps when nobody is using it, so the first load can take about
a minute)

![Produce for sale, with photos, prices and how much is left](docs/listings.webp)

## What you can do

**Anyone** can browse the produce, search by crop, filter by category and sort by
price.

**Buyers** can place orders with a live total, see past orders, and cancel an
order the farmer has not confirmed yet.

**Farmers** can add, edit and delete listings, mark them as sold out, and confirm,
deliver or cancel the orders they receive.

To try both sides, register one account as a farmer and another as a buyer. A
farmer's email and phone number are never shown in the public listings.

## How an order works

```text
pending  ->  confirmed  ->  delivered
    \            /
      cancelled
```

Ordering takes the amount out of the farmer's stock, and cancelling puts it back.
Delivered and cancelled orders can't be changed.

## Built with

| Part | Tools |
| --- | --- |
| Frontend (what you see) | React, Vite, React Router |
| Backend (the server) | Python, Flask, SQLAlchemy |
| Database | PostgreSQL |
| Logins | JSON Web Tokens (JWT) |
| Hosting | Render, with the database on Neon |

## Run it on your computer

You need Git, Python 3, Node.js and PostgreSQL. The app has two parts, so use two
terminals and keep both open.

**Get the code**

```bash
git clone https://github.com/clydeopenda-svg/agri-marketplace.git
cd agri-marketplace
```

**Create the database.** This example is for Linux:

```bash
sudo -u postgres createdb agri_marketplace
```

**Create a file called `backend/.env`** with these lines, using your own
PostgreSQL username and password:

```text
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/agri_marketplace
DEMO_PASSWORD=choose-a-password-of-12-or-more-characters
```

**Terminal 1: the backend**

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
flask --app main db upgrade     # creates the tables
python scripts/seed.py          # optional: adds demo accounts and listings
python main.py
```

**Terminal 2: the frontend**

```bash
cd client
npm install
npm run dev
```

Open <http://localhost:5173>. If you ran the seed script, log in as
`farmer@example.com` or `buyer@example.com` with the `DEMO_PASSWORD` you chose.

## Settings

| Name | Where | What it is for |
| --- | --- | --- |
| `DATABASE_URL` | `backend/.env` | The address of the PostgreSQL database |
| `JWT_SECRET_KEY` | `backend/.env` | Signs people's logins. Use a long random value online. If it is missing, a private key is made from `DATABASE_URL` |
| `DEMO_PASSWORD` | `backend/.env` | Password for the demo accounts. To change it, edit it and run the seed script again |
| `VITE_API_URL` | `client/.env` | The address of the backend. Not needed on your own computer |

## Tests

```bash
cd backend
python -m unittest discover -s tests     # with the virtual environment active
```

The tests use a temporary database, so they don't need PostgreSQL.

## Where things are

```text
backend/
  main.py          starts the server
  controllers/     accounts, produce and orders
  models/          the database tables
  migrations/      changes to the tables over time
  scripts/seed.py  demo accounts and listings
  tests/           backend tests
client/src/
  pages/           listings, listing form, orders, login, register
  api.js           talks to the backend and renews logins
```

## API

For developers. Every path starts with `/api`.

| Method | Path | What it does |
| --- | --- | --- |
| POST | `/register` | Create a farmer or buyer account |
| POST | `/login` | Log in and get an access token and a refresh token |
| POST | `/refresh` | Get a new access token |
| GET | `/produce` | List produce. Optional: `q`, `category`, `farmer_id`, `sort` (`newest`, `price_low`, `price_high`), `page`, `per_page` |
| POST | `/produce` | Add a listing (farmers) |
| PUT | `/produce/<id>` | Edit your own listing |
| DELETE | `/produce/<id>` | Delete your own listing, if nobody has ordered from it |
| GET | `/orders` | Your orders, or the orders for your produce |
| POST | `/orders` | Place an order (buyers) |
| PATCH | `/orders/<id>` | Change an order's status |

## Not done yet

- Paying in the app. The buyer and farmer arrange payment themselves.
- Uploading photos. A farmer pastes a link to a picture instead.
