"""
淘宝/天猫搜索爬虫。
说明：淘宝搜索严重依赖 JavaScript 渲染与反爬验证，requests 模式基本无法直接获取有效数据。
本实现保留基于 requests 的尝试逻辑，实际运行中几乎必然回退到 Mock 数据。
如需真实抓取，建议接入 Playwright/Selenium 并处理登录与滑块验证码。
"""
import logging
from typing import List, Dict, Any

from .base_scraper import BaseScraper
from .mock_data import MockDataGenerator

logger = logging.getLogger(__name__)


class TaobaoScraper(BaseScraper):
    platform_name = "taobao"

    def search(self, keyword: str, pages: int = 1) -> List[Dict[str, Any]]:
        results = []
        try:
            # 淘宝搜索页需要登录态与 JS 渲染，直接请求通常返回验证码或空页面
            for page in range(1, pages + 1):
                url = (
                    f"https://s.taobao.com/search?q={keyword}&sort=sale-desc&"
                    f"s={(page - 1) * 44}&ie=utf8"
                )
                resp = self._get(url)
                if resp.status_code != 200:
                    logger.warning(f"[{self.platform_name}] 状态码异常: {resp.status_code}")
                    break
                # 若响应体包含验证码特征，直接跳出
                if "captcha" in resp.text.lower() or "安全验证" in resp.text:
                    logger.warning(f"[{self.platform_name}] 触发验证码/反爬")
                    break
                # 简单文本提取兜底（实际很难命中有效结构）
                if "itemlist" not in resp.text:
                    break
        except Exception as e:
            logger.warning(f"[{self.platform_name}] 真实抓取失败: {e}")

        if not results and self.enable_mock_fallback:
            logger.info(f"[{self.platform_name}] 使用 Mock 数据")
            gen = MockDataGenerator()
            results = gen.generate(keyword, "taobao", count=10)
        return results
