"""
拼多多搜索爬虫。
说明：拼多多为 SPA 应用，商品列表通过接口返回加密/签名参数，requests 无法直接复现。
本实现保留接口探查结构，实际运行中回退到 Mock 数据。
"""
import logging
from typing import List, Dict, Any

from .base_scraper import BaseScraper
from .mock_data import MockDataGenerator

logger = logging.getLogger(__name__)


class PDDScraper(BaseScraper):
    platform_name = "pdd"

    def search(self, keyword: str, pages: int = 1) -> List[Dict[str, Any]]:
        results = []
        try:
            for page in range(1, pages + 1):
                # 拼多多公开接口需要 anti-content 签名，直接请求会失败
                url = (
                    f"https://mobile.yangkeduo.com/search_result.html?"
                    f"search_key={keyword}&page={page}"
                )
                resp = self._get(url)
                if resp.status_code != 200:
                    logger.warning(f"[{self.platform_name}] 状态码异常: {resp.status_code}")
                    break
                if "anti-content" in resp.text or "验证码" in resp.text:
                    logger.warning(f"[{self.platform_name}] 触发反爬")
                    break
        except Exception as e:
            logger.warning(f"[{self.platform_name}] 真实抓取失败: {e}")

        if not results and self.enable_mock_fallback:
            logger.info(f"[{self.platform_name}] 使用 Mock 数据")
            gen = MockDataGenerator()
            results = gen.generate(keyword, "pdd", count=10)
        return results
