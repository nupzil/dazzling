from litestar import Router
from interfaces.http.endpoints.tasks import TaskController
from interfaces.http.endpoints.admin import AdminController
from interfaces.http.endpoints.media import MediaController
from interfaces.http.endpoints.media_tag import MediaTagController
from interfaces.http.endpoints.media_upload import UploadController
from interfaces.http.endpoints.statistics import StatisticsController
from interfaces.http.endpoints.media_trash import MediaTrashController
from interfaces.http.endpoints.media_group import MediaGroupController
from interfaces.http.endpoints.media_random import MediaRandomController
from interfaces.http.endpoints.media_favorite import MediaFavoriteController
from interfaces.http.endpoints.media_similarity import MediaSimilarityController

"""
1. 如果接口没有返回值，需要标注 status_code=204
2. 依赖注入需要参数名与注入的 key 相同（只能使用字符串作为 key）
3. body 需要使用 data 作为参数名才能生成正确的文档，否则可能识别成 query
"""

routes = [
    Router(
        path="/api/v1",
        route_handlers=[
            TaskController,
            AdminController,
            MediaController,
            UploadController,
            MediaTagController,
            MediaGroupController,
            StatisticsController,
            MediaTrashController,
            MediaRandomController,
            MediaFavoriteController,
            MediaSimilarityController,
        ],
    )
]
