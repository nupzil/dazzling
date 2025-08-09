import abc
import numpy as np
from typing import List, Tuple
from dataclasses import dataclass


@dataclass
class SimilarityResult:
    id: int
    rank: int
    distance: float


class VectorIndex(abc.ABC):
    @abc.abstractmethod
    def add(self, id: int, vec: np.ndarray) -> None: ...

    @abc.abstractmethod
    def add_many(self, vectors: List[Tuple[int, np.ndarray]]) -> None: ...

    @abc.abstractmethod
    def search(self, vector: np.ndarray, top_k: int) -> List[SimilarityResult]: ...

    @abc.abstractmethod
    def rebuild(self, features: List[Tuple[int, np.ndarray]]): ...

    @abc.abstractmethod
    def count(self) -> int: ...

    # 一套粒度更细的 rebuild 机制

    @abc.abstractmethod
    def begin(self): ...

    @abc.abstractmethod
    def commit(self): ...

    @abc.abstractmethod
    def rollback(self): ...

    @abc.abstractmethod
    def push(self, vectors: List[Tuple[int, np.ndarray]]): ...
