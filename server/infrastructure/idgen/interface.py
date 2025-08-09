import abc


class IDGen(abc.ABC):

    @abc.abstractmethod
    def generate_id(self) -> int:
        pass
