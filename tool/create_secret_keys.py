"""
Tạo SECRET_KEY (khóa ký JWT) trong config/.env.

    python tool/create_secret_keys.py            # chỉ tạo khi chưa có khóa
    python tool/create_secret_keys.py --force    # thay khóa cũ

Chưa có config/.env thì tạo từ config/.env.example. Các dòng khác được giữ nguyên.
Thay khóa làm mọi token đã cấp hết hiệu lực (phải đăng nhập lại), không ảnh hưởng dữ liệu.
Mỗi môi trường nên có khóa riêng. Không commit, không gửi khóa qua chat.
"""
import argparse
import os
import re
import secrets
import sys
from pathlib import Path

CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"
ENV_FILE = CONFIG_DIR / ".env"
EXAMPLE_FILE = CONFIG_DIR / ".env.example"

KEY_BYTES = 32  # HS256 cần khóa tối thiểu 32 byte
KEY_LINE = re.compile(r"^[ \t]*SECRET_KEY[ \t]*=[ \t]*(.*?)[ \t]*$", re.MULTILINE)


def find_key(text: str) -> str:
    match = KEY_LINE.search(text)
    return match.group(1) if match else ""


def set_key(text: str, key: str) -> str:
    line = f"SECRET_KEY={key}"
    if KEY_LINE.search(text):
        return KEY_LINE.sub(line, text, count=1)
    return f"{line}\n{text}"


def main() -> int:
    # Windows mặc định cp1252 khi output bị chuyển hướng, không in được tiếng Việt
    sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Tạo SECRET_KEY trong config/.env")
    parser.add_argument("--force", action="store_true", help="thay khóa đang có")
    force = parser.parse_args().force

    example = EXAMPLE_FILE.read_text(encoding="utf-8")
    text = ENV_FILE.read_text(encoding="utf-8") if ENV_FILE.exists() else example

    current = find_key(text)
    has_key = current not in ("", find_key(example))  # khóa mẫu coi như chưa có
    if has_key and not force:
        print(f"Đã có SECRET_KEY, giữ nguyên: {ENV_FILE}")
        if len(current.encode()) < KEY_BYTES:
            print(f"CẢNH BÁO: khóa ngắn hơn {KEY_BYTES} byte, dễ bị dò. Chạy lại với --force để thay.")
        return 0

    # Ghi ra file tạm rồi thay thế, để không làm hỏng .env nếu bị ngắt giữa chừng
    temp_file = ENV_FILE.with_name(".env.tmp")
    temp_file.write_text(set_key(text, secrets.token_hex(KEY_BYTES)), encoding="utf-8")
    os.replace(temp_file, ENV_FILE)
    print(f"Đã tạo SECRET_KEY mới: {ENV_FILE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
