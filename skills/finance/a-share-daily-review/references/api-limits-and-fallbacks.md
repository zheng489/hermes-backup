# 东方财富API速率限制与回退策略

## 速率限制特征

- push2.eastmoney.com 对频繁请求会返回 Empty Reply（curl exit code 52）
- 限制阈值：连续约5-8次请求后触发，持续约30-60秒
- 触发条件：相同IP短时间内密集调用多个不同端点
- 被封后即使等待2-3秒重试也继续返回空，需要5秒以上冷却

## 检测方法

```bash
curl -m 10 -s "http://push2.eastmoney.com/api/qt/ulist.np/get?fltt=2&fields=f2,f3,f12,f14,f20,f21&secids=1.000001"
```

- 正常返回：JSON with rc=0, success
- 被限流：exit code 52, empty body
- 确认网络本身正常：ping push2.eastmoney.com 通

## 回退策略（按优先级）

### 1. stock/get 接口（比 ulist.np 更稳定）

```bash
# 上证指数 - 完整行情+成交额
curl -m 15 -s -e "https://quote.eastmoney.com" -H "User-Agent: Mozilla/5.0" \
  "http://push2.eastmoney.com/api/qt/stock/get?secid=1.000001&fields=f43,f44,f45,f46,f47,f48,f57,f58,f113,f114"

# 深证成指
curl -m 15 -s -e "https://quote.eastmoney.com" -H "User-Agent: Mozilla/5.0" \
  "http://push2.eastmoney.com/api/qt/stock/get?secid=0.399001&fields=f43,f44,f45,f46,f47,f48,f57,f58,f113,f114"

# 创业板指
curl -m 15 -s -e "https://quote.eastmoney.com" -H "User-Agent: Mozilla/5.0" \
  "http://push2.eastmoney.com/api/qt/stock/get?secid=0.399006&fields=f43,f44,f45,f46,f47,f48,f57,f58"
```

### 2. 新浪财经API（需Referer头）

```bash
curl -m 15 -s -e "https://finance.sina.com.cn" -H "User-Agent: Mozilla/5.0" \
  "http://hq.sinajs.cn/list=s_sh000001,s_sz399001,s_sz399006,s_sh000688,s_sh000300"
```

返回示例：
```
var hq_str_s_sh000001="上证指数,4031.5129,44.4982,1.12,7431310,153740152";
var hq_str_s_sz399001="深证成指,14963.41,111.432,0.75,792336422,167754822";
```

字段格式：名称,当前价,涨跌额,涨跌幅%,成交量(手),成交额(元)
- 返回编码为GBK，中文可能乱码，只读数字字段
- 成交额单位为元，除1e8得亿元

### 3. 同花顺10jqka新闻采集

同花顺首页是静态HTML渲染，可用curl直接提取新闻头条：

```bash
curl -m 15 -s -L -e "https://www.10jqka.com.cn" -H "User-Agent: Mozilla/5.0" \
  "http://www.10jqka.com.cn/" | grep -oP 'alt="[^"]{10,}"'
```

返回格式：alt="新闻标题"
覆盖A股市场、政策、国际、行业等多个方面新闻，足够用做消息面填充。

### 4. 冷却等待

冷却等待5秒以上再试。分批请求，减少单次调用的端点数量。

## 不推荐的API/方法

- **K线K-line API**（`/api/qt/stock/kline/get`）：在非交易时段对已过去日期的历史K线返回空数组(klines=[])，不支持补缺历史数据。不要依赖它获取已过去日期的指数数据。
- **财联社(cls.cn)**：Next.js客户端渲染，curl只能拿到JS框架代码，新闻内容不可见。
- **web_extract**：如果后端配置为DuckDuckGo（search-only），不支持URL内容提取，返回错误。

## 非交易时段注意事项

- 周六日：返回上一个交易日的收盘数据
- 交易时段外（15:00-次日9:30）：行情数据锁在收盘价
- ulist API的f3（涨跌幅）在非交易时段反映的是当日最终涨跌幅
- 北向资金API（fflow/kline）在非交易时段仍可返回最后一条记录

## stock/get 关键字段说明

| 字段 | 含义 | 处理 |
|------|------|------|
| f43 | 当前价×1000 | 除以1000得实际价格 |
| f44 | 最高价×1000 | 除以1000得实际价格 |
| f45 | 最低价×1000 | 除以1000得实际价格 |
| f46 | 开盘价×1000 | 除以1000得实际价格 |
| f47 | 成交量（手） | 直接使用 |
| f48 | 成交额（元） | 除以1e8得亿元 |
| f57 | 代码 | 字符串 |
| f58 | 名称 | 字符串 |
| f113 | 上涨家数 | — |
| f114 | 下跌家数 | — |
| f84 | 总成交额（可能含其他市场） | 谨慎使用 |
| f116 | 总市值（元） | — |
| f117 | 流通市值（元） | — |

## 北向资金API字段说明

API: `/api/qt/stock/fflow/kline/get`
secid=1.000001, fields2=f51,f52,f53,f54,f55,f56,f57, klt=101, lmt=1

klines[0]格式: "YYYY-MM-DD,sh_buy,sh_sell,sh_net,sz_buy,sz_sell,sz_net"
- f51: 日期
- f52: 沪股通买入（元）
- f53: 沪股通卖出（元）
- f54: 沪股通净额（元）
- f55: 深股通买入（元）
- f56: 深股通卖出（元）
- f57: 深股通净额（元）

除以1e8换算为亿元。

tradePeriods字段可确认数据归属日期：
```
"tradePeriods":{"periods":[{"b":202606120930,"e":202606121130},{"b":202606121300,"e":202606121500}]}
```
b=开始时间(e.g. 202606120930=2026-06-12 09:30), e=结束时间

## 个股f20单位漂移Bug

ulist API返回的f20（成交额）对个股可能放大100倍（元 vs 分/手的问题）。
- 生益科技真实日成交额约30-50亿，API返回3674亿
- 使用price_suspect标记（>500元且非茅台=可疑），但仍需人工核实
- 金海通价格314元但真实价格约31元，price_suspect=500阈值无法捕获10x漂移
- 建议降低price_suspect阈值至300元，或添加额外价格范围校验
- 个股的amount_yi字段（除以1e8后）不可信，仅供趋势参考，不能用作精确数值
