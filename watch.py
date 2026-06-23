#!/usr/bin/env python3
"""墙外市场监控探针 —— 跑在 GitHub Actions（境外）上，直连币安。
当前为最小验证版：只拉数据并打印，验证'墙外能否直连币安 + 实际跑起来什么样'。
后续再加：崩盘判定（相对基线突变）+ 发消息警报。"""
import json, time, urllib.request
from datetime import datetime, timezone, timedelta

FAPI = "https://fapi.binance.com"
BJ = timezone(timedelta(hours=8))


def get(path):
    req = urllib.request.Request(FAPI + path, headers={"User-Agent": "market-watch/1.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read())


def main():
    t0 = time.time()
    print(f"[启动] 北京时间 {datetime.now(BJ):%Y-%m-%d %H:%M:%S}")

    # BTC 最近 16 根 1 分钟 K 线 → 算最近 15 分钟涨跌
    k = get("/fapi/v1/klines?symbol=BTCUSDT&interval=1m&limit=16")
    bc = [float(x[4]) for x in k]
    print(f"[BTC] 现价 {bc[-1]}  最近15分钟 {(bc[-1]/bc[0]-1)*100:+.2f}%")

    # ETH 同样（交叉确认）
    ke = get("/fapi/v1/klines?symbol=ETHUSDT&interval=1m&limit=16")
    ec = [float(x[4]) for x in ke]
    print(f"[ETH] 现价 {ec[-1]}  最近15分钟 {(ec[-1]/ec[0]-1)*100:+.2f}%")

    # 全市场 24h 行情 → 数一下多少币在跌（广度感知）
    allt = get("/fapi/v1/ticker/24hr")
    perp = [x for x in allt if x["symbol"].endswith("USDT")]
    down = sum(1 for x in perp if float(x["priceChangePercent"]) < 0)
    print(f"[广度] {len(perp)} 个 USDT 永续，其中 {down} 个 24h 在跌 ({down/len(perp)*100:.0f}%)")

    print(f"[完成] 直连币安成功，本次耗时 {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
