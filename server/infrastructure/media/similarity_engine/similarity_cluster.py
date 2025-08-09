from typing import Dict, List, Tuple

import numpy as np

from infrastructure.media.similarity_engine.index.faiss_phash_index import FaissPhashIndexService
from infrastructure.media.similarity_engine.index.interfaces import VectorIndex


class UnionFind:
    def __init__(self):
        self.parent = {}

    def find(self, x):
        if x not in self.parent:
            self.parent[x] = x
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]

    def union(self, x, y):
        self.parent[self.find(x)] = self.find(y)

    def groups(self) -> Dict[int, List[int]]:
        result = {}
        for node in self.parent:
            root = self.find(node)
            result.setdefault(root, []).append(node)
        return result


def build_vector_similarity_clusters(
    sources: List[Tuple[int, np.ndarray]],
    faiss_index: VectorIndex,
    threshold: float,
    top_k: int,
) -> Tuple[List[List[int]], List[Tuple[int, int, float]]]:
    uf = UnionFind()
    edges = []

    for media_id, vector in sources:
        neighbors = faiss_index.search(vector, top_k)
        items = [(item.id, item.distance) for item in neighbors]
        for neighbor_id, similarity in items:
            if neighbor_id == media_id:
                continue
            if similarity >= threshold:
                uf.union(media_id, neighbor_id)
                edges.append((media_id, neighbor_id, similarity))

    clusters = list(uf.groups().values())
    return clusters, edges


def build_phash_similarity_clusters(
    sources: List[Tuple[int, str]],
    faiss_index: FaissPhashIndexService,
    threshold: float,
    top_k: int,
) -> Tuple[List[List[int]], List[Tuple[int, int, float]]]:
    uf = UnionFind()
    edges = []

    for media_id, phash_hex in sources:
        neighbors = faiss_index.search(phash_hex, top_k)
        items = [(item.id, item.distance) for item in neighbors]
        for neighbor_id, similarity in items:
            if neighbor_id == media_id:
                continue
            if similarity >= threshold:
                uf.union(media_id, neighbor_id)
                edges.append((media_id, neighbor_id, similarity))

    clusters = list(uf.groups().values())
    return clusters, edges
