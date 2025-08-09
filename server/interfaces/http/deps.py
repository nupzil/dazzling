from typing import Annotated
from litestar.di import Provide
from litestar.params import Parameter

from application.contracts.common import Pager


def get_pagination_params(
    page: Annotated[int, Parameter(gt=0, le=999, default=1)],
    page_size: Annotated[int, Parameter(query="pageSize", ge=1, le=100, default=10)],
) -> Pager:
    return Pager(page=page, page_size=page_size)


def get_global_dependencies():
    return {
        "pager": Provide(get_pagination_params, sync_to_thread=False),
    }
