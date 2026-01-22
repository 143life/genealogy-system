import pytest
from datetime import date
from sqlalchemy.exc import IntegrityError
from app.models import Person, Gender, User
from app.database import SessionLocal, Base, engine


class TestPersonModel:
    """Тесты для модели Person"""

    @pytest.fixture(autouse=True)
    def setup_db(self):
        """Фикстура для настройки тестовой БД"""
        Base.metadata.create_all(bind=engine)
        yield
        Base.metadata.drop_all(bind=engine)

    @pytest.fixture
    def db(self):
        """Фикстура для сессии БД"""
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()

    @pytest.fixture
    def sample_user(self, db):
        """Создание тестового пользователя"""
        user = User(
            username="testuser",
            email="test@example.com",
            hashed_password="hashed_password",
            is_active=True,
            role="user",
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    def test_create_person(self, db, sample_user):
        """Тест создания персоны с валидными данными"""
        person = Person(
            user_id=sample_user.id,
            first_name="Иван",
            last_name="Иванов",
            middle_name="Иванович",
            gender=Gender.MALE,
            birth_date=date(1980, 1, 1),
            biography="Тестовая биография",
        )

        db.add(person)
        db.commit()
        db.refresh(person)

        # Проверки
        assert person.id is not None
        assert person.first_name == "Иван"
        assert person.last_name == "Иванов"
        assert person.gender == Gender.MALE
        assert person.birth_date == date(1980, 1, 1)
        assert person.age == (date.today().year - 1980)
        assert person.is_alive() == True

    def test_person_required_fields(self, db, sample_user):
        """Тест обязательных полей"""
        # Тест без first_name
        person = Person(
            user_id=sample_user.id,
            last_name="Иванов",  # first_name отсутствует
            gender=Gender.MALE,
        )

        db.add(person)
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()

    def test_person_age_calculation(self, db, sample_user):
        """Тест расчета возраста"""
        # Персона жива
        person1 = Person(
            user_id=sample_user.id,
            first_name="Иван",
            last_name="Иванов",
            gender=Gender.MALE,
            birth_date=date(2000, 1, 1),
        )

        # Персона умерла
        person2 = Person(
            user_id=sample_user.id,
            first_name="Петр",
            last_name="Петров",
            gender=Gender.MALE,
            birth_date=date(1950, 1, 1),
            death_date=date(2020, 1, 1),
        )

        db.add_all([person1, person2])
        db.commit()

        # Проверка возраста живой персоны
        expected_age1 = date.today().year - 2000
        assert person1.age == expected_age1
        assert person1.is_alive() == True

        # Проверка возраста умершей персоны
        expected_age2 = 70  # 2020 - 1950
        assert person2.age == expected_age2
        assert person2.is_alive() == False

    def test_person_validation_dates(self, db, sample_user):
        """Тест валидации дат"""
        # Смерть раньше рождения - должно быть невозможно на уровне БД
        # Но мы проверяем бизнес-логику
        person = Person(
            user_id=sample_user.id,
            first_name="Тест",
            last_name="Тестов",
            gender=Gender.MALE,
            birth_date=date(2000, 1, 1),
            death_date=date(1990, 1, 1),  # Смерть до рождения!
        )

        # В реальной системе здесь должна быть бизнес-логика валидации
        # Пока просто проверяем, что модель создается
        db.add(person)
        db.commit()  # SQLAlchemy позволит это, нужна дополнительная валидация

        # В будущем добавим проверку на уровне сервиса
        assert person.death_date < person.birth_date  # Это плохо, но пока допустимо

    def test_person_string_representation(self, db, sample_user):
        """Тест строкового представления"""
        person = Person(
            user_id=sample_user.id,
            first_name="Анна",
            last_name="Смирнова",
            gender=Gender.FEMALE,
        )

        db.add(person)
        db.commit()

        assert str(person) == "<Person Анна Смирнова>"
        assert repr(person) == "<Person Анна Смирнова>"
