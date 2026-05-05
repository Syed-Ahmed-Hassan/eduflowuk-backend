from app.utils.crud_helpers import serialize_model


def serialize_program_requirement(item) -> dict:
    return serialize_model(item)
