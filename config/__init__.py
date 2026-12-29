from utils.load_config import ConfigManager
from utils.paths import resource

env = ConfigManager.load_env(str(resource("config/.env")))
SECRET_KEY = env["SECRET_KEY"]
ALGORITHM = env["ALGORITHM"]
DATABASE_URL = env["DATABASE_URL"]

config_all = ConfigManager.load_yaml(str(resource("config/config.yaml")))
CFG_TOKEN: dict = config_all["CFG_TOKEN"]
CFG_SECURITY: dict = config_all["CFG_SECURITY"]
CFG_RATE_LIMIT: dict = config_all["CFG_RATE_LIMIT"]
CFG_REDIS: dict = config_all["CFG_REDIS"]
CFG_SOCKET: dict = config_all["CFG_SOCKET"]
CFG_SERVER: dict = config_all["CFG_SERVER"]
