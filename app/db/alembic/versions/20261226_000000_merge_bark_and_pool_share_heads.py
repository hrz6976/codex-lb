"""Join deployed Bark settings and upstream pool share migrations."""

revision = "20261226_000000_merge_bark_and_pool_share_heads"
down_revision = (
    "20261221_000000_merge_pool_share_and_main_heads",
    "20261028_000000_add_bark_notification_secret",
)
branch_labels = None
depends_on = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
