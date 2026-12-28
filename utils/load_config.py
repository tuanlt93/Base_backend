from __future__ import annotations

from utils.logger import Logger
import json
import yaml
import os
import sys

class ConfigManager:

    @staticmethod
    def resource_path(relative_path):
        """
        Tìm đường dẫn file theo thứ tự ưu tiên:
        1. Cùng thư mục với file .exe (khi chạy PyInstaller) -> Cho phép tùy chỉnh cấu hình bên ngoài
        2. Thư mục hiện tại (CWD)
        3. Trong thư mục tạm sys._MEIPASS (nếu đóng gói bundle data vào exe)
        """
        relative_path = str(relative_path)

        # 1. Kiểm tra cùng thư mục chứa file .exe (khi chạy bản build PyInstaller)
        if getattr(sys, 'frozen', False):
            exe_dir = os.path.dirname(sys.executable)
            candidate = os.path.join(exe_dir, relative_path)
            if os.path.exists(candidate):
                return candidate

        # 2. Kiểm tra trong thư mục hiện tại
        candidate_cwd = os.path.abspath(relative_path)
        if os.path.exists(candidate_cwd):
            return candidate_cwd

        # 3. Kiểm tra trong sys._MEIPASS (nếu có nhúng data vào exe)
        if hasattr(sys, '_MEIPASS'):
            candidate_mei = os.path.join(sys._MEIPASS, relative_path)
            if os.path.exists(candidate_mei):
                return candidate_mei

        # Mặc định trả về đường dẫn cạnh exe hoặc CWD
        if getattr(sys, 'frozen', False):
            return os.path.join(os.path.dirname(sys.executable), relative_path)
        return candidate_cwd

    @staticmethod
    def writable_path(relative_path):
        """ Get absolute path for writable user data files (e.g. temporary.json).
        Always resolves relative to the executable/script directory, NOT _MEIPASS.
        This ensures data persists across app restarts when using PyInstaller --onefile.
        """
        if getattr(sys, 'frozen', False):
            # When built as exe, store next to the .exe file
            base_path = os.path.dirname(sys.executable)
        else:
            base_path = os.path.abspath(".")
        return os.path.join(base_path, relative_path)

    @staticmethod
    def load_yaml(path: str = "config.yaml") -> dict:
        full_path = ConfigManager.resource_path(path)
        if os.path.exists(full_path):
            with open(full_path, 'r') as file:
                config = yaml.safe_load(file)
            return config
        else:
            Logger().error(f"Error load file: {path}")
            raise FileNotFoundError(f"Config file not found: {path}")


    @staticmethod
    def load_env(path: str = ".env") -> dict:
        if os.path.exists(path):
            env = {}
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue

                    if "=" in line:
                        key, value = line.split("=", 1)
                        env[key.strip()] = value.strip()
            return env
        else:
            Logger().error(f"Error load file: {path}")
            raise FileNotFoundError(f"Config file not found: {path}")


    @staticmethod
    def load_json(path: str = "temp.json") -> dict:
        full_path = ConfigManager.writable_path(path)
        if os.path.exists(full_path):
            with open(full_path, 'r', encoding='utf-8') as f:
                datas = json.load(f)
                return datas
        else:
            Logger().error(f"Error load file: {path}")
            raise FileNotFoundError(f"Config file not found: {path}")


    @staticmethod
    def save_json(path: str, datas: dict):
        full_path = ConfigManager.writable_path(path)
        try:
            os.makedirs(os.path.dirname(full_path), exist_ok=True) if os.path.dirname(full_path) else None
            with open(full_path, 'w', encoding='utf-8') as f:
                json.dump(datas, f, indent=4, ensure_ascii=False)
        except Exception as e:
            Logger().error(f"Error save file: {full_path} - {e}")
            raise

    @staticmethod
    def update_json(path: str, update_data: dict) -> dict:
        try:
            datas = ConfigManager.load_json(path)
        except Exception:
            datas = {}
        datas.update(update_data)
        ConfigManager.save_json(path, datas)
        return datas

            


# env = load_env()

# SECRET_KEY = env.get("SECRET_KEY")

# print("SECRET_KEY =", SECRET_KEY)
