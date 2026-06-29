#!/usr/bin/env python3
"""本地测试筛选逻辑，无需 API Key。"""

from filter import filter_hospitals

if __name__ == "__main__":
  queries = [
    "请帮我找出欧洲那些拥有腹腔镜机器人、预算超过100万欧元、年手术量大于5000台的医院。",
    "有机器人且预算超过800万",
    "年手术量大于6000台",
  ]

  for q in queries:
    print(f"\n问题: {q}")
    print(f"结果: {filter_hospitals(q)}")
