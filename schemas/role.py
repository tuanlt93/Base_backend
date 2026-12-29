from enum import IntEnum


class RoleId(IntEnum):
    """Số càng nhỏ quyền càng cao."""
    MANUFACTURER = 0
    ADMIN = 1
    USER = 2
