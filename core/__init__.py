from .cache.redis_cache import RedisCache
from .database.sqlite import SqliteDB
from .mq.redis_mq import RedisMQ
from .security.jwt_sec import JWTSecurity
from .tasks.background_tasks import BackgroundTasks

cache = RedisCache()
db = SqliteDB()
jwt_sec = JWTSecurity()
mq = RedisMQ(cache)
bg_tasks = BackgroundTasks()
