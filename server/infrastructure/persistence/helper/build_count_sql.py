import re


def transform_sql_for_count(original_sql: str, new_select_clause: str = "COUNT(*)") -> str:
    """
    将 SQL 查询转换为统计用形式，替换主查询中的 SELECT ... FROM 部分，
    并移除 ORDER BY、OFFSET、LIMIT 等语句。

    Args:
        original_sql: 原始完整的 SQL 查询字符串。
        new_select_clause: 用于替换主查询 SELECT 子句的新表达式（默认使用 'COUNT(*)'）。

    Returns:
        转换后的 SQL 查询字符串。
    """
    # 1. 将 SQL 整体分为 CTE 部分 和 主查询部分
    #    - 分组1: 可选的 CTE（WITH 开头）部分
    #    - 分组2: 主查询部分，从 SELECT/INSERT 等语句开始
    cte_splitter_pattern = re.compile(
        r"^\s*(WITH\s+(?:\"?\w+\"?\s+AS\s+\(.*?,\s*)*\"?\w+\"?\s+AS\s+\(.*?\)\s*)?"  # 可选的 CTE 块
        r"(\s*(?:SELECT|INSERT|UPDATE|DELETE|TRUNCATE|CREATE|ALTER|DROP)\b.*)",  # 主查询起始
        re.IGNORECASE | re.DOTALL | re.MULTILINE | re.VERBOSE,
    )

    match = cte_splitter_pattern.match(original_sql)

    if not match:
        # 没有匹配到 WITH 或 SELECT/INSERT 等合法结构
        # 此函数无法识别主查询，可选择抛出异常或返回原始 SQL
        # 当前实现为抛出错误
        raise ValueError("Provided SQL does not contain a recognizable main query (SELECT, INSERT, etc.).")

    cte_part = match.group(1) if match.group(1) else ""
    main_query_part = match.group(2)

    # 2. 从主查询中移除 ORDER BY、OFFSET、LIMIT 等尾部语句
    #    - 这些语句通常在主查询的末尾
    #    - 使用 `$` 匹配结尾，确保从语句尾部清除
    #    - `re.sub` 会清除这些匹配的部分
    #    - 清理顺序很重要：LIMIT/OFFSET 通常在 ORDER BY 后面
    #      使用循环删除可提高鲁棒性
    removed_clauses_pattern = re.compile(
        r"\s*(ORDER BY|LIMIT|OFFSET|FETCH NEXT|FOR UPDATE|FOR SHARE|SKIP LOCKED)\b.*$",
        re.IGNORECASE | re.DOTALL,  # DOTALL 允许匹配跨多行
    )

    # 使用迭代方式确保全部清除
    cleaned_main_query = main_query_part
    while True:
        new_cleaned_main_query = removed_clauses_pattern.sub("", cleaned_main_query)
        if new_cleaned_main_query == cleaned_main_query:
            break  # 没有更多要清理的部分了
        cleaned_main_query = new_cleaned_main_query

    # 3. 替换主查询的 SELECT ... FROM 结构
    #    - 分组1: SELECT（可能包含 DISTINCT）后的部分，直到 FROM 之前
    #    - 分组2: FROM 之后的所有内容
    select_from_pattern = re.compile(
        r"^\s*SELECT\s+(?:DISTINCT\s+)?(.*?)\s+FROM\s+(.*)",  # 匹配 SELECT ... FROM ...
        re.IGNORECASE | re.DOTALL | re.MULTILINE,  # MULTILINE 支持 ^ 匹配多行开头
    )

    # 执行替换：将 new_select_clause 插入 SELECT 与 FROM 之间，保留 FROM 后所有部分
    transformed_main_query = select_from_pattern.sub(
        rf"SELECT {new_select_clause} FROM \2", cleaned_main_query  # \2 表示 FROM 后的部分
    )

    # 4. 拼接 CTE 与替换后的主查询，返回结果
    return (cte_part + transformed_main_query).strip()
