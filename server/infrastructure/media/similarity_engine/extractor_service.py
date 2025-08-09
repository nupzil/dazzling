from .extractor.vgg import VGGFeatureExtractor
from .extractor.resnet import ResNetFeatureExtractor


class FeatureExtractorService:
    def __init__(self, vgg_dim: int):
        self.vgg = VGGFeatureExtractor(dimension=vgg_dim)
        self.resNet = ResNetFeatureExtractor()

    def load_model(self):
        self.vgg.load_model()
        self.resNet.load_model()
