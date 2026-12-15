import json
from base64 import urlsafe_b64decode, urlsafe_b64encode
from binascii import Error
from datetime import UTC, datetime
from secrets import compare_digest
from uuid import uuid4

from fastapi import APIRouter, Header, HTTPException, Query, Request, Response
from pydantic import BaseModel, Field, ValidationError
from sqlalchemy import func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from cikg.registry import (
    BranchPolicy,
    CatalogRevision,
    Component,
    ComponentRepository,
    Dependency,
    KnowledgeRepository,
    Product,
    ProductComponent,
    Repository,
)

router = APIRouter(prefix="/v1")


class SlugInput(BaseModel):
    slug: str = Field(min_length=1, max_length=128, pattern=r"^[a-z0-9][a-z0-9-]*$")


class BindingInput(BaseModel):
    product_id: str
    component_id: str


def authorize(request: Request, authorization: str | None) -> None:
    token = request.app.state.registry_token
    if not token or not authorization or not compare_digest(
        authorization.encode(), ("Bearer " + token).encode()
    ):
        raise HTTPException(401, "Unauthorized")


def insert(request, model, values):
    with Session(request.app.state.engine) as session:
        try:
            session.execute(text("BEGIN IMMEDIATE"))
            current = session.scalar(select(func.max(CatalogRevision.revision))) or 0
            expected = request.headers.get("If-Match")
            if expected is not None and expected != f'"{current}"':
                raise HTTPException(412, "Catalog revision mismatch")
            history = CatalogRevision(resource=model.__tablename__, payload=json.dumps(values),
                                      actor="registry-admin", occurred_at=datetime.now(UTC).isoformat())
            session.add(history)
            session.flush()
            if model is Dependency:
                values["catalog_revision"] = history.revision
            session.add(model(**values))
            session.commit()
        except IntegrityError as exc:
            raise HTTPException(409, "Catalog constraint violation") from exc
    return values


@router.post("/products", status_code=201)
def create_product(body: SlugInput, request: Request, authorization: str | None = Header(None)):
    authorize(request, authorization)
    return insert(request, Product, {"id": str(uuid4()), "slug": body.slug})


@router.post("/components", status_code=201)
def create_component(body: SlugInput, request: Request, authorization: str | None = Header(None)):
    authorize(request, authorization)
    return insert(request, Component, {"id": str(uuid4()), "slug": body.slug})


@router.post("/bindings", status_code=201)
def create_binding(body: BindingInput, request: Request, authorization: str | None = Header(None)):
    authorize(request, authorization)
    return insert(request, ProductComponent, body.model_dump())


@router.get("/products")
def list_products(request: Request, authorization: str | None = Header(None)):
    authorize(request, authorization)
    with Session(request.app.state.engine) as session:
        rows = session.scalars(select(Product).order_by(Product.id).limit(100)).all()
        return [{"id": row.id, "slug": row.slug} for row in rows]


class RepositoryInput(BaseModel):
    provider: str = Field(pattern=r"^(github|gitlab)$")
    instance: str = Field(min_length=1, max_length=255)
    external_id: str = Field(min_length=1, max_length=128)
    clone_url: str = Field(min_length=1, max_length=2048, pattern=r"^https://[^\s]+$")


class RepositoryBindingInput(BaseModel):
    component_id: str
    repository_id: str
    path_prefix: str = Field(default="", max_length=512)


class PolicyInput(BaseModel):
    repository_id: str
    pattern: str = Field(min_length=1, max_length=255)
    enabled: bool
    revision: int = Field(ge=1)


@router.post("/repositories", status_code=201)
def create_repository(body: RepositoryInput, request: Request, authorization: str | None = Header(None)):
    authorize(request, authorization)
    return insert(request, Repository, {"id": str(uuid4()), **body.model_dump()})


@router.post("/repository-bindings", status_code=201)
def create_repository_binding(body: RepositoryBindingInput, request: Request,
                              authorization: str | None = Header(None)):
    authorize(request, authorization)
    if body.path_prefix.startswith("/") or ".." in body.path_prefix.split("/") or "\\" in body.path_prefix:
        raise HTTPException(422, "Invalid repository path")
    return insert(request, ComponentRepository, body.model_dump())


@router.post("/branch-policies", status_code=201)
def create_policy(body: PolicyInput, request: Request, authorization: str | None = Header(None)):
    authorize(request, authorization)
    return insert(request, BranchPolicy, {"id": str(uuid4()), **body.model_dump()})


@router.get("/components")
def list_components(request: Request, authorization: str | None = Header(None)):
    authorize(request, authorization)
    with Session(request.app.state.engine) as session:
        rows = session.scalars(select(Component).order_by(Component.id).limit(100)).all()
        return [{"id": row.id, "slug": row.slug} for row in rows]


class DependencyInput(BaseModel):
    consumer_id: str
    provider_id: str
    kind: str = Field(pattern=r"^(SYNCHRONOUS_API|ASYNCHRONOUS_EVENT|SHARED_LIBRARY|SHARED_DATABASE|AUTHENTICATION|DATA_CONTRACT|CONFIGURATION|INFRASTRUCTURE|FUNCTIONAL_DEPENDENCY)$")


class KnowledgeInput(BaseModel):
    repository_id: str
    scope: str = Field(pattern=r"^(organization|product)$")
    product_id: str | None = None
    branch: str = Field(min_length=1, max_length=255)
    status_filter: str = Field(default="stable", pattern=r"^(draft|stable|deprecated)$")


@router.post("/dependencies", status_code=201)
def create_dependency(body: DependencyInput, request: Request, authorization: str | None = Header(None)):
    authorize(request, authorization)
    return insert(request, Dependency, {"id": str(uuid4()), **body.model_dump()})


@router.post("/knowledge-repositories", status_code=201)
def create_knowledge(body: KnowledgeInput, request: Request, authorization: str | None = Header(None)):
    authorize(request, authorization)
    if (body.scope == "product") != (body.product_id is not None):
        raise HTTPException(422, "Scope and product must agree")
    return insert(request, KnowledgeRepository, {"id": str(uuid4()), **body.model_dump()})


@router.get("/catalog-revisions")
def list_revisions(request: Request, after: int = 0, authorization: str | None = Header(None)):
    authorize(request, authorization)
    with Session(request.app.state.engine) as session:
        rows = session.scalars(select(CatalogRevision).where(CatalogRevision.revision > after)
                               .order_by(CatalogRevision.revision).limit(100)).all()
        return [{"revision": row.revision, "resource": row.resource, "actor": row.actor,
                 "occurred_at": row.occurred_at} for row in rows]


CATALOG_MODELS = {
    "products": Product,
    "components": Component,
    "repositories": Repository,
    "branch-policies": BranchPolicy,
    "dependencies": Dependency,
    "knowledge-repositories": KnowledgeRepository,
}


def catalog_model(resource):
    model = CATALOG_MODELS.get(resource)
    if model is None:
        raise HTTPException(404, "Unknown catalog resource")
    return model


def serialize(row):
    return {column.name: getattr(row, column.name) for column in row.__table__.columns}


@router.get("/catalog/{resource}")
def catalog_page(resource: str, request: Request, response: Response,
                 limit: int = Query(100, ge=1, le=100), cursor: str | None = None,
                 authorization: str | None = Header(None)):
    authorize(request, authorization)
    model = catalog_model(resource)
    with Session(request.app.state.engine) as session:
        current = session.scalar(select(func.max(CatalogRevision.revision))) or 0
        after = ""
        if cursor:
            try:
                data = json.loads(urlsafe_b64decode(cursor).decode())
                if data["resource"] != resource or data["revision"] != current:
                    raise ValueError("Cursor expired")
                after = data["after"]
                if not isinstance(after, str):
                    raise TypeError("Invalid cursor")
            except (ValueError, TypeError, KeyError, Error) as exc:
                raise HTTPException(400, "Invalid or expired cursor") from exc
        rows = session.scalars(select(model).where(model.id > after)
                               .order_by(model.id).limit(limit + 1)).all()
        next_cursor = None
        if len(rows) > limit:
            next_cursor = urlsafe_b64encode(json.dumps({
                "resource": resource, "revision": current, "after": rows[limit - 1].id,
            }).encode()).decode()
        response.headers["ETag"] = f'"{current}"'
        return {"items": [serialize(row) for row in rows[:limit]], "next_cursor": next_cursor}


@router.put("/catalog/{resource}/{resource_id}")
def update_catalog(resource: str, resource_id: str, body: dict, request: Request,
                   authorization: str | None = Header(None)):
    authorize(request, authorization)
    model = catalog_model(resource)
    schemas = {Product: SlugInput, Component: SlugInput, Repository: RepositoryInput,
               BranchPolicy: PolicyInput, Dependency: DependencyInput, KnowledgeRepository: KnowledgeInput}
    try:
        values = schemas[model].model_validate(body).model_dump()
    except ValidationError as exc:
        raise HTTPException(422, "Invalid resource") from exc
    if model is KnowledgeRepository and (values["scope"] == "product") != (values["product_id"] is not None):
        raise HTTPException(422, "Scope and product must agree")
    with Session(request.app.state.engine) as session:
        session.execute(text("BEGIN IMMEDIATE"))
        current = session.scalar(select(func.max(CatalogRevision.revision))) or 0
        expected = request.headers.get("If-Match")
        if expected is None:
            raise HTTPException(428, "If-Match required")
        if expected != f'"{current}"':
            raise HTTPException(412, "Catalog revision mismatch")
        row = session.get(model, resource_id)
        if row is None:
            raise HTTPException(404, "Resource not found")
        before = serialize(row)
        for key, value in values.items():
            setattr(row, key, value)
        if model is Dependency:
            row.catalog_revision = current + 1
        after = serialize(row)
        session.add(CatalogRevision(resource=model.__tablename__,
                                    payload=json.dumps({"operation": "update", "before": before, "after": after}),
                                    actor="registry-admin", occurred_at=datetime.now(UTC).isoformat()))
        try:
            session.commit()
        except IntegrityError as exc:
            raise HTTPException(409, "Catalog constraint violation") from exc
        return after
