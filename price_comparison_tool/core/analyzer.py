"""
分析与推荐模块。
包含性价比评分、标签推荐、统计摘要。
"""
import statistics
from typing import List, Dict, Any


class Analyzer:
    TAG_HIGH_VALUE = "高性价比"
    TAG_HOT = "热门推荐"
    TAG_LOWEST_PRICE = "最低价"
    TAG_BEST_SHOP = "高评分店铺"

    def analyze(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if not items:
            return []

        prices = [i["price"] for i in items]
        sales_list = [i["sales"] for i in items]
        scores = [i.get("shop_score", 0) or 0 for i in items]

        min_price = min(prices)
        max_price = max(prices)
        avg_price = statistics.mean(prices) if len(prices) > 1 else prices[0]
        max_sales = max(sales_list) if sales_list else 1
        max_score = max(scores) if scores else 5.0

        # 计算综合性价比得分
        for item in items:
            price = item["price"]
            sales = item["sales"]
            score = item.get("shop_score", 0) or 0

            # 价格分（越低越好，线性归一化后反向）
            if max_price > min_price:
                price_score = 1 - (price - min_price) / (max_price - min_price)
            else:
                price_score = 1.0

            # 销量分
            sales_score = sales / max_sales if max_sales else 0

            # 评分分
            score_norm = score / max_score if max_score else 0

            # 综合权重：价格 0.5，销量 0.25，评分 0.25
            value_score = price_score * 0.5 + sales_score * 0.25 + score_norm * 0.25
            item["value_score"] = round(value_score, 3)

        # 排序综合得分
        items.sort(key=lambda x: x["value_score"], reverse=True)

        # 打标签
        n = len(items)
        high_value_threshold = items[int(n * 0.2)]["value_score"] if n >= 5 else items[0]["value_score"] if items else 0

        for item in items:
            tags = []
            if item["value_score"] >= high_value_threshold:
                tags.append(self.TAG_HIGH_VALUE)
            if item["sales"] >= max_sales * 0.9 and item.get("shop_score", 0) >= 4.5:
                tags.append(self.TAG_HOT)
            if item["price"] == min_price:
                tags.append(self.TAG_LOWEST_PRICE)
            if item.get("shop_score", 0) >= 4.8:
                tags.append(self.TAG_BEST_SHOP)
            item["tags"] = tags

        # 最终按价格从低到高排序（用户需求）
        items.sort(key=lambda x: x["price"])
        return items

    def summary(self, items: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not items:
            return {}
        prices = [i["price"] for i in items]
        platforms = {}
        for i in items:
            platforms[i["platform"]] = platforms.get(i["platform"], 0) + 1
        return {
            "total": len(items),
            "min_price": min(prices),
            "max_price": max(prices),
            "avg_price": round(statistics.mean(prices), 2),
            "platform_distribution": platforms,
        }
