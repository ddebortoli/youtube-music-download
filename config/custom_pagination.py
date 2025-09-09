from ninja.pagination import LimitOffsetPagination


class CustomLimitOffsetPagination(LimitOffsetPagination):
    def __get_pydantic_core_schema__(self, handler):
        return handler.generate_schema(dict)
