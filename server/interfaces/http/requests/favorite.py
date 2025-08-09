from typing import List
from pydantic import Field
from interfaces.http.requests.base import BaseRequest
from application.contracts.commands import RemoveMediaFromFavoriteCommand, AddMediaToFavoriteCommand


class AddMediaToFavoriteRequest(BaseRequest):
    media_ids: List[str] = Field(..., description="媒体 ID 列表")

    def into(self) -> AddMediaToFavoriteCommand:
        return AddMediaToFavoriteCommand(media_ids=self.media_ids)


class RemoveMediaFromFavoriteRequest(BaseRequest):
    media_ids: List[str] = Field(..., description="媒体 ID 列表")

    def into(self) -> RemoveMediaFromFavoriteCommand:
        return RemoveMediaFromFavoriteCommand(media_ids=self.media_ids)
