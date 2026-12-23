
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    Index,
    Computed,
    func,
)
from sqlalchemy.dialects.postgresql import TSVECTOR

from app.database import Base


class FPO(Base):
    __tablename__ = "fpos"

    # Unique ID for every FPO
    id = Column(Integer, primary_key=True, index=True)

    # Basic organisation details
    name = Column(String(200), nullable=False)
    registration_number = Column(
        String(50), nullable=False, unique=True
    )

    # Location details
    state = Column(String(100), nullable=False)
    district = Column(String(100), nullable=False)
    village = Column(String(100), nullable=False)

    # Agricultural information
    primary_crop = Column(String(100), nullable=False)
    member_count = Column(Integer, nullable=False, default=0)
    description = Column(Text, nullable=False, default="")

    # Automatically generated full-text search data
    search_vector = Column(
        TSVECTOR,
        Computed(
            """
            to_tsvector(
                'english'::regconfig,
                coalesce(name, '') || ' ' ||
                coalesce(state, '') || ' ' ||
                coalesce(district, '') || ' ' ||
                coalesce(village, '') || ' ' ||
                coalesce(primary_crop, '') || ' ' ||
                coalesce(description, '')
            )
            """,
            persisted=True,
        ),
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # Indexes to improve search and filtering performance
    __table_args__ = (
        Index(
            "ix_fpos_search_vector",
            "search_vector",
            postgresql_using="gin",
        ),
        Index("ix_fpos_state", "state"),
        Index("ix_fpos_district", "district"),
        Index("ix_fpos_primary_crop", "primary_crop"),
        Index("ix_fpos_name_id", "name", "id"),
    )
