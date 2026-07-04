import json

with open("C:/Users/jiaji/WorkBuddy/2026-06-28-22-33-02/smic_chart_data.json", "r", encoding="utf-8") as f:
    raw = f.read()

html_parts = []

html_parts.append("""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>中芯国际 (688981.SH) — 历史行情</title>
<script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
<style>
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: #0d1117;
    color: #e6edf3;
    font-family: "SF Pro Display", -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif;
    min-height: 100vh;
  }
  .header {
    padding: 28px 40px 20px;
    border-bottom: 1px solid #21262d;
    display: flex; align-items: center; justify-content: space-between;
    flex-wrap: wrap; gap: 12px;
  }
  .header-left { display: flex; align-items: center; gap: 16px; }
  .logo-badge {
    width: 44px; height: 44px; border-radius: 10px;
    background: linear-gradient(135deg, #3b82f6, #1d4ed8);
    display: flex; align-items: center; justify-content: center;
    font-size: 18px; font-weight: 800; color: #fff; letter-spacing: -1px;
  }
  .stock-name { font-size: 22px; font-weight: 700; color: #f0f6fc; }
  .stock-code { font-size: 13px; color: #7d8590; margin-top: 2px; }
  .header-stats { display: flex; gap: 32px; flex-wrap: wrap; }
  .stat-item { text-align: right; }
  .stat-label { font-size: 11px; color: #7d8590; text-transform: uppercase; letter-spacing: 0.5px; }
  .stat-value { font-size: 20px; font-weight: 700; margin-top: 2px; }
  .stat-change { font-size: 13px; margin-top: 2px; }
  .up { color: #f85149; }
  .down { color: #3fb950; }
  .neutral { color: #8b949e; }
  .controls {
    padding: 16px 40px;
    display: flex; align-items: center; gap: 8px; flex-wrap: wrap;
    border-bottom: 1px solid #21262d;
  }
  .range-btn {
    padding: 6px 14px; border-radius: 6px; border: 1px solid #30363d;
    background: transparent; color: #8b949e; cursor: pointer; font-size: 13px;
    transition: all .15s;
  }
  .range-btn:hover { border-color: #58a6ff; color: #58a6ff; }
  .range-btn.active { background: #1f6feb; border-color: #1f6feb; color: #fff; }
  .sep { width: 1px; height: 24px; background: #21262d; margin: 0 4px; }
  .chart-wrapper {
    padding: 24px 40px 32px;
    display: flex; flex-direction: column; gap: 0;
  }
  .chart-title {
    font-size: 13px; color: #7d8590; margin-bottom: 8px;
    text-transform: uppercase; letter-spacing: 0.5px;
  }
  #kline-chart { width: 100%; height: 460px; }
  #vol-chart   { width: 100%; height: 180px; }
  .footer {
    text-align: center; padding: 16px; font-size: 12px; color: #484f58;
    border-top: 1px solid #21262d;
  }
</style>
</head>
<body>

<div class="header">
  <div class="header-left">
    <div class="logo-badge">中芯</div>
    <div>
      <div class="stock-name">中芯国际</div>
      <div class="stock-code">688981.SH &nbsp;&middot;&nbsp; 上证科创板 &nbsp;&middot;&nbsp; 半导体</div>
    </div>
  </div>
  <div class="header-stats" id="header-stats"></div>
</div>

<div class="controls">
  <button class="range-btn" data-days="60">3M</button>
  <button class="range-btn" data-days="120">6M</button>
  <button class="range-btn active" data-days="250">1Y</button>
  <button class="range-btn" data-days="500">2Y</button>
  <button class="range-btn" data-days="99999">全部</button>
  <div class="sep"></div>
  <span style="font-size:12px;color:#7d8590">数据来源: Tushare Pro &nbsp;|&nbsp; 2022-01 ~ 2026-06</span>
</div>

<div class="chart-wrapper">
  <div class="chart-title">K线（日）— 开 / 高 / 低 / 收</div>
  <div id="kline-chart"></div>
  <div class="chart-title" style="margin-top:4px">成交量（万手）</div>
  <div id="vol-chart"></div>
</div>

<div class="footer">
  数据截至 2026-06-26 &nbsp;&middot;&nbsp; 中芯国际 688981.SH &nbsp;&middot;&nbsp; 仅供参考，不构成投资建议
</div>

<script>
""")

html_parts.append("const ALL_DATA = ")
html_parts.append(raw)
html_parts.append(""";

function sliceByDays(days) {
  if (days >= ALL_DATA.length) return ALL_DATA;
  return ALL_DATA.slice(ALL_DATA.length - days);
}

function buildDatasets(arr) {
  const dates     = arr.map(d => d.date);
  const kdata     = arr.map(d => [d.open, d.close, d.low, d.high]);
  const vols      = arr.map(d => d.vol);
  const pcts      = arr.map(d => d.pct_chg);
  const volColors = arr.map(d => d.close >= d.open ? "#f85149" : "#3fb950");
  return { dates, kdata, vols, pcts, volColors };
}

(function fillHeader() {
  const last = ALL_DATA[ALL_DATA.length - 1];
  const prev = ALL_DATA[ALL_DATA.length - 2];
  const yearAgo = ALL_DATA[Math.max(0, ALL_DATA.length - 252)];
  const chg = (last.close - prev.close).toFixed(2);
  const chgPct = last.pct_chg.toFixed(2);
  const ytdChgPct = ((last.close - yearAgo.close) / yearAgo.close * 100).toFixed(2);
  const maxHigh = Math.max(...ALL_DATA.slice(-252).map(d => d.high));
  const minLow  = Math.min(...ALL_DATA.slice(-252).map(d => d.low));
  const upClass = chg >= 0 ? "up" : "down";
  document.getElementById("header-stats").innerHTML =
    "<div class='stat-item'>" +
      "<div class='stat-label'>最新收盘</div>" +
      "<div class='stat-value " + upClass + "'>\\u00a5" + last.close.toFixed(2) + "</div>" +
      "<div class='stat-change " + upClass + "'>" + (chg >= 0 ? "+" : "") + chg + " (" + (chgPct >= 0 ? "+" : "") + chgPct + "%)</div>" +
    "</div>" +
    "<div class='stat-item'>" +
      "<div class='stat-label'>近1年涨跌</div>" +
      "<div class='stat-value " + (ytdChgPct >= 0 ? "up" : "down") + "'>" + (ytdChgPct >= 0 ? "+" : "") + ytdChgPct + "%</div>" +
      "<div class='stat-change neutral'>vs. 252交易日前</div>" +
    "</div>" +
    "<div class='stat-item'>" +
      "<div class='stat-label'>近1年高/低</div>" +
      "<div class='stat-value neutral' style='font-size:15px'>\\u00a5" + maxHigh.toFixed(2) + " / \\u00a5" + minLow.toFixed(2) + "</div>" +
      "<div class='stat-change neutral'>52W Range</div>" +
    "</div>";
})();

const kChart = echarts.init(document.getElementById("kline-chart"), "dark");
const vChart = echarts.init(document.getElementById("vol-chart"),   "dark");
echarts.connect([kChart, vChart]);

const BG = "#0d1117";

function calcMA(n, kdata) {
  return kdata.map(function(_, i) {
    if (i < n - 1) return null;
    var sum = kdata.slice(i - n + 1, i + 1).reduce(function(s, d) { return s + d[1]; }, 0);
    return +(sum / n).toFixed(2);
  });
}

function buildKOption(ds) {
  return {
    backgroundColor: BG,
    animation: true, animationDuration: 600,
    tooltip: {
      trigger: "axis",
      axisPointer: { type: "cross", lineStyle: { color: "#444" } },
      backgroundColor: "#161b22",
      borderColor: "#30363d",
      borderRadius: 8,
      textStyle: { color: "#e6edf3", fontSize: 12 },
      formatter: function(params) {
        var k = null;
        for (var i = 0; i < params.length; i++) { if (params[i].seriesName === "K线") { k = params[i]; break; } }
        if (!k) return "";
        var o = k.value[0], c = k.value[1], l = k.value[2], h = k.value[3];
        var pct = ds.pcts[k.dataIndex];
        var col = c >= o ? "#f85149" : "#3fb950";
        return "<b>" + k.name + "</b><br>" +
          "开 <span style='color:" + col + ";font-weight:600'>&yen;" + o + "</span> " +
          "收 <span style='color:" + col + ";font-weight:600'>&yen;" + c + "</span> " +
          "<span style='color:" + col + "'>" + (pct >= 0 ? "+" : "") + pct.toFixed(2) + "%</span><br>" +
          "高 <span style='color:#f85149'>&yen;" + h + "</span>  " +
          "低 <span style='color:#3fb950'>&yen;" + l + "</span>";
      }
    },
    grid: { left: 64, right: 20, top: 20, bottom: 64 },
    xAxis: {
      type: "category", data: ds.dates, boundaryGap: true,
      axisLine: { lineStyle: { color: "#21262d" } },
      axisTick: { show: false },
      axisLabel: { color: "#7d8590", fontSize: 11, formatter: function(v) { return v.slice(0,7); } },
      splitLine: { show: false }
    },
    yAxis: {
      scale: true, splitNumber: 5,
      axisLine: { show: false }, axisTick: { show: false },
      axisLabel: { color: "#7d8590", fontSize: 11, formatter: function(v) { return "\\u00a5" + v; } },
      splitLine: { lineStyle: { color: "#21262d", type: "dashed" } }
    },
    dataZoom: [
      { type: "inside", xAxisIndex: [0], filterMode: "filter" },
      { type: "slider", xAxisIndex: [0], bottom: 8, height: 20,
        borderColor: "#30363d", fillerColor: "rgba(31,111,235,0.15)",
        handleStyle: { color: "#1f6feb" }, textStyle: { color: "#7d8590" },
        dataBackground: { lineStyle: { color: "#30363d" }, areaStyle: { color: "#161b22" } }
      }
    ],
    legend: {
      data: ["MA5","MA20","MA60"], right: 20, top: 4,
      textStyle: { color: "#8b949e", fontSize: 12 },
      itemWidth: 20, itemHeight: 2
    },
    series: [
      {
        name: "K线", type: "candlestick", data: ds.kdata,
        itemStyle: {
          color: "#f85149", color0: "#3fb950",
          borderColor: "#f85149", borderColor0: "#3fb950",
          borderWidth: 1
        }
      },
      { name: "MA5",  type: "line", data: calcMA(5,  ds.kdata), smooth: true, showSymbol: false, lineStyle: { width: 1.2, color: "#e3b341" } },
      { name: "MA20", type: "line", data: calcMA(20, ds.kdata), smooth: true, showSymbol: false, lineStyle: { width: 1.2, color: "#a371f7" } },
      { name: "MA60", type: "line", data: calcMA(60, ds.kdata), smooth: true, showSymbol: false, lineStyle: { width: 1.2, color: "#58a6ff" } }
    ]
  };
}

function buildVOption(ds) {
  return {
    backgroundColor: BG,
    animation: true, animationDuration: 600,
    tooltip: {
      trigger: "axis",
      backgroundColor: "#161b22", borderColor: "#30363d", borderRadius: 8,
      textStyle: { color: "#e6edf3", fontSize: 12 },
      formatter: function(params) {
        var p = params[0];
        return "<b>" + p.name + "</b><br>成交量 <span style='color:#58a6ff;font-weight:600'>" + p.value + " 万手</span>";
      }
    },
    grid: { left: 64, right: 20, top: 8, bottom: 44 },
    xAxis: {
      type: "category", data: ds.dates, boundaryGap: true,
      axisLine: { lineStyle: { color: "#21262d" } },
      axisTick: { show: false },
      axisLabel: { color: "#7d8590", fontSize: 11, formatter: function(v) { return v.slice(0,7); } },
      splitLine: { show: false }
    },
    yAxis: {
      scale: true, splitNumber: 3,
      axisLine: { show: false }, axisTick: { show: false },
      axisLabel: { color: "#7d8590", fontSize: 11, formatter: function(v) { return v + "万"; } },
      splitLine: { lineStyle: { color: "#21262d", type: "dashed" } }
    },
    dataZoom: [
      { type: "inside", xAxisIndex: [0], filterMode: "filter" },
      { type: "slider", show: false }
    ],
    series: [{
      name: "成交量", type: "bar", data: ds.vols,
      itemStyle: {
        color: function(params) { return ds.volColors[params.dataIndex]; },
        opacity: 0.85
      },
      barMaxWidth: 8
    }]
  };
}

var currentDays = 250;

function render(days) {
  var arr = sliceByDays(days);
  var ds  = buildDatasets(arr);
  kChart.setOption(buildKOption(ds), true);
  vChart.setOption(buildVOption(ds), true);
}

render(currentDays);

document.querySelectorAll(".range-btn").forEach(function(btn) {
  btn.addEventListener("click", function() {
    document.querySelectorAll(".range-btn").forEach(function(b) { b.classList.remove("active"); });
    btn.classList.add("active");
    currentDays = +btn.dataset.days;
    render(currentDays);
  });
});

window.addEventListener("resize", function() { kChart.resize(); vChart.resize(); });
</script>
</body>
</html>
""")

html = "".join(html_parts)

with open("C:/Users/jiaji/WorkBuddy/2026-06-28-22-33-02/smic_dashboard.html", "w", encoding="utf-8") as f:
    f.write(html)

print(f"HTML 写入完成，大小: {len(html)} 字节")
