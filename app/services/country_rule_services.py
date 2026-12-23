from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.database_model import CountryRule
from app.utils.catalog import apply_updates, ensure_university, list_response, paginate_query, require_child_write
from app.utils.crud_helpers import serialize_model


def create_country_rule_service(request: dict, db: Session, user_info: dict | None = None):
    ensure_university(db, request["university_id"])
    require_child_write(db, user_info, request["university_id"])
    item = CountryRule(**request)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Country rule created successfully", "country_rule": serialize_model(item)}


def get_all_country_rule_service(db: Session, page: int = 1, limit: int = 10, university_id: int | None = None, country_code: str | None = None):
    query = db.query(CountryRule)
    if university_id is not None:
        query = query.filter(CountryRule.university_id == university_id)
    if country_code is not None:
        query = query.filter(CountryRule.country_code == country_code)
    page, limit, total, items = paginate_query(query, page, limit, CountryRule.id.desc())
    return list_response("Country rule list fetched successfully", page, limit, total, "country_rules", items)


def get_country_rule_details_service(country_rule_id: int, db: Session):
    item = db.query(CountryRule).filter(CountryRule.id == country_rule_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Country rule not found")
    return {"status": True, "message": "Country rule details fetched successfully", "country_rule": serialize_model(item)}


def update_country_rule_service(country_rule_id: int, request: dict, db: Session, user_info: dict | None = None):
    item = db.query(CountryRule).filter(CountryRule.id == country_rule_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Country rule not found")
    require_child_write(db, user_info, item.university_id)
    apply_updates(item, request)
    db.commit()
    db.refresh(item)
    return {"status": True, "message": "Country rule updated successfully", "country_rule": serialize_model(item)}


def delete_country_rule_service(country_rule_id: int, db: Session, user_info: dict | None = None):
    item = db.query(CountryRule).filter(CountryRule.id == country_rule_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Country rule not found")
    require_child_write(db, user_info, item.university_id)
    db.delete(item)
    db.commit()
    return {"status": True, "message": "Country rule deleted successfully"}


def match_country_rule(db: Session, university_id: int, country_code: str | None, region: str | None, degree_level: str | None):
    rules = db.query(CountryRule).filter(CountryRule.university_id == university_id).all()

    def score(rule: CountryRule) -> int:
        value = 0
        if rule.country_code and country_code and rule.country_code == country_code:
            value += 4
        elif rule.country_code:
            return -1
        if rule.region and region and rule.region.lower() == region.lower():
            value += 2
        elif rule.region:
            return -1
        if rule.degree_level and degree_level and rule.degree_level == degree_level:
            value += 1
        elif rule.degree_level:
            return -1
        return value

    ranked = sorted(((score(rule), rule) for rule in rules), key=lambda pair: pair[0], reverse=True)
    if not ranked or ranked[0][0] < 0:
        return None
    return ranked[0][1]
