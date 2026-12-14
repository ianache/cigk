from secrets import compare_digest
from uuid import uuid4

from fastapi import APIRouter, Header, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from cikg.registry import Component, Product, ProductComponent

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
        session.add(model(**values))
        try:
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
