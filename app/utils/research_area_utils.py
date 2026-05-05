from app.utils.crud_helpers import serialize_model


def serialize_research_area(item) -> dict:
    return serialize_model(item)
