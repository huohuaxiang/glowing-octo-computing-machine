"""
数据清洗与去重模块。
"""
import hashlib
from typing import List, Dict, Any


class DataCleaner:
    @staticmethod
    def clean(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """执行清洗：去除空值、规范化字段、去重。"""
        cleaned = []
        seen = set()
        for item in items:
            if not item or not item.get("name"):
                continue
            # 规范化 price 与 sales
            price = float(item.get("price") or 0)
            sales = int(item.get("sales") or 0)
            if price <= 0:
                continue
            item["price"] = round(price, 2)
            item["sales"] = sales
            # 去重键：名称 + 店铺 + 平台
            dup_key = hashlib.md5(
                f"{item.get('name','')}|{item.get('shop','')}|{item.get('platform','')}".encode()
            ).hexdigest()
            if dup_key in seen:
                continue
            seen.add(dup_key)
            cleaned.append(item)
        return cleaned

    @staticmethod
    def sort_by_price(items: List[Dict[str, Any]], ascending: bool = True) -> List[Dict[str, Any]]:
        return sorted(items, key=lambda x: x.get("price", float("inf")), reverse=not ascending)
