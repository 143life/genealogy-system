from sqlalchemy import (
    Column,
    Integer,
    Enum,
    ForeignKey,
    String,
    CheckConstraint,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship
from enum import Enum as PyEnum
from ..database import Base


class RelationshipType(PyEnum):
    SPOUSE = "spouse"
    PARENT_CHILD = "parent_child"
    SIBLING = "sibling"


class Relationship(Base):
    __tablename__ = "relationships"

    id = Column(Integer, primary_key=True, index=True)
    person_id = Column(Integer, ForeignKey("persons.id"), nullable=False)
    related_person_id = Column(Integer, ForeignKey("persons.id"), nullable=False)
    relationship_type = Column(Enum(RelationshipType), nullable=False)
    note = Column(String(500))

    # Ограничения
    __table_args__ = (
        CheckConstraint(
            "person_id != related_person_id", name="check_not_self_relationship"
        ),
        UniqueConstraint(
            "person_id",
            "related_person_id",
            "relationship_type",
            name="uq_relationship",
        ),
    )

    def __repr__(self):
        return (
            f"<Relationship {self.person_id} -> "
            f"{self.related_person_id} ({self.relationship_type})>"
        )
