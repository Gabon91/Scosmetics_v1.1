from sqlalchemy import LargeBinary, String
from sqlalchemy.dialects.mysql import MEDIUMBLOB
from sqlalchemy.orm import Mapped, mapped_column

DEFAULT_CARD_IMAGE = "/images/logo-scosmetics.png"


class StoredImage:
    image_version: Mapped[str | None] = mapped_column(String(32))
    image_data: Mapped[bytes | None] = mapped_column(
        LargeBinary().with_variant(MEDIUMBLOB(), "mysql"), deferred=True
    )
