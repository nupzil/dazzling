from enum import Enum


class MediaType(str, Enum):
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"


class TaskStatus(str, Enum):
    FAILED = "failed"
    PENDING = "pending"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    PROCESSING = "processing"


class SimilarMethod(str, Enum):
    vgg = "vgg"
    phash = "phash"
    resnet = "resnet"


class ImportSourceType(str, Enum):
    OSS = "OSS"
    DIR = "DIR"


class QualityGrade(str, Enum):
    # 明显模糊、小图、表情包等
    low = "low"
    # 普通清晰，适合网页使用
    normal = "normal"
    # 适合 Retina 屏幕使用
    retina = "retina"
    # 高清，可做缩放或裁剪
    retina_plus = "retina_plus"
    # 超清，专业拍摄、单反图
    ultra = "ultra"


class ResolutionLevel(str, Enum):
    SD = "480p"
    HD = "720p"
    FHD = "1080p"
    QHD = "2K"
    UHD = "4K"
    EIGHT_K = "8K"


class SortOrder(str, Enum):
    asc = "ASC"
    desc = "DESC"


class MatchMode(str, Enum):
    or_ = "or"
    and_ = "and"


class SortableFieldEnum(str, Enum):
    def get_sort_table_name(self) -> str:
        raise NotImplementedError()
