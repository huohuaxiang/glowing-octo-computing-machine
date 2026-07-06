#!/usr/bin/env python3
"""
电商价格对比工具 —— Web 演示服务。
启动：python web_app.py
访问：http://127.0.0.1:5000
"""
import json
import logging
from datetime import datetime

from flask import Flask, render_template, request, jsonify

from scrapers import JDScraper, TaobaoScraper, PDDScraper
from scrapers.mock_data import MockDataGenerator
from core import DataCleaner, Analyzer, Reporter

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

app = Flask(__name__)

PLATFORM_MAP = {
    "jd": JDScraper,
    "taobao": TaobaoScraper,
    "pdd": PDDScraper,
}


def build_example_data():
    """初始化示例数据：关键词 "无线蓝牙耳机" 在三大平台的模拟结果。"""
    keyword = "无线蓝牙耳机"
    gen = MockDataGenerator(seed="demo")
    all_items = []
    for p in ["jd", "taobao", "pdd"]:
        all_items.extend(gen.generate(keyword, p, count=6))
    cleaner = DataCleaner()
    cleaned = cleaner.clean(all_items)
    analyzer = Analyzer()
    analyzed = analyzer.analyze(cleaned)
    summary = analyzer.summary(analyzed)
    return keyword, analyzed, summary


def run_search(keyword: str, platforms: list, pages: int = 1):
    scrapers = []
    for name in platforms:
        cls = PLATFORM_MAP.get(name)
        if cls:
            scrapers.append((name, cls()))
    all_items = []
    for name, scraper in scrapers:
        try:
            items = scraper.search(keyword, pages=pages)
            all_items.extend(items)
        except Exception as e:
            logger.error(f"[{name}] 搜索异常: {e}")
    cleaner = DataCleaner()
    cleaned = cleaner.clean(all_items)
    analyzer = Analyzer()
    analyzed = analyzer.analyze(cleaned)
    summary = analyzer.summary(analyzed)
    return analyzed, summary


@app.route("/")
def index():
    example_keyword, example_items, example_summary = build_example_data()
    return render_template(
        "index.html",
        example_keyword=example_keyword,
        example_items=json.dumps(example_items, ensure_ascii=False),
        example_summary=json.dumps(example_summary, ensure_ascii=False),
    )


@app.route("/api/search", methods=["POST"])
def api_search():
    data = request.get_json(force=True) or {}
    keyword = data.get("keyword", "").strip()
    platforms = data.get("platforms", ["jd", "taobao", "pdd"])
    pages = int(data.get("pages", 1))
    if not keyword:
        return jsonify({"error": "关键词不能为空"}), 400
    items, summary = run_search(keyword, platforms, pages)
    return jsonify({
        "keyword": keyword,
        "summary": summary,
        "items": items,
        "generated_at": datetime.now().isoformat(),
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
