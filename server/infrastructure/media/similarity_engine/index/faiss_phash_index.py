import faiss
import numpy as np
from typing import Optional, List, Tuple

from .interfaces import SimilarityResult


class FaissPhashIndexService:
    def __init__(self, phash_bit_length: int = 64):
        self._dimension = phash_bit_length
        self._phash_bit_length = phash_bit_length
        self._new_index_idmap: Optional[faiss.IndexBinaryIDMap] = None
        self._index_idmap: faiss.IndexBinaryIDMap = self._create_idmap()

    def _create_idmap(self) -> faiss.IndexBinaryIDMap:
        return faiss.IndexBinaryIDMap(faiss.IndexBinaryFlat(self._dimension))

    def _phash_hex_to_binary_np(self, phash_hex: str) -> np.ndarray:
        if len(phash_hex) * 4 != self._phash_bit_length:
            raise ValueError(
                f"pHash string length {len(phash_hex)} does not match expected bit length "
                f"{self._phash_bit_length}. Expected hex string length: {self._phash_bit_length // 4}"
            )

        num_bytes = self._phash_bit_length // 8
        phash_int = int(phash_hex, 16)

        byte_data = phash_int.to_bytes(num_bytes, byteorder="big")

        return np.frombuffer(byte_data, dtype=np.uint8)

    def add(self, id: int, phash_hex: str) -> None:
        vec = self._phash_hex_to_binary_np(phash_hex)

        vec = vec.reshape(1, -1)
        ids = np.array([id], dtype="int64")
        self._index_idmap.add_with_ids(vec, ids)

    def remove(self, ids: List[int]) -> None:
        self._index_idmap.remove_ids(np.array([ids], dtype="int64"))

    def add_many(self, hash_list: List[Tuple[int, str]]) -> None:
        if not hash_list:
            return

        ids, phash_hex_strings = zip(*hash_list)

        binary_vecs = []
        for phash_hex in phash_hex_strings:
            binary_vecs.append(self._phash_hex_to_binary_np(phash_hex))

        vec_array = np.vstack(binary_vecs)
        id_array = np.array(ids, dtype="int64")

        self._index_idmap.add_with_ids(vec_array, id_array)

    def search(self, phash_hex: str, top_k: int) -> List[SimilarityResult]:
        if not phash_hex or self._index_idmap.ntotal == 0:
            return []
        query_vec = self._phash_hex_to_binary_np(phash_hex)
        query_vec = query_vec.reshape(1, -1)

        # search 返回的是距离和索引
        distances, indices = self._index_idmap.search(query_vec, top_k)

        return [
            SimilarityResult(rank=rank, distance=dist / self._phash_bit_length, id=idx)
            for rank, (dist, idx) in enumerate(zip(distances[0].tolist(), indices[0].tolist()))
        ]

    def rebuild(self, hash_list: List[Tuple[int, str]]):
        new_index_idmap = self._create_idmap()

        for i in range(0, len(hash_list), 1000):
            batch = hash_list[i : i + 1000]

            ids = []
            phash_hex_strings = []
            for id_, hash_hex in batch:
                ids.append(id_)
                phash_hex_strings.append(hash_hex)

            binary_vecs = []
            for phash_hex in phash_hex_strings:
                binary_vecs.append(self._phash_hex_to_binary_np(phash_hex))

            vec_array = np.vstack(binary_vecs)
            id_array = np.array(ids, dtype="int64")

            new_index_idmap.add_with_ids(vec_array, id_array)

        self._index_idmap = new_index_idmap

    def count(self) -> int:
        return self._index_idmap.ntotal

    def save(self, path: str):
        faiss.write_index(self._index_idmap, path)

    def load(self, path: str):
        self._index_idmap = faiss.read_index(path)
