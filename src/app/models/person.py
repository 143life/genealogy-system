from sqlalchemy import Column, Integer, String, Date, Enum, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from enum import Enum as PyEnum
import datetime
from ..database import Base


class Gender(PyEnum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class Person(Base):
    __tablename__ = "persons"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    middle_name = Column(String(100))

    gender = Column(Enum(Gender), nullable=False)
    birth_date = Column(Date)
    death_date = Column(Date)
    biography = Column(String(2000))

    created_at = Column(Date, default=func.now())
    updated_at = Column(Date, default=func.now(), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="persons")

    def __repr__(self):
        return f"<Person {self.first_name} {self.last_name}>"

    @property
    def age(self):
        if not self.birth_date:
            return None
        end_date = self.death_date or datetime.date.today()
        return (end_date - self.birth_date).days // 365

    def is_alive(self):
        return self.death_date is None
