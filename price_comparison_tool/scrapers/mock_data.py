"""
Mock 数据生成器。
当真实爬虫因网络/反爬限制无法返回数据时，自动使用此模块生成逼真的演示数据。
数据基于关键词确定性随机生成，保证相同关键词多次运行结果一致。
"""
import random
import hashlib
from datetime import datetime, timedelta
from typing import List, Dict, Any


class MockDataGenerator:
    PLATFORMS = {
        "jd": {
            "prefixes": ["京东自营", "京东超市", "京东国际", "京东京造", "京东好物"],
            "shops": ["京东自营旗舰店", "品牌官方旗舰店", "京东超市", "京东国际自营", "京东数码专营店"],
            "price_factor": 1.15,
            "score_base": 4.6,
            "sales_factor": 0.8,
            "url_tpl": "https://item.jd.com/{sku}.html",
        },
        "taobao": {
            "prefixes": ["淘宝精选", "天猫超市", "聚划算", "淘工厂", "淘宝心选"],
            "shops": ["天猫官方旗舰店", "淘宝金牌卖家", "天猫国际", "企业店铺", "天猫超市"],
            "price_factor": 1.0,
            "score_base": 4.5,
            "sales_factor": 1.2,
            "url_tpl": "https://item.taobao.com/item.htm?id={sku}",
        },
        "pdd": {
            "prefixes": ["百亿补贴", "限时秒杀", "拼多多精选", "厂家直销", "拼单特惠"],
            "shops": ["品牌百亿补贴店", "厂家直销店", "拼多多旗舰店", "拼单专营店", "百亿补贴官方"],
            "price_factor": 0.75,
            "score_base": 4.3,
            "sales_factor": 1.8,
            "url_tpl": "https://mobile.yangkeduo.com/goods.html?goods_id={sku}",
        },
    }

    ADJECTIVES = [
        "新款", "正品", "原装", "高清", "智能", "便携", "迷你", "超薄", "静音",
        "极速", "豪华", "升级版", "标准版", "专业版", "青春版", "旗舰版", "5G版",
    ]

    def __init__(self, seed: str = ""):
        self.seed = seed

    def _rng(self, keyword: str, platform: str, index: int) -> random.Random:
        """基于关键词+平台+序号生成确定性随机数生成器。"""
        raw = f"{self.seed}|{keyword}|{platform}|{index}"
        hash_val = int(hashlib.md5(raw.encode("utf-8")).hexdigest(), 16)
        return random.Random(hash_val)

    def generate(self, keyword: str, platform: str, count: int = 8) -> List[Dict[str, Any]]:
        conf = self.PLATFORMS.get(platform, self.PLATFORMS["taobao"])
        results = []
        base_price = self._estimate_base_price(keyword)
        now = datetime.now()

        for i in range(count):
            rng = self._rng(keyword, platform, i)
            price = round(base_price * conf["price_factor"] * rng.uniform(0.7, 1.4), 2)
            sales = int(5000 * conf["sales_factor"] * rng.uniform(0.1, 5.0))
            score = round(min(5.0, conf["score_base"] + rng.uniform(-0.4, 0.3)), 1)

            adj = rng.choice(self.ADJECTIVES)
            prefix = rng.choice(conf["prefixes"])
            name = f"{prefix} {adj} {keyword}"

            sku = rng.randint(10000000000, 99999999999)
            url = conf["url_tpl"].format(sku=sku)

            # 生成7天价格趋势
            trend = []
            for d in range(6, -1, -1):
                day = now - timedelta(days=d)
                delta = rng.uniform(-0.05, 0.05) * price
                trend.append({
                    "date": day.strftime("%m-%d"),
                    "price": round(price + delta, 2)
                })

            results.append({
                "name": name,
                "price": price,
                "sales": sales,
                "shop": rng.choice(conf["shops"]),
                "shop_score": score,
                "url": url,
                "platform": platform,
                "image": "",
                "price_trend": trend,
            })
        return results

    def _estimate_base_price(self, keyword: str) -> float:
        """根据关键词粗略估计基准价格。"""
        keyword = keyword.lower()
        # 电子产品
        if any(k in keyword for k in ["iphone", "手机", "ipad", "macbook", "笔记本", "电脑", "显卡", "相机", "switch"]):
            return random.uniform(3000, 9000)
        if any(k in keyword for k in ["耳机", "键盘", "鼠标", "充电器", "数据线", "充电宝"]):
            return random.uniform(80, 600)
        # 家电
        if any(k in keyword for k in ["空调", "冰箱", "洗衣机", "电视", "热水器", "微波炉"]):
            return random.uniform(1500, 6000)
        if any(k in keyword for k in ["电饭煲", "榨汁机", "吹风机", "吸尘器", "扫地机器人"]):
            return random.uniform(300, 2500)
        # 日用
        if any(k in keyword for k in ["洗发水", "沐浴露", "洗衣液", "纸巾", "口罩", "牙膏"]):
            return random.uniform(20, 150)
        # 服饰
        if any(k in keyword for k in ["鞋", "衣服", "裤子", "外套", "包包", "手表"]):
            return random.uniform(100, 800)
        # 食品
        if any(k in keyword for k in ["牛奶", "零食", "咖啡", "茶叶", "水果", "大米", "油"]):
            return random.uniform(30, 200)
        return random.uniform(50, 500)
