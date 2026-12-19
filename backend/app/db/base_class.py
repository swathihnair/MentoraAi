import uuid
from sqlalchemy import CHAR
from sqlalchemy.types import TypeDecorator
from sqlalchemy.ext.declarative import declared_attr
from sqlalchemy.orm import declarative_base


class GUID(TypeDecorator):
    """
    Platform-independent UUID column.
    Uses PostgreSQL's native UUID when available; falls back to CHAR(36) for SQLite.
    """
    impl = CHAR
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == 'postgresql':
            from sqlalchemy.dialects.postgresql import UUID
            return dialect.type_descriptor(UUID())
        return dialect.type_descriptor(CHAR(36))

    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        return str(value) if isinstance(value, uuid.UUID) else str(uuid.UUID(str(value)))

    def process_result_value(self, value, dialect):
        if value is None:
            return value
        try:
            return uuid.UUID(str(value))
        except (ValueError, AttributeError):
            return value


Base = declarative_base()


class BaseModel(Base):
    __abstract__ = True

    @declared_attr
    def __tablename__(cls) -> str:
        return cls.__name__.lower()
