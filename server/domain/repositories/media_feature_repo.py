from abc import ABC, abstractmethod
from typing import AsyncGenerator

from infrastructure.persistence.models import ImageFeature, VideoFeature


class IMediaFeatureRepository(ABC):

    # 流式拉取所有的图片特征数据
    @abstractmethod
    async def stream_image_features(self, session) -> AsyncGenerator[ImageFeature, None]: ...

    # 流式拉取所有的视频特征数据
    @abstractmethod
    async def stream_video_features(self, session) -> AsyncGenerator[VideoFeature, None]: ...
