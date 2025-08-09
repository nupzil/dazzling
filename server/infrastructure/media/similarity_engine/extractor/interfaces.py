import abc
from pathlib import Path
from typing import Union
from PIL import Image
import numpy as np


class FeatureExtractor(abc.ABC):
    @abc.abstractmethod
    def dimension(self) -> int: ...

    @abc.abstractmethod
    def load_model(self) -> int: ...

    @abc.abstractmethod
    def extract_feature(self, *, input_: Union[str, Path, Image.Image, np.ndarray]) -> np.ndarray: ...
