"""Registry history and knowledge bindings."""
import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table("catalog_revisions",
                    sa.Column("revision", sa.Integer(), primary_key=True),
                    sa.Column("resource", sa.String(128), nullable=False),
                    sa.Column("payload", sa.Text(), nullable=False),
                    sa.Column("actor", sa.String(128), nullable=False),
                    sa.Column("occurred_at", sa.String(40), nullable=False))
    op.create_table("dependencies",
                    sa.Column("id", sa.String(36), primary_key=True),
                    sa.Column("consumer_id", sa.String(36), sa.ForeignKey("components.id"), nullable=False),
                    sa.Column("provider_id", sa.String(36), sa.ForeignKey("components.id"), nullable=False),
                    sa.Column("kind", sa.String(64), nullable=False),
                    sa.Column("catalog_revision", sa.Integer(), sa.ForeignKey("catalog_revisions.revision"), nullable=False),
                    sa.UniqueConstraint("consumer_id", "provider_id", "kind", "catalog_revision"))
    op.create_table("knowledge_repositories",
                    sa.Column("id", sa.String(36), primary_key=True),
                    sa.Column("repository_id", sa.String(36), sa.ForeignKey("repositories.id"), nullable=False),
                    sa.Column("scope", sa.String(16), nullable=False),
                    sa.Column("product_id", sa.String(36), sa.ForeignKey("products.id")),
                    sa.Column("branch", sa.String(255), nullable=False),
                    sa.Column("status_filter", sa.String(32), nullable=False))
    for table, columns in (("dependencies", ("consumer_id", "provider_id")),
                           ("knowledge_repositories", ("repository_id", "product_id"))):
        for column in columns:
            op.create_index(f"ix_{table}_{column}", table, [column])


def downgrade():
    for table in ("knowledge_repositories", "dependencies", "catalog_revisions"):
        op.drop_table(table)
