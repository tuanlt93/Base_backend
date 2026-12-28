"""
Create a class which only init once
Instruction:
    class foo(metaclass=Singleton)
"""
from __future__ import annotations

from abc import ABCMeta
from threading import RLock

class Singleton(type):
    _instance = {}
    _locks = {}

    def __call__(cls, *args, **kwds):
        if cls not in cls._locks:
            cls._locks[cls] = RLock()
        with cls._locks[cls]:
            if cls not in cls._instance:
                instance = super().__call__(*args, **kwds)
                cls._instance[cls] = instance
        return cls._instance[cls]

class SingletonABCMeta(ABCMeta):
    __instances = {}
    __rlock = RLock()

    def __call__(cls, *args, **kwargs):
        with cls.__rlock:
            if cls not in cls.__instances:
                instance = super().__call__(*args, **kwargs)
                cls.__instances[cls] = instance
        return cls.__instances[cls]