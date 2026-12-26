import math

from flask import request
from flask_restful import Resource
from flask_jwt_extended import get_jwt_identity, jwt_required

from extensions import db
from models import OrderItem, Produce, User
from schemas import produce_schema

SORT_ORDERS = {
    "newest": Produce.created_at.desc(),
    "price_low": Produce.price_per_unit.asc(),
    "price_high": Produce.price_per_unit.desc(),
}


def clean_listing(data):
    """Check the listing fields present in `data` and return them ready to save.

    Raises ValueError with a message that can be shown to the farmer.
    """
    cleaned = {}

    for field, label in (("name", "Crop name"), ("category", "Category"), ("unit", "Unit")):
        if field in data:
            value = data[field]
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{label} is required")
            cleaned[field] = value.strip()

    for field, label in (("price_per_unit", "Price"), ("quantity_available", "Quantity")):
        if field in data:
            try:
                value = float(data[field])
            except (TypeError, ValueError):
                raise ValueError(f"{label} must be a number")
            if not math.isfinite(value) or value < 0:
                raise ValueError(f"{label} must be zero or more")
            cleaned[field] = value

    if cleaned.get("price_per_unit") == 0:
        raise ValueError("Price must be greater than zero")

    for field in ("description", "image_url"):
        if field in data:
            cleaned[field] = data[field]

    return cleaned


class ProduceListResource(Resource):
    @jwt_required(optional=True)
    def get(self):
        query = Produce.query

        category = request.args.get("category")
        farmer_id = request.args.get("farmer_id", type=int)
        search = (request.args.get("q") or "").strip()
        sort = SORT_ORDERS.get(request.args.get("sort"), SORT_ORDERS["newest"])

        if category:
            query = query.filter(Produce.category.ilike(f"%{category}%"))
        if farmer_id:
            query = query.filter_by(farmer_id=farmer_id)
        if search:
            pattern = f"%{search}%"
            query = query.filter(
                db.or_(
                    Produce.name.ilike(pattern),
                    Produce.category.ilike(pattern),
                    Produce.description.ilike(pattern),
                )
            )

        # pagination
        try:
            page = int(request.args.get("page", 1))
            per_page = int(request.args.get("per_page", 20))
        except ValueError:
            return {"error": "page and per_page must be integers"}, 400

        pagination = query.order_by(sort, Produce.id.desc()).paginate(page=page, per_page=per_page, error_out=False)
        listings = pagination.items
        return {
            "items": produce_schema.dump(listings, many=True),
            "total": pagination.total,
            "pages": pagination.pages,
            "page": page,
            "per_page": per_page,
        }, 200

    @jwt_required()
    def post(self):
        current_user_id = int(get_jwt_identity())
        current_user = User.query.get_or_404(current_user_id)

        if current_user.role != "farmer":
            return {"error": "Only farmers can create produce listings"}, 403

        data = request.get_json() or {}
        required = ("name", "category", "price_per_unit", "unit", "quantity_available")
        missing = [field for field in required if data.get(field) is None]
        if missing:
            return {"error": f"Missing fields: {', '.join(missing)}"}, 400

        try:
            produce = Produce(farmer_id=current_user.id, **clean_listing(data))
        except ValueError as error:
            return {"error": str(error)}, 400

        db.session.add(produce)
        db.session.commit()
        return produce_schema.dump(produce), 201


class ProduceResource(Resource):
    @jwt_required(optional=True)
    def get(self, produce_id):
        produce = Produce.query.get_or_404(produce_id)
        return produce_schema.dump(produce), 200

    @jwt_required()
    def put(self, produce_id):
        current_user_id = int(get_jwt_identity())
        produce = Produce.query.get_or_404(produce_id)

        if produce.farmer_id != current_user_id:
            return {"error": "You can only update your own listings"}, 403

        data = request.get_json() or {}

        try:
            changes = clean_listing(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        for field, value in changes.items():
            setattr(produce, field, value)

        db.session.commit()
        return produce_schema.dump(produce), 200

    @jwt_required()
    def delete(self, produce_id):
        current_user_id = int(get_jwt_identity())
        produce = Produce.query.get_or_404(produce_id)

        if produce.farmer_id != current_user_id:
            return {"error": "You can only delete your own listings"}, 403

        # Deleting a listing also deletes its order lines, which would wipe the
        # buyers' order history. Selling out is the safe way to retire it.
        if OrderItem.query.filter_by(produce_id=produce.id).first():
            return {
                "error": "This listing has orders, so it can't be deleted. Set the quantity to 0 instead."
            }, 409

        db.session.delete(produce)
        db.session.commit()
        return {"message": "Listing deleted"}, 200
