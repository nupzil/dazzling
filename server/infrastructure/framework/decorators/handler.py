from typing import Callable, Any, Awaitable


# 注册的 Handler 必须是一个可调用的对象，它应该是一个 factory 函数，他需要返回一个类的实例或者返回一个具体的 handler 方法
# 这里没有办法判断它注册的函数是 factory 还是具体的 handler 方法，默认都是 factory 方法。
def default_handler_factory(factory_fn: Callable, context) -> Callable[[Any], Awaitable[Any]]:
    instance_or_func = factory_fn(context)
    if callable(instance_or_func):
        actual_handler = instance_or_func
    elif hasattr(instance_or_func, "handle") and callable(getattr(instance_or_func, "handle")):
        actual_handler = getattr(instance_or_func, "handle")
    else:
        raise TypeError(
            f"Handler factory function '{factory_fn.__name__}'"
            "must return either a direct callable (function/method) "
            "or an object with a callable 'handle' method."
        )
    return actual_handler
