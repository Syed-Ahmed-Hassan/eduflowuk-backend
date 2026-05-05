from app.utils.crud_helpers import serialize_model


def serialize_contact(item) -> dict:
    return serialize_model(item)
