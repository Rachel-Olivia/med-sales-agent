import re

from data import hospitals


def _parse_budget(query: str) -> int:
    """从自然语言中解析预算下限，默认 700 万（欧元）。"""
    wan_euro_match = re.search(r"(\d+(?:\.\d+)?)\s*万\s*欧元", query)
    if wan_euro_match:
        return int(float(wan_euro_match.group(1)) * 10_000)

    euro_match = re.search(r"(\d+(?:\.\d+)?)\s*欧元", query)
    if euro_match:
        return int(float(euro_match.group(1)))

    wan_match = re.search(r"(\d+(?:\.\d+)?)\s*万", query)
    if wan_match:
        return int(float(wan_match.group(1)) * 10_000)

    num_match = re.search(r"预算[^\d]*(\d{4,})", query)
    if num_match:
        return int(num_match.group(1))

    return 7_000_000


def _parse_surgeries(query: str) -> int:
    """从自然语言中解析年手术量下限，默认 200 台。"""
    surgery_match = re.search(r"(\d+(?:\.\d+)?)\s*万?\s*台", query)
    if surgery_match:
        value = float(surgery_match.group(1))
        return int(value * 10_000) if value < 100 else int(value)

    num_match = re.search(r"手术量[^\d]*(\d+)", query)
    if num_match:
        return int(num_match.group(1))

    return 200


def _requires_robot(query: str) -> bool:
    """判断是否需要腹腔镜机器人。"""
    if re.search(r"没有|无机器人|不需要机器人", query):
        return False
    return bool(re.search(r"机器人|腹腔镜", query))


def filter_hospitals(query: str) -> str:
    """根据用户查询筛选符合条件的欧洲医院。"""
    min_budget = _parse_budget(query)
    min_surgeries = _parse_surgeries(query)
    need_robot = _requires_robot(query)

    result = []
    for hospital in hospitals:
        if need_robot and not hospital["has_robot"]:
            continue
        if hospital["budget_for_robot"] < min_budget:
            continue
        if hospital["annual_surgeries"] < min_surgeries:
            continue
        result.append(f"{hospital['name']}（{hospital['country']}）")

    if not result:
        return "没有找到符合所有条件的医院。"

    return "符合条件的医院有：" + "、".join(result)
