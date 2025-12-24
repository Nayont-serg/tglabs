from sqlalchemy.orm import declarative_base

from app.database.mixins import ModelMixin

Base = declarative_base(cls=ModelMixin)
