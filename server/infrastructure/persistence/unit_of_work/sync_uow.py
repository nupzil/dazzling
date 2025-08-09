from typing import Callable

from sqlalchemy.orm import Session


class SyncUnitOfWork:
    def __init__(self, session_factory: Callable[[], Session]):
        self.session: Session
        self._session_factory = session_factory

    def __enter__(self) -> "SyncUnitOfWork":
        self.session = self._session_factory()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        try:
            if exc_type:
                self.session.rollback()
            else:
                self.session.commit()
        finally:
            self.session.close()
