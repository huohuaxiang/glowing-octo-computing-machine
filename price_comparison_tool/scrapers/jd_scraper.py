"""
京东搜索爬虫。
说明：京东搜索页为服务端渲染 + 部分异步加载，PC 端有一定反爬策略。
本实现优先尝试 requests + BeautifulSoup 解析，若失败则回退到 Mock 数据。
"""
import logging
from typing import List, Dict, Any

from bs4 import BeautifulSoup

from .base_scraper import BaseScraper
from .mock_data import MockDataGenerator

logger = logging.getLogger(__name__)


class JDScraper(BaseScraper):
    platform_name = "jd"

    def search(self, keyword: str, pages: int = 1) -> List[Dict[str, Any]]:
        results = []
        try:
            for page in range(1, pages + 1):
                url = (
                    f"https://search.jd.com/Search?"
                    f"keyword={keyword}&enc=utf-8&page={page * 2 - 1}&s={page * 60 - 56}"
                )
                resp = self._get(url)
                if resp.status_code != 200:
                    logger.warning(f"[{self.platform_name}] 状态码异常: {resp.status_code}")
                    break
                soup = BeautifulSoup(resp.text, "lxml")
                items = soup.select("#J_goodsList .gl-item")
                if not items:
                    items = soup.select(".gl-item")
                for item in items:
                    try:
                        data = self._parse_item(item, keyword)
                        if data:
                            results.append(data)
                    except Exception as e:
                        logger.debug(f"解析单项失败: {e}")
                if not items:
                    break
        except Exception as e:
            logger.warning(f"[{self.platform_name}] 真实抓取失败: {e}")

        if not results and self.enable_mock_fallback:
            logger.info(f"[{self.platform_name}] 使用 Mock 数据")
            gen = MockDataGenerator()
            results = gen.generate(keyword, "jd", count=8)
        return results

    def _parse_item(self, item, keyword: str) -> Dict[str, Any]:
        name_tag = item.select_one(".p-name a em")
        if not name_tag:
            name_tag = item.select_one(".p-name a")
        name = name_tag.get_text(strip=True) if name_tag else keyword

        price_tag = item.select_one(".p-price i")
        price = self.normalize_price(price_tag.get_text(strip=True) if price_tag else "0")

        sales_tag = item.select_one(".p-commit a")
        sales = self.normalize_sales(sales_tag.get_text(strip=True) if sales_tag else "0")

        shop_tag = item.select_one(".p-shop a")
        shop = shop_tag.get_text(strip=True) if shop_tag else "京东自营"

        score_tag = item.select_one(".p-shopnum")
        score = 4.8
        if score_tag:
            txt = score_tag.get_text(strip=True)
            try:
                score = float(txt)
            except ValueError:
                pass

        url_tag = item.select_one(".p-name a")
        url = "https:" + url_tag["href"] if url_tag and url_tag.get("href") else ""

        img_tag = item.select_one(".p-img img")
        image = ""
        if img_tag:
            image = img_tag.get("data-lazy-img") or img_tag.get("src", "")
            if image and not image.startswith("http"):
                image = "https:" + image

        return {
            "name": name,
            "price": price,
            "sales": sales,
            "shop": shop,
            "shop_score": round(score, 1),
            "url": url,
            "platform": "jd",
            "image": image,
            "price_trend": [],
        }
