from fnmatch import fnmatchcase

from sqlalchemy import Boolean, ForeignKey, String, Text, UniqueConstraint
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


class CatalogRevision(Base):
    __tablename__ = "catalog_revisions"
    revision: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    resource: Mapped[str] = mapped_column(String(128))
    payload: Mapped[str] = mapped_column(Text)
    actor: Mapped[str] = mapped_column(String(128))
    occurred_at: Mapped[str] = mapped_column(String(40))


class Dependency(Base):
    __tablename__ = "dependencies"
    __table_args__ = (UniqueConstraint("consumer_id", "provider_id", "kind", "catalog_revision"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    consumer_id: Mapped[str] = mapped_column(ForeignKey("components.id"), index=True)
    provider_id: Mapped[str] = mapped_column(ForeignKey("components.id"), index=True)
    kind: Mapped[str] = mapped_column(String(64))
    catalog_revision: Mapped[int] = mapped_column(ForeignKey("catalog_revisions.revision"))


class KnowledgeRepository(Base):
    __tablename__ = "knowledge_repositories"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    repository_id: Mapped[str] = mapped_column(ForeignKey("repositories.id"), index=True)
    scope: Mapped[str] = mapped_column(String(16))
    product_id: Mapped[str | None] = mapped_column(ForeignKey("products.id"), index=True)
    branch: Mapped[str] = mapped_column(String(255))
    status_filter: Mapped[str] = mapped_column(String(32))
