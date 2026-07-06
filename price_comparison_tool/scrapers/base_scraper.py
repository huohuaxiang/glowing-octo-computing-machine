"""
爬虫基类，定义统一接口与通用工具方法。
"""
import time
import random
import logging
from abc import ABC, abstractmethod
from typing import List, Dict, Any

import requests
from bs4 import BeautifulSoup

try:
    from fake_useragent import UserAgent
    ua = UserAgent(fallback="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
except Exception:
    ua = None

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


class BaseScraper(ABC):
    platform_name: str = "base"
    enable_mock_fallback: bool = True

    def __init__(self, delay: tuple = (1, 3), timeout: int = 15):
        self.delay = delay
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(self._default_headers())

    def _default_headers(self) -> Dict[str, str]:
        user_agent = ua.random if ua else (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
        )
        return {
            "User-Agent": user_agent,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
        }

    def _sleep(self):
        time.sleep(random.uniform(*self.delay))

    def _get(self, url: str, **kwargs) -> requests.Response:
        self._sleep()
        logger.info(f"[{self.platform_name}] GET {url}")
        return self.session.get(url, timeout=self.timeout, **kwargs)

    @abstractmethod
    def search(self, keyword: str, pages: int = 1) -> List[Dict[str, Any]]:
        """
        按关键词搜索商品，返回标准化商品列表。
        每个商品字段：
        - name: 商品名称
        - price: 价格（float）
        - sales: 销量（int，若无法获取则为0）
        - shop: 店铺名称
        - shop_score: 店铺评分（float，0-5）
        - url: 商品链接
        - platform: 平台标识
        - image: 商品图片链接（可选）
        """
        ...

    def normalize_price(self, raw: Any) -> float:
        if raw is None:
            return 0.0
        if isinstance(raw, (int, float)):
            return float(raw)
        text = str(raw).replace("￥", "").replace(",", "").replace("+", "").strip()
        try:
            return float(text)
        except ValueError:
            return 0.0

    def normalize_sales(self, raw: Any) -> int:
        if raw is None:
            return 0
        if isinstance(raw, int):
            return raw
        text = str(raw).replace(",", "").replace("+", "").strip()
        multipliers = {"万": 10000, "千": 1000, "百": 100, "亿": 100000000}
        for suffix, factor in multipliers.items():
            if suffix in text:
                try:
                    num = float(text.replace(suffix, ""))
                    return int(num * factor)
                except ValueError:
                    return 0
        try:
            return int(float(text))
        except ValueError:
            return 0
