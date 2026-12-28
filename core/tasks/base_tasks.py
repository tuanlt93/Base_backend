from abc import abstractmethod

from utils.pattern import SingletonABCMeta


class BaseTasks(metaclass=SingletonABCMeta):

    @abstractmethod
    def start_tasks(self, *args, **kwargs) -> None: ...

    @abstractmethod
    async def stop_tasks(self) -> None: ...
