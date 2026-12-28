from __future__ import annotations

import sys
from pathlib import Path

__all__ = ["project_root", "resource", "exists"]

# utils/paths.py -> utils/ -> <gốc project>
_PACKAGE_ROOT = Path(__file__).resolve().parent.parent


def project_root() -> Path:
    """Thư mục gốc của ứng dụng (chứa main.py, assets/, config/)."""
    if getattr(sys, "frozen", False):
        # Khi đóng gói bằng PyInstaller, lấy thư mục chứa file .exe
        return Path(sys.executable).parent
    return _PACKAGE_ROOT


def resource(*parts: str | Path) -> Path:
    """
    Ghép đường dẫn tương đối thành đường dẫn tuyệt đối tính từ gốc project.
    Đường dẫn đã tuyệt đối thì giữ nguyên.
    """
    if not parts:
        return project_root()
    first = Path(parts[0])
    if first.is_absolute():
        return first.joinpath(*parts[1:])
    return project_root().joinpath(*[str(p).replace("\\", "/") for p in parts])


def exists(*parts: str | Path) -> bool:
    """Tiện ích: tài nguyên có tồn tại không."""
    return resource(*parts).exists()
