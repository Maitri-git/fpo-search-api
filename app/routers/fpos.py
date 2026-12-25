
import base64
import json
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import and_, func, tuple_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import FPO
from app.schemas import FPOListResponse
from app.auth import verify_api_key

router = APIRouter(prefix="/fpos", tags=["FPO Search"])


def encode_cursor(sort_value, record_id):
    payload = {
        "sort_value": sort_value.isoformat()
        if isinstance(sort_value, datetime)
        else sort_value,
        "id": record_id,
    }
    encoded = base64.urlsafe_b64encode(
        json.dumps(payload).encode()
    ).decode()
    return encoded


def decode_cursor(cursor, sort_by):
    try:
        payload = json.loads(
            base64.urlsafe_b64decode(cursor.encode()).decode()
        )

        value = payload["sort_value"]
        record_id = int(payload["id"])

        if sort_by == "id":
            value = int(value)
        elif sort_by == "member_count":
            value = int(value)
        elif sort_by == "created_at":
            value = datetime.fromisoformat(value)
        elif sort_by != "name":
            raise ValueError("Invalid sorting field")

        return value, record_id

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid pagination cursor"
        )


@router.get("/", response_model=FPOListResponse)
def search_fpos(
    authenticated: bool = Depends(verify_api_key),
    q: str | None = None,
    state: str | None = None,
    district: str | None = None,
    crop: str | None = None,
    min_members: int | None = Query(default=None, ge=0),
    max_members: int | None = Query(default=None, ge=0),
    sort_by: str = "id",
    order: str = "asc",
    limit: int = Query(default=20, ge=1, le=100),
    cursor: str | None = None,
    db: Session = Depends(get_db),
):
    allowed_sort_fields = {
        "id": FPO.id,
        "name": FPO.name,
        "member_count": FPO.member_count,
        "created_at": FPO.created_at,
    }

    if sort_by not in allowed_sort_fields:
        raise HTTPException(
            status_code=400,
            detail="Invalid sort field"
        )

    if order not in {"asc", "desc"}:
        raise HTTPException(
            status_code=400,
            detail="Order must be asc or desc"
        )

    if min_members is not None and max_members is not None:
        if min_members > max_members:
            raise HTTPException(
                status_code=400,
                detail="min_members cannot exceed max_members"
            )

    filters = []

    if q and q.strip():
        search_query = func.websearch_to_tsquery(
            "english", q.strip()
        )
        filters.append(FPO.search_vector.op("@@")(search_query))

    if state:
        filters.append(FPO.state.ilike(state.strip()))

    if district:
        filters.append(FPO.district.ilike(district.strip()))

    if crop:
        filters.append(FPO.primary_crop.ilike(crop.strip()))

    if min_members is not None:
        filters.append(FPO.member_count >= min_members)

    if max_members is not None:
        filters.append(FPO.member_count <= max_members)

    base_query = db.query(FPO).filter(*filters)

    total = db.query(func.count(FPO.id)).filter(*filters).scalar()

    sort_column = allowed_sort_fields[sort_by]

    if cursor:
        cursor_value, cursor_id = decode_cursor(cursor, sort_by)

        if order == "asc":
            base_query = base_query.filter(
                tuple_(sort_column, FPO.id)
                > tuple_(cursor_value, cursor_id)
            )
        else:
            base_query = base_query.filter(
                tuple_(sort_column, FPO.id)
                < tuple_(cursor_value, cursor_id)
            )

    if order == "asc":
        base_query = base_query.order_by(
            sort_column.asc(), FPO.id.asc()
        )
    else:
        base_query = base_query.order_by(
            sort_column.desc(), FPO.id.desc()
        )

    records = base_query.limit(limit + 1).all()

    has_more = len(records) > limit
    records = records[:limit]

    next_cursor = None

    if has_more and records:
        last_record = records[-1]
        next_cursor = encode_cursor(
            getattr(last_record, sort_by),
            last_record.id
        )

    return FPOListResponse(
        total=total,
        limit=limit,
        next_cursor=next_cursor,
        items=records
    )
