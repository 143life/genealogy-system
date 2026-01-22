from pydantic import BaseModel, validator, field_validator
from typing import Optional
from datetime import date
from enum import Enum
from .user import UserResponse


class Gender(str, Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class PersonBase(BaseModel):
    first_name: str
    last_name: str
    middle_name: Optional[str] = None
    gender: Gender
    birth_date: Optional[date] = None
    death_date: Optional[date] = None
    biography: Optional[str] = None

    @field_validator("death_date")
    @classmethod
    def validate_dates(cls, v, info):
        if v and "birth_date" in info.data and info.data["birth_date"]:
            if v <= info.data["birth_date"]:
                raise ValueError("Death date must be after birth date")
        return v

    @field_validator("birth_date")
    @classmethod
    def validate_birth_date(cls, v):
        if v and v > date.today():
            raise ValueError("Birth date cannot be in the future")
        return v


class PersonCreate(PersonBase):
    pass


class PersonUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    middle_name: Optional[str] = None
    gender: Optional[Gender] = None
    birth_date: Optional[date] = None
    death_date: Optional[date] = None
    biography: Optional[str] = None


class PersonInDB(PersonBase):
    id: int
    user_id: int
    created_at: date
    updated_at: date

    class Config:
        from_attributes = True


class PersonResponse(PersonInDB):
    age: Optional[int] = None
    is_alive: bool = True

    @field_validator("age", mode="before")
    @classmethod
    def calculate_age(cls, v, info):
        if "birth_date" in info.data and info.data["birth_date"]:
            birth_date = info.data["birth_date"]
            death_date = info.data.get("death_date")
            end_date = death_date or date.today()
            return (end_date - birth_date).days // 365
        return None

    @field_validator("is_alive", mode="before")
    @classmethod
    def check_alive(cls, v, info):
        return "death_date" in info.data and info.data["death_date"] is None
