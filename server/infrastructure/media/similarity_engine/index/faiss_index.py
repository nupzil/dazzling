import faiss
import numpy as np
from typing import List, Tuple, Optional

# 需要使用 conda 环境，venv 安装时存在与 torch 的兼容问题，先引入 faiss 会导致崩溃

from .interfaces import VectorIndex, SimilarityResult


# 非线程安全，目前的推荐用法无需考虑线程安全
class FaissIndexService(VectorIndex):
    def __init__(self, dim: int):
        self._dimension = dim
        self._index_idmap = self._create_idmap()
        self._new_index_idmap: Optional[faiss.IndexIDMap] = None

    def _create_idmap(self) -> faiss.IndexIDMap:
        return faiss.IndexIDMap(faiss.IndexFlatIP(self._dimension))

    def add(self, id: int, vec_np: np.ndarray) -> None:
        id_np = np.array([id], dtype="int64")
        vec_np = vec_np.reshape(1, -1).astype("float32")
        faiss.normalize_L2(vec_np)
        self._index_idmap.add_with_ids(vec_np, id_np)

    def remove(self, ids: List[int]) -> None:
        id_np = np.array(ids, dtype=np.int64)
        self._index_idmap.remove_ids(id_np)

    def add_many(self, vectors: List[Tuple[int, np.ndarray]]) -> None:
        if not vectors:
            return
        ids, vecs = zip(*vectors)
        ids_np = np.array(ids, dtype="int64")
        vec_array = np.vstack(vecs).astype("float32")
        faiss.normalize_L2(vec_array)
        self._index_idmap.add_with_ids(vec_array, ids_np)

    def search(self, vector: np.ndarray, top_k: int) -> List[SimilarityResult]:
        assert not (vector.ndim != 1 or vector.shape[0] != self._dimension)

        if vector is None or self._index_idmap.ntotal == 0:
            return []

        vec = vector.reshape(1, -1).astype("float32")
        faiss.normalize_L2(vec)
        distances, indices = self._index_idmap.search(vec, k=min(top_k, self._index_idmap.ntotal))

        return [
            SimilarityResult(rank=rank, distance=dist, id=idx)
            for rank, (dist, idx) in enumerate(zip(distances[0].tolist(), indices[0].tolist()))
        ]

    def rebuild(self, features: List[Tuple[int, np.ndarray]]):
        new_index_idmap = self._create_idmap()

        for i in range(0, len(features), 1000):
            batch = features[i : i + 1000]
            ids, vecs = zip(*batch) if batch else ([], [])
            vecs_np = np.array(vecs, dtype="float32")
            faiss.normalize_L2(vecs_np)
            new_index_idmap.add_with_ids(vecs_np, np.array(ids))

        self._index_idmap = new_index_idmap

    def count(self) -> int:
        return self._index_idmap.ntotal

    # 下面是事务式的 rebuild 方法，能降低内存使用，但是一般建议时使用 rebuild 只要内存放的下，理论上顶多降低将近三分之一的内存

    def begin(self):
        self._new_index_idmap = faiss.IndexIDMap(faiss.IndexFlatIP(self._dimension))

    def commit(self):
        if self._new_index_idmap is None:
            raise RuntimeError("Rebuild session not started. Call begin() first.")
        self._index_idmap = self._new_index_idmap
        self._new_index_idmap = None

    def rollback(self):
        self._new_index_idmap = None

    def push(self, vectors: List[Tuple[int, np.ndarray]]):
        if not vectors:
            return
        if self._new_index_idmap is None:
            raise RuntimeError("Rebuild session not started. Call begin() first.")
        ids, vecs = zip(*vectors) if vectors else ([], [])
        vecs_np = np.array(vecs, dtype="float32")
        faiss.normalize_L2(vecs_np)
        self._new_index_idmap.add_with_ids(vecs_np, np.array(ids))

    def save(self, path: str):
        faiss.write_index(self._index_idmap, path)

    def load(self, path: str):
        self._index_idmap = faiss.read_index(path)
