from app.utils.crud_helpers import serialize_model


def serialize_university_media(item) -> dict:
    return serialize_model(item)
