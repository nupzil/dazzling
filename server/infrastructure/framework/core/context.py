class ContextAbstract:

    def validate(self):
        missing = []
        # 遍历所有类型注解的属性名
        for name in self.__annotations__:
            # 取属性值
            value = getattr(self, name, None)
            if value is None:
                missing.append(name)
        if missing:
            raise RuntimeError(f"Context 未初始化的属性: {missing}")
