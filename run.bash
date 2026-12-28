#!/usr/bin/env bash
# ./run.bash dev : tự reload khi sửa code, chỉ 1 process
# ./run.bash     : chạy thật, cấu hình trong config/config.yaml (CFG_SERVER)
set -e
cd "$(dirname "$0")"

if [ "$1" = "dev" ]; then
    exec uvicorn main:app --host 127.0.0.1 --port 8000 --reload
fi
exec python main.py
