from app.utils.crud_helpers import serialize_model


def serialize_accommodation(item) -> dict:
    return serialize_model(item)
