from marshmallow import fields
from extensions import ma
from models import User, Produce, Order, OrderItem


class UserSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = User
        load_instance = True
        include_fk = True
        ordered = True

    password_hash = fields.String(load_only=True)


class ProduceSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Produce
        load_instance = True
        include_fk = True
        ordered = True

    # Listings are public, so only expose what a shopper needs to see. A
    # farmer's email and phone, and past orders on the listing, stay private.
    farmer = ma.Nested(lambda: UserSchema(only=("id", "name", "location")))


class OrderItemSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = OrderItem
        load_instance = True
        include_fk = True
        ordered = True

    # The Orders page shows these next to the quantity.
    produce_name = fields.String(attribute="produce.name", dump_only=True)
    unit = fields.String(attribute="produce.unit", dump_only=True)

    produce = ma.Nested(lambda: ProduceSchema(exclude=("farmer",)))
    order = ma.Nested(lambda: OrderSchema(exclude=("items", "buyer")))


class OrderSchema(ma.SQLAlchemyAutoSchema):
    class Meta:
        model = Order
        load_instance = True
        include_fk = True
        ordered = True

    buyer = ma.Nested(lambda: UserSchema(only=("id", "name", "email", "role", "location", "phone")))
    items = ma.Nested(lambda: OrderItemSchema(exclude=("order", "produce")), many=True)


user_schema = UserSchema()
produce_schema = ProduceSchema()
order_item_schema = OrderItemSchema()
order_schema = OrderSchema()
