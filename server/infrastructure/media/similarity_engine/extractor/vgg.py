import torch
import logging
import numpy as np
from PIL import Image
from pathlib import Path
import torch.nn.functional as f
from typing import Optional, List, Union
from torchvision.transforms import transforms
from torchvision.models import vgg16, VGG16_Weights

from .interfaces import FeatureExtractor
from shared import constants


logger = logging.getLogger(__name__)


class VGGFeatureExtractor(FeatureExtractor):

    def __init__(self, dimension: int = constants.VGG_FEATURE_DIM):
        self._dimension = dimension
        self._model: Optional[torch.nn.Module] = None
        self._device: torch.device = torch.device("cpu")
        self._transform: Optional[transforms.Compose] = None

    def dimension(self) -> int:
        return self._dimension

    # 加载模型
    def load_model(self):
        model = vgg16(weights=VGG16_Weights.DEFAULT).to(self._device)
        # 关闭训练模式（加速推理）
        model = model.eval()

        self._model = model
        self._transform = transforms.Compose(
            [
                transforms.Resize((224, 224)),
                transforms.ToTensor(),
                transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
            ]
        )
        logger.info(f"VGG16 模型已加载到 {self._device} 设备")

    def extract_feature(self, *, input_: Union[str, Path, Image.Image, np.ndarray]) -> List[float]:
        if self._model is None or self._transform is None:
            logger.error("模型或转换器未加载，请先调用load_model方法")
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
            features = self._model.features(img_tensor)
            if self._dimension == 512:
                pooled = f.adaptive_avg_pool2d(features, (1, 1))
                flattened = pooled.view(pooled.size(0), -1)
                feature_vec = flattened
            elif self._dimension == 4096:
                flattened = features.view(features.size(0), -1)
                fc6 = self._model.classifier[0](flattened)
                relu_fc6 = f.relu(fc6)
                feature_vec = relu_fc6
            else:
                raise ValueError(f"Unsupported dimension: {self._dimension}, only 512 or 4096 allowed")

            features_np = feature_vec.detach().cpu().numpy()
            return [float(x) for x in features_np[0]]
