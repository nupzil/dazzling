import torch
import logging
import numpy as np
from PIL import Image
from pathlib import Path
from torchvision import transforms
from typing import List, Optional, Union
from torchvision.models import resnet50, ResNet50_Weights

from .interfaces import FeatureExtractor

logger = logging.getLogger(__name__)


class ResNetFeatureExtractor(FeatureExtractor):

    def __init__(self):
        self._dimension = 2048
        self._model: Optional[torch.nn.Module] = None
        self._device: torch.device = torch.device("cpu")
        self._transform: Optional[transforms.Compose] = None

    def dimension(self) -> int:
        return self._dimension

    def load_model(self):
        model = resnet50(weights=ResNet50_Weights.DEFAULT)
        model = model.eval()
        # 移除最后的 FC 层，只保留 avg pool 输出
        self._model = torch.nn.Sequential(*list(model.children())[:-1]).to(self._device)

        self._transform = transforms.Compose(
            [
                transforms.Resize((224, 224)),
                transforms.ToTensor(),
                transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
            ]
        )
        logger.info(f"ResNet50 模型已加载到 {self._device} 设备")

    def extract_feature(self, *, input_: Union[str, Path, Image.Image, np.ndarray]) -> List[float]:
        if self._model is None or self._transform is None:
            raise RuntimeError("模型未加载")

        imag_data: Image.Image
        if isinstance(input_, (str, Path)):
            imag_data = Image.open(input_)
        elif isinstance(input_, np.ndarray):
            imag_data = Image.fromarray(input_)
        elif isinstance(input_, Image.Image):
            imag_data = input_
        else:
            raise TypeError(f"Unsupported input type: {type(input_)}")

        # 强制 RGB，避免模型兼容问题
        imag_data = imag_data.convert("RGB")

        img_tensor = self._transform(imag_data).unsqueeze(0).to(self._device)
        with torch.no_grad():
            features = self._model(img_tensor)
            flattened = features.view(features.size(0), -1)
            features_np = flattened.cpu().numpy()
            return [float(x) for x in features_np[0]]
