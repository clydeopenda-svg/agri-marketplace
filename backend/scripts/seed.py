"""Seed script to create a demo farmer, buyer and produce listings.

Safe to run again: it only adds the listings the demo farmer doesn't have yet,
and sets both demo accounts to the current DEMO_PASSWORD.

DEMO_PASSWORD comes from the environment or backend/.env, never from the code,
because this repository is public.

Run with:
  source venv/bin/activate
  python scripts/seed.py
"""
import os
import sys

# Ensure project root is on sys.path when running this script directly
PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from main import create_app
from extensions import db
from models import User, Produce


PHOTO = "https://images.unsplash.com/photo-{}?w=800&q=75"

# name, category, KES per unit, unit, quantity, description, photo
DEMO_LISTINGS = [
    ("Tomatoes", "Vegetables", 80, "kg", 100, "Firm, ripe tomatoes picked this week.", "1561136594-7f68413baa99"),
    ("Red Onions", "Vegetables", 95, "kg", 150, "Well-dried bulbs that store for weeks.", "1618512496248-a07fe83aa8cb"),
    ("Spinach", "Vegetables", 40, "bunch", 60, "Cut fresh on the morning of delivery.", "1576045057995-568f588f82fb"),
    ("Carrots", "Vegetables", 70, "kg", 90, "Sweet, washed and sorted by size.", "1447175008436-054170c2e979"),
    ("Irish Potatoes", "Vegetables", 3200, "bag", 25, "50 kg bag of clean Shangi potatoes.", "1518977676601-b53f82aba655"),
    ("Apple Mangoes", "Fruits", 25, "piece", 300, "Large, sweet and ready to eat.", "1601493700631-2b16ec4b4716"),
    ("Green Maize", "Cereals", 20, "cob", 500, "Tender cobs for roasting or boiling.", "1551754655-cd27e38d2076"),
    ("Kienyeji Eggs", "Poultry", 480, "tray", 40, "Tray of 30 from free-range hens.", "1518569656558-1f25e69d93d7"),
]


MIN_PASSWORD_LENGTH = 12


def demo_password():
    password = os.getenv("DEMO_PASSWORD", "")
    if len(password) < MIN_PASSWORD_LENGTH:
        sys.exit(f"Set DEMO_PASSWORD in backend/.env first ({MIN_PASSWORD_LENGTH} characters or more).")
    return password


def seed():
    password = demo_password()
    app = create_app()
    with app.app_context():
        # create demo users
        if not User.query.filter_by(email='farmer@example.com').first():
            farmer = User(name='Demo Farmer', email='farmer@example.com', role='farmer', location='Nakuru', phone='0700000000')
        else:
            farmer = User.query.filter_by(email='farmer@example.com').first()
            if farmer.location == 'County':  # placeholder from the first seed
                farmer.location = 'Nakuru'
        farmer.set_password(password)
        db.session.add(farmer)

        buyer = User.query.filter_by(email='buyer@example.com').first()
        if not buyer:
            buyer = User(name='Demo Buyer', email='buyer@example.com', role='buyer', location='City', phone='0700000001')
        buyer.set_password(password)
        db.session.add(buyer)
        db.session.commit()

        existing = {p.name: p for p in Produce.query.filter_by(farmer_id=farmer.id)}
        for name, category, price, unit, quantity, description, photo in DEMO_LISTINGS:
            listing = existing.get(name)
            if listing is None:
                listing = Produce(farmer_id=farmer.id, name=name, quantity_available=quantity)
                db.session.add(listing)
            elif not (name == 'Tomatoes' and listing.price_per_unit == 1.5):
                continue  # leave anything edited by hand alone
            # New listing, or the first seed's KES 1.5 placeholder tomatoes.
            listing.category = category
            listing.price_per_unit = price
            listing.unit = unit
            listing.description = description
            listing.image_url = PHOTO.format(photo)
        db.session.commit()

        print('Seed complete. Log in as farmer@example.com or buyer@example.com with DEMO_PASSWORD.')


if __name__ == '__main__':
    seed()
