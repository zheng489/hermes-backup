# 强势个股数据抓取

复盘时需要从领涨板块中抓取具体个股数据，用于"强势个股点评"章节。

## 流程

### 1. 获取板块BK代码

东方财富行业板块代码格式为 `BK` + 数字。先找出领涨板块对应的BK codes：

```python
all_bk = fetch("http://push2.eastmoney.com/api/qt/clist/get?pn=1&pz=80&np=1&fltt=2&invt=2&fs=m:90+t:2&fields=f12,f14")
bk_map = {item["f14"]: item["f12"] for item in all_bk.get("data",{}).get("diff",[])}
```

### 2. 查询板块成分股

已知BK code后，获取该板块下按涨幅排序的个股：

```python
stks = fetch(f"http://push2.eastmoney.com/api/qt/clist/get?pn=1&pz=5&po=0&np=1&fltt=2&invt=2&fs=b:{bk_code}&fields=f12,f14,f2,f3,f4,f5,f6,f18,f20")
```

参数说明：
- `po=0` 按f3（涨跌幅）降序
- `pz=5` 取前5只
- `fs=b:{bk_code}` 板块成分股过滤
- fields: f12=代码, f14=名称, f2=最新价, f3=涨跌幅%, f18=成交量, f20=成交额(元)

### 3. 涨停股/连板数据

从沪深A股获取涨幅异常个股：
```python
# fs=m:0+t:6 为沪深A股, f:!50 过滤ST
limit = fetch("http://push2.eastmoney.com/api/qt/clist/get?pn=1&pz=10&po=0&np=1&fltt=2&invt=2&fs=m:0+t:6+f:!50&fields=f12,f14,f2,f3,f4")
```

### 4. 常见BK代码速查

| 板块 | BK代码 | 备注 |
|------|--------|------|
| 半导体 | BK1036 | 核心科技方向 |
| 电子化学品Ⅱ | BK1039 | 电子材料 |
| 通信设备 | BK0448 | 5G/光通信 |
| 能源金属 | BK1015 | 锂钴镍 |
| 元件 | BK0459 | PCB/电容 |
| 电池 | BK1033 | 锂电池 |
| 煤炭 | BK0437 | 周期资源 |
| 房地产开发 | BK0451 | 地产链 |
