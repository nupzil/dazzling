from typing import Callable, List, Optional

from infrastructure.config.schema import Configure


class ConfigReloadedEvent:
    pass


class ConfigManager:
    """
    其实都不需要加锁，因为这里配置都需要动态调研 get_config 方法获取，并且 _config 是只读的，修改是替换 _config
    对于配置来说，没有必须拿到最小配置的说法，配置更新只是说下一次拿到的就是最新的就行了，也就是说，无需加锁
    """

    def __init__(self):
        self._config: Optional[Configure] = None
        self._load_config()
        self._watch_change()

    def _load_config(self) -> Configure:
        self._config = Configure()  # type:ignore
        return self._config

    # 启动时监听配置变化：为后续接入配置中心做预留
    def _watch_change(self):
        self._config = Configure()

    # 轻量级，不加锁，就算拿到旧的也没事，只需保证下次是新的就行
    def get_config(self) -> Configure:
        return self._config

    # 监听一些具体的配置变更，在其发生变更时触发回调，在收到回调时你应该再次调用 get_config 方法获取最新全部配置
    def on_change(self, *, configures: List[str], callback: Callable[[], None]):
        pass
