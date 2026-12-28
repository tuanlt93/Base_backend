from utils.load_config import ConfigManager
from utils.paths import resource

env = ConfigManager.load_env(str(resource("config/.env")))
SECRET_KEY = env["SECRET_KEY"]
ALGORITHM = env["ALGORITHM"]
DATABASE_URL = env["DATABASE_URL"]

# Không bắt buộc: chỉ tạo tài khoản manufacturer mặc định khi có đủ cả hai
DEFAULT_ADMIN_EMAIL = env.get("DEFAULT_ADMIN_EMAIL")
DEFAULT_ADMIN_PASSWORD = env.get("DEFAULT_ADMIN_PASSWORD")

config_all = ConfigManager.load_yaml(str(resource("config/config.yaml")))
CFG_TOKEN: dict = config_all["CFG_TOKEN"]
CFG_REDIS: dict = config_all["CFG_REDIS"]
CFG_SOCKET: dict = config_all["CFG_SOCKET"]
CFG_SERVER: dict = config_all["CFG_SERVER"]
