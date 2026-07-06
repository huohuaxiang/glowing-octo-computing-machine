"""
报告生成器：输出 JSON / HTML（含 Chart.js 可视化）。
"""
import json
from typing import List, Dict, Any
from datetime import datetime


class Reporter:
    def to_json(self, items: List[Dict[str, Any]], summary: Dict[str, Any]) -> str:
        return json.dumps({
            "generated_at": datetime.now().isoformat(),
            "summary": summary,
            "items": items,
        }, ensure_ascii=False, indent=2)

    def to_html(self, items: List[Dict[str, Any]], summary: Dict[str, Any], keyword: str) -> str:
        """生成内嵌 Chart.js 的单页 HTML 报告。"""
        items_json = json.dumps(items, ensure_ascii=False)
        summary_json = json.dumps(summary, ensure_ascii=False)

        platform_colors = {
            "jd": "#e1251b",
            "taobao": "#ff5000",
            "pdd": "#e02e24",
        }

        tag_styles = {
            "高性价比": "background:#28a745;color:#fff;",
            "热门推荐": "background:#ff5000;color:#fff;",
            "最低价": "background:#007bff;color:#fff;",
            "高评分店铺": "background:#6f42c1;color:#fff;",
        }

        rows = []
        for idx, item in enumerate(items, 1):
            tags_html = " ".join(
                f'<span style="padding:2px 6px;border-radius:4px;font-size:12px;margin-right:4px;{tag_styles.get(t, '')}">{t}</span>'
                for t in item.get("tags", [])
            )
            trend_json = json.dumps(item.get("price_trend", []), ensure_ascii=False)
            row = f"""
            <tr>
              <td>{idx}</td>
              <td>{item['platform'].upper()}</td>
              <td><a href="{item['url']}" target="_blank">{item['name']}</a></td>
              <td style="color:#e1251b;font-weight:bold;">¥{item['price']}</td>
              <td>{item['sales']}</td>
              <td>{item.get('shop_score','')}</td>
              <td>{item['shop']}</td>
              <td>{tags_html}</td>
              <td><canvas id="trend_{idx}" height="60"></canvas></td>
            </tr>
            <script>
            (function(){{
              var ctx = document.getElementById('trend_{idx}').getContext('2d');
              var trend = {trend_json};
              if(trend.length){{
                new Chart(ctx,{{
                  type:'line',
                  data:{{
                    labels:trend.map(function(t){{return t.date;}}),
                    datasets:[{{
                      data:trend.map(function(t){{return t.price;}}),
                      borderColor:'{platform_colors.get(item['platform'],'#666')}',
                      backgroundColor:'{platform_colors.get(item['platform'],'#666')}20',
                      fill:true,
                      pointRadius:2,
                      tension:0.3
                    }}]
                  }},
                  options:{{
                    plugins:{{legend:{{display:false}},tooltip:{{enabled:false}}}},
                    scales:{{x:{{display:false}},y:{{display:false}}}},
                    maintainAspectRatio:false
                  }}
                }});
              }}
            }})();
            </script>
            """
            rows.append(row)

        rows_html = "\n".join(rows)

        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>价格对比报告 - {keyword}</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<style>
  body{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;background:#f5f5f5;margin:0;padding:20px;}}
  .container{{max-width:1400px;margin:0 auto;background:#fff;border-radius:8px;padding:24px;box-shadow:0 2px 8px rgba(0,0,0,0.08);}}
  h1{{margin-top:0;font-size:24px;}}
  .summary{{display:flex;gap:16px;flex-wrap:wrap;margin-bottom:20px;}}
  .summary-card{{flex:1;min-width:140px;background:#f8f9fa;border-radius:6px;padding:12px 16px;text-align:center;}}
  .summary-card .num{{font-size:22px;font-weight:700;color:#e1251b;}}
  .summary-card .label{{font-size:12px;color:#666;margin-top:4px;}}
  table{{width:100%;border-collapse:collapse;font-size:14px;}}
  th,td{{padding:10px;border-bottom:1px solid #eee;text-align:left;vertical-align:middle;}}
  th{{background:#fafafa;font-weight:600;color:#333;}}
  tr:hover{{background:#f8f9fa;}}
  a{{color:#0066cc;text-decoration:none;}}
  a:hover{{text-decoration:underline;}}
  .chart-wrap{{height:320px;margin-bottom:24px;}}
</style>
</head>
<body>
<div class="container">
  <h1>「{keyword}」价格对比报告</h1>
  <div class="summary">
    <div class="summary-card"><div class="num">{summary.get('total',0)}</div><div class="label">商品总数</div></div>
    <div class="summary-card"><div class="num">¥{summary.get('min_price',0)}</div><div class="label">最低价格</div></div>
    <div class="summary-card"><div class="num">¥{summary.get('max_price',0)}</div><div class="label">最高价格</div></div>
    <div class="summary-card"><div class="num">¥{summary.get('avg_price',0)}</div><div class="label">平均价格</div></div>
  </div>
  <div class="chart-wrap"><canvas id="barChart"></canvas></div>
  <div class="chart-wrap"><canvas id="scatterChart"></canvas></div>
  <table>
    <thead>
      <tr>
        <th>序号</th><th>平台</th><th>商品名称</th><th>价格</th><th>销量</th><th>店铺评分</th><th>店铺</th><th>推荐标签</th><th>7日价格趋势</th>
      </tr>
    </thead>
    <tbody>
      {rows_html}
    </tbody>
  </table>
</div>
<script>
var items = {items_json};
var platforms = {{}};
items.forEach(function(i){{ platforms[i.platform] = (platforms[i.platform]||0)+1; }});

// 柱状图：各平台价格对比 TOP 15
var barCtx = document.getElementById('barChart').getContext('2d');
var topItems = items.slice(0,15);
new Chart(barCtx, {{
  type: 'bar',
  data: {{
    labels: topItems.map(function(i){{ return i.name.substring(0,18); }}),
    datasets: [{{
      label: '价格（元）',
      data: topItems.map(function(i){{ return i.price; }}),
      backgroundColor: topItems.map(function(i){{
        return {{jd:'#e1251b',taobao:'#ff5000',pdd:'#e02e24'}}[i.platform] || '#666';
      }}),
      borderRadius: 4
    }}]
  }},
  options: {{
    responsive: true,
    maintainAspectRatio: false,
    plugins: {{ title: {{ display: true, text: '商品价格对比（前15件）' }} }},
    scales: {{ y: {{ beginAtZero: true }} }}
  }}
}});

// 散点图：价格 vs 销量
var scatterCtx = document.getElementById('scatterChart').getContext('2d');
new Chart(scatterCtx, {{
  type: 'scatter',
  data: {{
    datasets: ['jd','taobao','pdd'].map(function(p){{
      var color = {{jd:'#e1251b',taobao:'#ff5000',pdd:'#e02e24'}}[p];
      return {{
        label: p.toUpperCase(),
        data: items.filter(function(i){{return i.platform===p;}}).map(function(i){{
          return {{x:i.price, y:i.sales}};
        }}),
        backgroundColor: color+'80',
        borderColor: color,
        pointRadius: 5
      }};
    }})
  }},
  options: {{
    responsive: true,
    maintainAspectRatio: false,
    plugins: {{ title: {{ display: true, text: '价格 vs 销量分布' }} }},
    scales: {{
      x: {{ title: {{ display: true, text: '价格（元）' }} }},
      y: {{ title: {{ display: true, text: '销量' }}, type: 'logarithmic' }}
    }}
  }}
}});
</script>
</body>
</html>
"""
        return html
