from fnmatch import fnmatchcase

from sqlalchemy import Boolean, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from cikg.db import Base


class Product(Base):
    __tablename__ = "products"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    slug: Mapped[str] = mapped_column(String(128), unique=True)


class Component(Base):
    __tablename__ = "components"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    slug: Mapped[str] = mapped_column(String(128), unique=True)


class ProductComponent(Base):
    __tablename__ = "product_components"
    product_id: Mapped[str] = mapped_column(ForeignKey("products.id"), primary_key=True)
    component_id: Mapped[str] = mapped_column(ForeignKey("components.id"), primary_key=True, index=True)


class Repository(Base):
    __tablename__ = "repositories"
    __table_args__ = (UniqueConstraint("provider", "instance", "external_id"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    provider: Mapped[str] = mapped_column(String(16))
    instance: Mapped[str] = mapped_column(String(255))
    external_id: Mapped[str] = mapped_column(String(128))
    clone_url: Mapped[str] = mapped_column(String(2048))


class ComponentRepository(Base):
    __tablename__ = "component_repositories"
    component_id: Mapped[str] = mapped_column(ForeignKey("components.id"), primary_key=True)
    repository_id: Mapped[str] = mapped_column(ForeignKey("repositories.id"), primary_key=True, index=True)
    path_prefix: Mapped[str] = mapped_column(String(512), primary_key=True)


class BranchPolicy(Base):
    __tablename__ = "branch_policies"
    __table_args__ = (UniqueConstraint("repository_id", "pattern", "revision"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    repository_id: Mapped[str] = mapped_column(ForeignKey("repositories.id"), index=True)
    pattern: Mapped[str] = mapped_column(String(255))
    enabled: Mapped[bool] = mapped_column(Boolean)
    revision: Mapped[int]


def branch_allowed(branch: str, rules: list[tuple[str, bool]]) -> bool:
    matches = [enabled for pattern, enabled in rules if fnmatchcase(branch, pattern)]
    return bool(matches) and all(matches)
