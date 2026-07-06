#!/usr/bin/env python3
"""
电商商品价格自动化采集与对比工具 —— 命令行入口。

使用示例:
  python main.py --keyword "iPhone 15" --platforms jd,taobao,pdd --output report.html
  python main.py --keyword "无线耳机" --platforms jd,pdd --format json --output result.json
"""
import sys
import logging

import click

from scrapers import JDScraper, TaobaoScraper, PDDScraper
from core import DataCleaner, Analyzer, Reporter

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)

PLATFORM_MAP = {
    "jd": JDScraper,
    "taobao": TaobaoScraper,
    "pdd": PDDScraper,
}


@click.command()
@click.option("--keyword", "-k", required=True, help="搜索关键词，如：iPhone 15")
@click.option(
    "--platforms", "-p",
    default="jd,taobao,pdd",
    help="目标平台，逗号分隔。可选：jd,taobao,pdd。默认全部。",
)
@click.option("--pages", "-pg", default=1, help="每个平台抓取页数，默认 1")
@click.option("--output", "-o", default="report.html", help="输出文件路径，默认 report.html")
@click.option("--format", "-f", "fmt", type=click.Choice(["html", "json"]), default="html",
              help="输出格式：html 或 json，默认 html")
@click.option("--mock-only", is_flag=True, default=False, help="强制使用 Mock 数据（跳过真实请求）")
def cli(keyword: str, platforms: str, pages: int, output: str, fmt: str, mock_only: bool):
    logger.info(f"开始采集：keyword={keyword}, platforms={platforms}, pages={pages}")

    platform_names = [p.strip().lower() for p in platforms.split(",") if p.strip()]
    scrapers = []
    for name in platform_names:
        cls = PLATFORM_MAP.get(name)
        if not cls:
            logger.warning(f"未知平台：{name}，已跳过")
            continue
        inst = cls()
        if mock_only:
            inst.enable_mock_fallback = True
            # 通过 monkey-patch 让 search 直接返回 mock
            from scrapers.mock_data import MockDataGenerator
            gen = MockDataGenerator()
            inst.search = lambda kw, pages=1, n=name, g=gen: g.generate(kw, n, count=8)
        scrapers.append((name, inst))

    if not scrapers:
        logger.error("没有有效的爬虫实例")
        sys.exit(1)

    all_items = []
    for name, scraper in scrapers:
        logger.info(f"[{name}] 开始搜索 ...")
        items = scraper.search(keyword, pages=pages)
        logger.info(f"[{name}] 获取 {len(items)} 条")
        all_items.extend(items)

    # 清洗
    cleaner = DataCleaner()
    cleaned = cleaner.clean(all_items)
    logger.info(f"清洗后剩余 {len(cleaned)} 条")

    # 分析
    analyzer = Analyzer()
    analyzed = analyzer.analyze(cleaned)
    summary = analyzer.summary(analyzed)
    logger.info(f"摘要：{summary}")

    # 报告
    reporter = Reporter()
    if fmt == "json":
        content = reporter.to_json(analyzed, summary)
    else:
        content = reporter.to_html(analyzed, summary, keyword)

    with open(output, "w", encoding="utf-8") as f:
        f.write(content)
    logger.info(f"报告已保存：{output}")


if __name__ == "__main__":
    cli()
