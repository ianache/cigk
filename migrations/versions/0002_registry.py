"""Registry catalog."""
import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade():
    for table in ("products", "components"):
        op.create_table(table, sa.Column("id", sa.String(36), primary_key=True),
                        sa.Column("slug", sa.String(128), nullable=False, unique=True))
    op.create_table("product_components",
                    sa.Column("product_id", sa.String(36), sa.ForeignKey("products.id"), primary_key=True),
                    sa.Column("component_id", sa.String(36), sa.ForeignKey("components.id"), primary_key=True))
    op.create_index("ix_product_components_component_id", "product_components", ["component_id"])
    op.create_table("repositories",
                    sa.Column("id", sa.String(36), primary_key=True),
                    sa.Column("provider", sa.String(16), nullable=False),
                    sa.Column("instance", sa.String(255), nullable=False),
                    sa.Column("external_id", sa.String(128), nullable=False),
                    sa.Column("clone_url", sa.String(2048), nullable=False),
                    sa.UniqueConstraint("provider", "instance", "external_id"))
    op.create_table("component_repositories",
                    sa.Column("component_id", sa.String(36), sa.ForeignKey("components.id"), primary_key=True),
                    sa.Column("repository_id", sa.String(36), sa.ForeignKey("repositories.id"), primary_key=True),
                    sa.Column("path_prefix", sa.String(512), primary_key=True))
    op.create_index("ix_component_repositories_repository_id", "component_repositories", ["repository_id"])
    op.create_table("branch_policies",
                    sa.Column("id", sa.String(36), primary_key=True),
                    sa.Column("repository_id", sa.String(36), sa.ForeignKey("repositories.id"), nullable=False),
                    sa.Column("pattern", sa.String(255), nullable=False),
                    sa.Column("enabled", sa.Boolean(), nullable=False),
                    sa.Column("revision", sa.Integer(), nullable=False),
                    sa.UniqueConstraint("repository_id", "pattern", "revision"))
    op.create_index("ix_branch_policies_repository_id", "branch_policies", ["repository_id"])


def downgrade():
    for table in ("branch_policies", "component_repositories", "repositories",
                  "product_components", "components", "products"):
        op.drop_table(table)
