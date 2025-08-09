from typing import Mapping

from shared.enums import SortableFieldEnum


def resolve_order_field(field: SortableFieldEnum, table_alias_map: Mapping[str, str]) -> str:
    table_name = field.get_sort_table_name()
    alias = table_alias_map.get(table_name)
    if alias is None:
        raise ValueError(f"No alias found for table: {table_name}")
    return f"{alias}.{field.value}"
