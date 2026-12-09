# DOGE (Dogecoin)

確認日: 2026-12-10 (実測値はすべて 2026-12-09 21:51〜21:55 UTC ごろに取得。日本時間では 2026-12-10 06:51〜06:55)

## ひとことで

- 発行に終わりの無い、送金用の暗号資産。売買は先物が中心で、Binance では先物の代金が現物の約 8 倍。
- 値動きは BTC に強く連動し (日足の相関 0.80〜0.86、ベータ 1.0〜1.1)、BTC より荒い。直近 1 年で高値から約 7 割下げた。
- Hyperliquid の perp の funding は、直近 30 日は売り持ちが払う時間の方が長い (55%)。

## 何のための通貨か

- 「オープンソースの P2P のデジタル通貨」と公式サイトは説明している。[dogecoin.com](https://dogecoin.com/)、[Dogepedia: What is Dogecoin](https://dogecoin.com/dogepedia/articles/what-is-dogecoin/)
- 発行量には 1 ブロック・1 日・1 年あたりの上限があるが、発行が止まる時期は無い。BTC の 2,100 万枚のような総量の上限は無い。[Dogepedia: Putting a cap on Dogecoin](https://dogecoin.com/dogepedia/faq/putting-a-cap-on-dogecoin/)
- 採掘の報酬は 1 ブロック 10,000 DOGE (公式サイトのトップの FAQ の文面。詳しいページは開いていない)。[dogecoin.com](https://dogecoin.com/)
- ブロックの間隔、1 年あたりの新規発行量、始まった年、最小単位は、このページでは一次情報で確かめていない (未確認)。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 先物 DOGEUSDT | 約 53.7 億 DOGE (約 2.6 億 USDT) | 0.00001 USDT (約 2bp) | 価格 0.00001 / 数量 1 / 最小約定代金 5 USDT |
| Binance 現物 DOGEUSDT | 約 6.7 億 DOGE (約 3,270 万 USDT) | 0.00001 USDT (約 2bp) | 価格 0.00001 / 数量 1 / 最小約定代金 1 USDT |
| Coinbase 現物 DOGE-USD | 約 1.26 億 DOGE | 0.00002〜0.00003 USD | 価格 0.00001 / 数量 0.1 |
| Hyperliquid DOGE perp | 約 1.77 億 DOGE (約 870 万 USD) | 0.000005〜0.000007 USD (約 1.0〜1.4bp、2 回の取得) | 価格は小数 6 桁まで (0.000001) / 数量 1 DOGE / 最大レバレッジ 10 倍 |

- 取得時の価格は約 0.049 ドル。
- Hyperliquid の DOGE perp の建玉は約 3.9 億 DOGE (約 1,910 万ドル)。板の上位 20 段の合計は買い約 5 万ドル、売り約 9 万ドル (2 回の取得)。Hyperliquid では薄い。
- **Binance の価格の刻みが粗い。** 0.00001 USDT は今の値段の約 2bp。気配の幅はこれより狭くならない。
- Binance 現物 DOGEUSDT の直近 30 日の平均は 1 日あたり約 3,800 万 USDT。直近 90 日では平日が平均 5,990 万、土日が 4,070 万 USDT で、週末は約 3 割薄い。
- 国内の取引所での扱いは未確認。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`、Coinbase Exchange `https://api.exchange.coinbase.com/products/DOGE-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`l2Book`)

## 値動きの癖 (実測)

Binance 現物 DOGEUSDT の日足終値 (UTC 0 時区切り、2025-12-08〜2026-12-08) から計算。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 93% | 5 日 | 0.86 | 1.01 |
| 直近 90 日 | 約 75% | 12 日 | 0.85 | 1.14 |
| 直近 365 日 | 約 67% | 35 日 | 0.80 | 1.13 |

- 直近 365 日の高値は 0.15656 USDT (2026-01-06)、安値は 0.04156 USDT (2026-12-05)。期間の始めから終わりで -66%。
- 大きく動いた日: 2026-12-04 に -16.6% (BTC -13.9%)、2026-02-05 に -14.8% (BTC -14.0%)、2026-11-14 に -11.1% (BTC -6.1%)。BTC の大きな下げにそのまま、またはそれ以上に付いていく。
- BTC がほとんど動かない日に大きく動くこともある: 2026-02-14 に +14.9% (BTC +1.4%)。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 2.7%、土日 2.2%。週末もあまり静かにならない。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (2026-09-10 22:00〜2026-12-09 21:00 UTC。Hyperliquid は 2,160 回、Binance は 270 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | 0.00070% | 約 6.1% | 22% |
| | 直近 30 日 | -0.00029% | 約 -2.6% | 55% |
| | 直近 7 日 | -0.00073% | 約 -6.4% | 62% |
| Binance 先物 (8 時間ごと) | 直近 90 日 | 0.00423% | 約 4.6% | 20% |
| | 直近 30 日 | 0.00198% | 約 2.2% | 32% |
| | 直近 7 日 | 0.00295% | 約 3.2% | 19% |

- Hyperliquid でちょうど 0.00125%/時 (金利分だけ) だったのは全体の 48%。4 通貨 (HYPE 74%・PAXG 70%・XRP 57%) の中でいちばん少なく、BTC (63%、[[BTC]] の 2026-12-06 までの 90 日) よりも少ない。90 日の最大は +0.0142%/時、最小は -0.0076%/時。
- **場によって向きが違う。** 直近 7 日は Hyperliquid が年率 -6%、Binance が +3%。同じ通貨でも場ごとに買い手と売り手の偏りが違う。
- Binance の DOGEUSDT は 8 時間ごとの受け払い。上下限は 1 回あたり ±0.4875% (`fundingInfo`)。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`

## bot で扱うときの注意

- **ほぼ「荒い BTC」。** 相関 0.8 以上、ベータ 1 以上。BTC と同時に持つと同じ向きの賭けが重なる。
- **Binance は刻みが値段に比べて粗い。** 0.00001 USDT が約 2bp。指値を 1 刻みずらすだけで 2bp 動く。値段がさらに下がると比率はもっと大きくなる。
- **Hyperliquid は薄い。** 24h の代金は Binance 先物の約 30 分の 1、上位 20 段は片側 5〜9 万ドル。
- **funding の向きが場ごとに違う。** Hyperliquid と Binance で逆向きの期間がある。両方の場を使う戦略は、それぞれの率を別々に見る。
- **価格の刻み (Hyperliquid perp)。** 小数は 6 - szDecimals (= 6) 桁まで。今の値段 (0.049 ドル) では小数 6 桁の制限が先に効いて 0.000001 ドル刻み (約 0.2bp)。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **数量は整数 (Hyperliquid・Binance とも)。** 1 DOGE 単位。
- **最大レバレッジは 10 倍** (Hyperliquid、公開 API `meta` の値)。
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance 先物は 5 USDT、Binance 現物は 1 USDT 以上。
- **総量の上限が無い。** 発行が続くので、長い期間では新規発行分の売りが値段の重しになりうる (推測。量は測っていない)。

## 出典

一次情報 (すべて 2026-12-10 に確認):

- https://dogecoin.com/
- https://dogecoin.com/dogepedia/articles/what-is-dogecoin/
- https://dogecoin.com/dogepedia/faq/putting-a-cap-on-dogecoin/
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages3.py`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (DOGEUSDT と BTCUSDT の日足 366 本)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/fundingRate`、`/fundingInfo`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/DOGE-USD`、`/stats`、`/ticker`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`)

## 検証

2026-12-10 (別の担当が数字・日付・記述を出典と公開 API で照合。指摘のあった点は直した)
