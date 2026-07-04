"""Phase 7: Generate multi-stock visualization HTML panel"""
import json

WORK = "C:/Users/jiaji/WorkBuddy/2026-06-28-22-33-02"

with open(f"{WORK}/all_stocks_chart_data.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# Embed data directly
data_json = json.dumps(data, ensure_ascii=False)

html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>五股对比 — 中芯国际 · 比亚迪 · 长江电力</title>
<script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
<style>
  *,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
  body{{background:#0d1117;color:#e6edf3;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;min-height:100vh}}
  .header{{padding:24px 40px 16px;border-bottom:1px solid #21262d;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px}}
  .title{{font-size:20px;font-weight:700}}
  .subtitle{{font-size:12px;color:#7d8590;margin-top:4px}}
  .tabs{{display:flex;gap:0;padding:0 40px;border-bottom:1px solid #21262d}}
  .tab-btn{{padding:10px 20px;border:none;background:none;color:#8b949e;cursor:pointer;font-size:13px;border-bottom:2px solid transparent;transition:all .15s}}
  .tab-btn:hover{{color:#e6edf3}}
  .tab-btn.active{{color:#58a6ff;border-bottom-color:#58a6ff}}
  .panel{{display:none;padding:20px 40px 32px}}
  .panel.active{{display:block}}
  .chart{{width:100%;height:420px;margin-bottom:20px}}
  .wide-chart{{width:100%;height:520px;margin-bottom:20px}}
  .footer{{text-align:center;padding:16px;font-size:12px;color:#484f58;border-top:1px solid #21262d}}
  .stats-row{{display:flex;gap:20px;flex-wrap:wrap;margin-bottom:16px}}
  .stat-card{{background:#161b22;border:1px solid #21262d;border-radius:8px;padding:12px 16px;min-width:140px;flex:1}}
  .stat-card .label{{font-size:11px;color:#7d8590}}
  .stat-card .value{{font-size:18px;font-weight:700;margin-top:4px}}
  .stat-card .sub{{font-size:12px;margin-top:2px}}
  .up{{color:#f85149}}.down{{color:#3fb950}}
</style>
</head>
<body>

<div class="header">
  <div>
    <div class="title">五股历史行情对比</div>
    <div class="subtitle">中芯国际 · 比亚迪 (A+H) · 长江电力 &nbsp;|&nbsp; 2022-01 ~ 2026-06 &nbsp;|&nbsp; Tushare Pro</div>
  </div>
</div>

<div class="tabs">
  <button class="tab-btn active" data-panel="returns">累计收益率</button>
  <button class="tab-btn" data-panel="kline">K线 &amp; 成交量</button>
  <button class="tab-btn" data-panel="corr">相关性矩阵</button>
</div>

<div class="panel active" id="panel-returns">
  <div class="stats-row" id="stats-cards"></div>
  <div class="chart" id="chart-returns"></div>
  <div style="margin-top:8px">
    <span style="font-size:12px;color:#7d8590">说明: 以首个共同交易日 (2022-01-04) 为基准 100，比较累计收益走势。688981使用前复权价，其余暂用原始价。</span>
  </div>
</div>

<div class="panel" id="panel-kline">
  <div class="tabs" style="padding:0;border-bottom:1px solid #21262d;margin-bottom:12px">
    <button class="tab-btn active" data-stock="688981.SH">中芯A</button>
    <button class="tab-btn" data-stock="00981.HK">中芯H</button>
    <button class="tab-btn" data-stock="002594.SZ">比亚迪A</button>
    <button class="tab-btn" data-stock="01211.HK">比亚迪H</button>
    <button class="tab-btn" data-stock="600900.SH">长电</button>
  </div>
  <div class="chart" id="chart-kline"></div>
  <div id="chart-kline-info" style="font-size:12px;color:#7d8590;margin-top:-12px"></div>
</div>

<div class="panel" id="panel-corr">
  <div class="wide-chart" id="chart-corr"></div>
</div>

<div class="footer">
  数据截至 2026-06-30 &middot; 仅供参考，不构成投资建议
</div>

<script>
const DATA = {data_json};

const COLORS = {{
  "688981.SH": "#f85149",
  "00981.HK":  "#ff7b72",
  "002594.SZ": "#58a6ff",
  "01211.HK":  "#79c0ff",
  "600900.SH": "#3fb950"
}};

// ===== Panel switching =====
document.querySelectorAll(".tab-btn[data-panel]").forEach(b => {{
  b.onclick = () => {{
    document.querySelectorAll(".tab-btn[data-panel]").forEach(x => x.classList.remove("active"));
    b.classList.add("active");
    document.querySelectorAll(".panel").forEach(p => p.classList.remove("active"));
    document.getElementById("panel-" + b.dataset.panel).classList.add("active");
    if (b.dataset.panel === "returns") resizeCharts([chartReturns]);
    if (b.dataset.panel === "kline") resizeCharts([chartKline]);
    if (b.dataset.panel === "corr") resizeCharts([chartCorr]);
  }};
}});

// ===== Cumulative returns =====
const chartReturns = echarts.init(document.getElementById("chart-returns"), "dark");

(function buildReturns() {{
  const aCodes = ["688981.SH","002594.SZ","600900.SH"];
  const names = ["中芯国际-A","比亚迪-A","长江电力"];
  const series = aCodes.map((code, i) => {{
    const d = DATA[code];
    const adjClose = d.adj_close;
    const base = adjClose[0];
    const values = adjClose.map(v => +(v / base * 100).toFixed(2));
    return {{
      name: names[i], type: "line", data: values,
      showSymbol: false, smooth: true,
      lineStyle: {{ width: 2, color: COLORS[code] }},
      itemStyle: {{ color: COLORS[code] }}
    }};
  }});

  const xDates = DATA["688981.SH"].dates;

  // Stats cards
  const lastIdx = xDates.length - 1;
  let html = "";
  aCodes.forEach((code, i) => {{
    const d = DATA[code];
    const v = +(d.adj_close[lastIdx] / d.adj_close[0] * 100 - 100).toFixed(1);
    const cls = v >= 0 ? "up" : "down";
    html += `<div class="stat-card"><div class="label">${{names[i]}}</div>
      <div class="value ${{cls}}">${{v >= 0 ? "+" : ""}}${{v}}%</div>
      <div class="sub" style="color:#7d8590">累计收益</div></div>`;
  }});
  document.getElementById("stats-cards").innerHTML = html;

  chartReturns.setOption({{
    backgroundColor: "#0d1117",
    title: {{ text: "累计收益率对比 (基准=100)", left: 10, top: 8, textStyle: {{ color: "#e6edf3", fontSize: 14 }} }},
    tooltip: {{ trigger: "axis", backgroundColor: "#161b22", borderColor: "#30363d", textStyle: {{ fontSize: 12 }} }},
    legend: {{ data: names, bottom: 4, textStyle: {{ color: "#8b949e", fontSize: 12 }} }},
    grid: {{ left: 60, right: 20, top: 50, bottom: 36 }},
    xAxis: {{ type: "category", data: xDates, axisLabel: {{ color: "#7d8590", fontSize: 10, formatter: v => v.slice(0,7) }}, axisLine: {{ lineStyle: {{ color: "#21262d" }} }} }},
    yAxis: {{ type: "value", axisLabel: {{ color: "#7d8590", formatter: v => v }}, splitLine: {{ lineStyle: {{ color: "#21262d", type: "dashed" }} }} }},
    series
  }});
}})();

// ===== K-line tabs =====
const chartKline = echarts.init(document.getElementById("chart-kline"), "dark");
let currentKlineStock = "688981.SH";

function calcMA(n, closeArr) {{
  return closeArr.map((_, i) => {{
    if (i < n - 1) return null;
    let sum = 0;
    for (let j = i - n + 1; j <= i; j++) sum += closeArr[j];
    return +(sum / n).toFixed(2);
  }});
}}

function buildKline(code) {{
  const d = DATA[code];
  const closeSrc = d.adj_close;
  const kdata = d.dates.map((_, i) => [d.open[i], closeSrc[i], d.low[i], d.high[i]]);
  const volColors = d.dates.map((_, i) => closeSrc[i] >= d.open[i] ? "#f85149" : "#3fb950");

  return {{
    backgroundColor: "#0d1117",
    tooltip: {{
      trigger: "axis", backgroundColor: "#161b22", borderColor: "#30363d",
      axisPointer: {{ type: "cross" }},
      formatter(ps) {{
        const k = ps.find(p => p.seriesName === "K");
        if (!k) return "";
        const [o, c, l, h] = k.value;
        const pct = d.pct_chg[k.dataIndex];
        const col = c >= o ? "#f85149" : "#3fb950";
        return `<b>${{k.name}}</b><br>开 ¥${{o}} 收 ¥${{c}} <span style="color:${{col}}">${{pct>=0?"+":""}}${{pct.toFixed(2)}}%</span><br>高 ¥${{h}} 低 ¥${{l}}`;
      }}
    }},
    grid: [{{ left: 64, right: 20, top: 16, bottom: "52%", height: "44%" }},
           {{ left: 64, right: 20, top: "56%", bottom: 52 }}],
    xAxis: [
      {{ type: "category", data: d.dates, gridIndex: 0, axisLabel: {{ show: false }}, axisLine: {{ show: false }}, axisTick: {{ show: false }} }},
      {{ type: "category", data: d.dates, gridIndex: 1, axisLabel: {{ color: "#7d8590", fontSize: 10, formatter: v => v.slice(0,7) }}, axisLine: {{ lineStyle: {{ color: "#21262d" }} }} }}
    ],
    yAxis: [
      {{ gridIndex: 0, scale: true, axisLabel: {{ color: "#7d8590", formatter: v => "¥"+v }}, splitLine: {{ lineStyle: {{ color: "#21262d", type: "dashed" }} }} }},
      {{ gridIndex: 1, scale: true, axisLabel: {{ color: "#7d8590", formatter: v => v+"万" }}, splitLine: {{ lineStyle: {{ color: "#21262d", type: "dashed" }} }} }}
    ],
    dataZoom: [
      {{ type: "inside", xAxisIndex: [0,1] }},
      {{ type: "slider", xAxisIndex: [0,1], bottom: 8, height: 16, borderColor: "#30363d", fillerColor: "rgba(31,111,235,0.15)", textStyle: {{ color: "#7d8590" }} }}
    ],
    series: [
      {{ name: "K", type: "candlestick", data: kdata, xAxisIndex: 0, yAxisIndex: 0,
         itemStyle: {{ color: "#f85149", color0: "#3fb950", borderColor: "#f85149", borderColor0: "#3fb950" }} }},
      {{ name: "MA5", type: "line", data: calcMA(5, closeSrc), xAxisIndex: 0, yAxisIndex: 0, showSymbol: false, smooth: true, lineStyle: {{ width: 1, color: "#e3b341" }} }},
      {{ name: "MA20", type: "line", data: calcMA(20, closeSrc), xAxisIndex: 0, yAxisIndex: 0, showSymbol: false, smooth: true, lineStyle: {{ width: 1, color: "#a371f7" }} }},
      {{ name: "MA60", type: "line", data: calcMA(60, closeSrc), xAxisIndex: 0, yAxisIndex: 0, showSymbol: false, smooth: true, lineStyle: {{ width: 1, color: "#58a6ff" }} }},
      {{ name: "量", type: "bar", data: d.vol, xAxisIndex: 1, yAxisIndex: 1,
         itemStyle: {{ color(p) {{ return volColors[p.dataIndex]; }}, opacity: 0.8 }} }}
    ],
    legend: {{ data: ["MA5","MA20","MA60"], top: 8, right: 20, textStyle: {{ color: "#8b949e", fontSize: 11 }} }}
  }};
}}

function renderKline(code) {{
  currentKlineStock = code;
  chartKline.setOption(buildKline(code), true);
  const d = DATA[code];
  const name = d.name;
  const last = d.adj_close[d.adj_close.length - 1];
  const first = d.adj_close[0];
  const ret = +((last / first - 1) * 100).toFixed(1);
  const cls = ret >= 0 ? "up" : "down";
  document.getElementById("chart-kline-info").innerHTML =
    `<span style="color:#e6edf3;font-weight:600">${{name}}</span> 期间: ${{d.dates[0].slice(0,7)}} ~ ${{d.dates[d.dates.length-1].slice(0,7)}} | 最新: <span class="${{cls}}">${{last}}</span> | 累计: <span class="${{cls}}">${{ret>=0?"+":""}}${{ret}}%</span>`;
}}

renderKline("688981.SH");

document.querySelectorAll(".tab-btn[data-stock]").forEach(b => {{
  b.onclick = () => {{
    document.querySelectorAll(".tab-btn[data-stock]").forEach(x => x.classList.remove("active"));
    b.classList.add("active");
    renderKline(b.dataset.stock);
  }};
}});

// ===== Correlation heatmap =====
const chartCorr = echarts.init(document.getElementById("chart-corr"), "dark");

(function buildCorr() {{
  const codes = ["688981.SH","00981.HK","002594.SZ","01211.HK","600900.SH"];
  const names = codes.map(c => DATA[c].name);
  const N = codes.length;

  // Compute daily returns (using adj_close)
  const returns = codes.map(code => {{
    const c = DATA[code].adj_close;
    return c.slice(1).map((v, i) => (v - c[i]) / c[i]);
  }});

  // Find common trading days (intersection of dates for each pair)
  const corr = Array.from({{ length: N }}, () => Array(N).fill(0));
  for (let i = 0; i < N; i++) {{
    for (let j = 0; j < N; j++) {{
      const ri = returns[i];
      const rj = returns[j];
      const n = Math.min(ri.length, rj.length);
      if (n === 0) {{ corr[i][j] = 0; continue; }}
      const meanI = ri.slice(0, n).reduce((a,b) => a + b, 0) / n;
      const meanJ = rj.slice(0, n).reduce((a,b) => a + b, 0) / n;
      let cov = 0, varI = 0, varJ = 0;
      for (let k = 0; k < n; k++) {{
        const di = ri[k] - meanI;
        const dj = rj[k] - meanJ;
        cov += di * dj;
        varI += di * di;
        varJ += dj * dj;
      }}
      corr[i][j] = varI > 0 && varJ > 0 ? +(cov / Math.sqrt(varI * varJ)).toFixed(3) : 0;
    }}
  }}

  const heatData = [];
  for (let i = 0; i < N; i++)
    for (let j = 0; j < N; j++)
      heatData.push([j, i, corr[i][j]]);

  chartCorr.setOption({{
    backgroundColor: "#0d1117",
    title: {{ text: "日收益率 Pearson 相关系数矩阵", left: 10, top: 8, textStyle: {{ color: "#e6edf3", fontSize: 14 }} }},
    tooltip: {{ backgroundColor: "#161b22", borderColor: "#30363d", formatter(p) {{ return `<b>${{names[p.value[1]]}}</b> vs <b>${{names[p.value[0]]}}</b><br>r = ${{p.value[2].toFixed(3)}}`; }} }},
    grid: {{ left: 80, right: 40, top: 50, bottom: 20 }},
    xAxis: {{ type: "category", data: names, position: "top", axisLabel: {{ color: "#8b949e", fontSize: 11, rotate: 30 }}, axisLine: {{ show: false }} }},
    yAxis: {{ type: "category", data: names, axisLabel: {{ color: "#8b949e", fontSize: 11 }}, axisLine: {{ show: false }} }},
    visualMap: {{ min: -0.3, max: 1, calculable: false, orient: "vertical", right: 4, top: 50, bottom: 20, 
      inRange: {{ color: ["#3fb950","#161b22","#f85149"] }},
      text: ["1.0","-0.3"], textStyle: {{ color: "#7d8590", fontSize: 10 }} }},
    series: [{{
      type: "heatmap", data: heatData, label: {{ show: true, fontSize: 12, color: "#e6edf3", formatter(p) {{ return p.value[2].toFixed(2); }} }},
      emphasis: {{ itemStyle: {{ borderColor: "#58a6ff", borderWidth: 2 }} }}
    }}]
  }});
}})();

function resizeCharts(charts) {{
  setTimeout(() => charts.forEach(c => c.resize()), 100);
}}
window.onresize = () => resizeCharts([chartReturns, chartKline, chartCorr]);
</script>
</body>
</html>'''

with open(f"{WORK}/multi_stocks_dashboard.html", "w", encoding="utf-8") as f:
    f.write(html)

print(f"HTML 生成完成: {len(html)} 字符")
