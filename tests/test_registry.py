from sqlalchemy import select
from sqlalchemy.orm import Session

from cikg.config import Settings
from cikg.db import Base, create_database_engine
from cikg.registry import Component, Product, ProductComponent, branch_allowed


def test_shared_component(tmp_path):
    engine = create_database_engine(Settings(database_url=f"sqlite:///{tmp_path / 'registry.db'}"))
    try:
        Base.metadata.create_all(engine)
        with Session(engine) as session:
            session.add_all([Product(id="p1", slug="cgo"), Product(id="p2", slug="clocator"),
                             Component(id="c1", slug="vehicle-service")])
            session.flush()
            session.add_all([ProductComponent(product_id="p1", component_id="c1"),
                             ProductComponent(product_id="p2", component_id="c1")])
            session.commit()
            assert len(session.scalars(select(ProductComponent)).all()) == 2
            assert len(session.scalars(select(Component)).all()) == 1
    finally:
        engine.dispose()


def test_branch_policy_deny_default():
    assert not branch_allowed("main", [])
    assert branch_allowed("release/1.0", [("release/*", True)])
    assert not branch_allowed("other/release/1.0", [("release/*", True)])
    assert not branch_allowed("main", [("main", False)])
    assert not branch_allowed("main", [("*", True), ("main", False)])
