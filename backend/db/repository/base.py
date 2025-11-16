from typing import Generic, TypeVar, Type, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import select, update, delete
from db.base_class import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """Базовый репозиторий для CRUD операций"""

    def __init__(self, model: Type[ModelType]):
        self.model = model

    def create(self, db: Session, **kwargs) -> ModelType:
        """Создать запись"""
        obj = self.model(**kwargs)
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    def get(self, db: Session, id: int) -> Optional[ModelType]:
        """Получить запись по ID"""
        return db.query(self.model).filter(self.model.id == id).first()

    def get_multi(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 100
    ) -> List[ModelType]:
        """Получить список записей"""
        return db.query(self.model).offset(skip).limit(limit).all()

    def update(
        self,
        db: Session,
        id: int,
        **kwargs
    ) -> Optional[ModelType]:
        """Обновить запись"""
        obj = self.get(db, id)
        if not obj:
            return None

        for key, value in kwargs.items():
            if hasattr(obj, key):
                setattr(obj, key, value)

        db.commit()
        db.refresh(obj)
        return obj

    def delete(self, db: Session, id: int) -> bool:
        """Удалить запись"""
        obj = self.get(db, id)
        if not obj:
            return False

        db.delete(obj)
        db.commit()
        return True

    def get_by_field(
        self,
        db: Session,
        field_name: str,
        field_value
    ) -> Optional[ModelType]:
        """Получить запись по полю"""
        return db.query(self.model).filter(
            getattr(self.model, field_name) == field_value
        ).first()

    def get_multi_by_field(
        self,
        db: Session,
        field_name: str,
        field_value,
        skip: int = 0,
        limit: int = 100
    ) -> List[ModelType]:
        """Получить список записей по полю"""
        return db.query(self.model).filter(
            getattr(self.model, field_name) == field_value
        ).offset(skip).limit(limit).all()

    def count(self, db: Session) -> int:
        """Подсчитать количество записей"""
        return db.query(self.model).count()

    def exists(self, db: Session, id: int) -> bool:
        """Проверить существование записи"""
        return db.query(self.model).filter(self.model.id == id).count() > 0
