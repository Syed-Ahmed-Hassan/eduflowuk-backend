from app.utils.crud_helpers import serialize_model


def serialize_international_info(item) -> dict:
    return serialize_model(item)
