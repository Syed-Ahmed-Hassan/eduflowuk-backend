from app.utils.crud_helpers import serialize_model


def serialize_university(item) -> dict:
    return serialize_model(item)
