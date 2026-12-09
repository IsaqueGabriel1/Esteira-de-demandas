"""Permite várias pastas da rede por demanda (tabela própria, com nome opcional).

Copia a pasta que cada demanda já tinha para a nova tabela e remove a coluna antiga.

Revision ID: 0012_varias_pastas_rede
Revises: 0011_registro_de_uso
"""
import sqlalchemy as sa
from alembic import op

revision = "0012_varias_pastas_rede"
down_revision = "0011_registro_de_uso"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "pastas_rede_demanda",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("demanda_id", sa.Integer(), sa.ForeignKey("demandas.id", ondelete="CASCADE"), nullable=False),
        sa.Column("nome", sa.String(100), nullable=True),
        sa.Column("caminho", sa.String(500), nullable=False),
        sa.Column("criado_por_id", sa.Integer(), sa.ForeignKey("usuarios.id"), nullable=False),
        sa.Column("criado_em", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_pastas_rede_demanda_demanda_id", "pastas_rede_demanda", ["demanda_id"])
    op.execute(
        "INSERT INTO pastas_rede_demanda (demanda_id, caminho, criado_por_id, criado_em) "
        "SELECT id, TRIM(pasta_rede), criado_por_id, atualizado_em FROM demandas "
        "WHERE pasta_rede IS NOT NULL AND TRIM(pasta_rede) <> ''"
    )
    with op.batch_alter_table("demandas") as batch:
        batch.drop_column("pasta_rede")


def downgrade():
    with op.batch_alter_table("demandas") as batch:
        batch.add_column(sa.Column("pasta_rede", sa.String(500), nullable=True))
    # Volta com a primeira pasta de cada demanda (as demais se perdem)
    op.execute(
        "UPDATE demandas SET pasta_rede = (SELECT p.caminho FROM pastas_rede_demanda p "
        "WHERE p.demanda_id = demandas.id ORDER BY p.id LIMIT 1)"
    )
    op.drop_index("ix_pastas_rede_demanda_demanda_id", table_name="pastas_rede_demanda")
    op.drop_table("pastas_rede_demanda")
