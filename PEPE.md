# PEPE

確認日: 2026-12-12 (実測値はすべて 2026-12-12 10:10〜10:18 UTC ごろに取得。日本時間では 2026-12-12 19:10〜19:18)

## ひとことで

- Ethereum の上のミームの通貨。用途は無く、発行量は 420.69 兆枚で固定。追加の発行も、運営による買い戻しも無い。
- **場によって単位と名前が違う。** 現物は 1 枚単位の `PEPEUSDT`、Binance と Bybit の先物は 1,000 枚単位の `1000PEPEUSDT`、Hyperliquid は 1,000 枚単位の `kPEPE`、OKX の先物は 1 枚 = 1,000 万 PEPE。
- 値動きは「荒い BTC」で、DOGE とよく似る。funding は直近 30 日、Binance と Hyperliquid の両方で大きくマイナス (売りが払う側)。

## 何のための通貨か

- **ミーム。** 公式サイトは「税 (売買ごとの手数料) なし、事前販売なし、LP トークンは焼いた、契約の管理者権限は放棄した」と書いている。用途は書いていない。[pepe.vip](https://www.pepe.vip/)
- **供給。** 420,690,000,000,000 枚 ([pepe.vip](https://www.pepe.vip/))。チェーン上の `totalSupply` は約 420,689.9 兆枚 (実測) で、少しだけ焼かれて減っている。焼却用のアドレス (`0x…dEaD`) に約 6.92 兆枚 (1.64%) がある (実測)。全部が流通扱い (CoinGecko、二次情報)。時価総額は約 15 億ドル。
- **大口の偏り。** Etherscan の保有者の一覧 (2026-12-12 に確認) では、上位 10 の口座で約 38%、上位 100 で約 77%。ただし上位の多くは取引所の口座:
  - 1 位 Binance の保管用口座 (11.9%)、3 位 Binance の別の保管用口座 (4.9%)、5 位 OKX (2.9%)、6 位 Bybit (1.9%)、8 位 Poloniex、9 位 Bithumb、10 位 焼却用アドレス (1.6%)、11 位 BtcTurk、13 位 Crypto.com、14 位 Binance。
  - 名前の付いていない口座が 2 位 (6.5%)、4 位 (3.1%)、7 位 (1.9%) にある。持ち主は未確認。
  - 個人で最大の保有者は Justin Sun 氏 (約 5,100 万ドル分、Arkham の 2026-10-27 の表示) という報道がある ([Crypto Briefing](https://cryptobriefing.com/justin-sun-top-pepe-holder-51-million/)、二次情報)。
  - 取引所の口座に多くあるので、「大口が売る」というより、取引所の中で売り買いが回っている形 (推測)。

## 流動性と主な取引の場 (実測)

**単位に注意。** 下の出来高は PEPE の枚数にそろえた。

| 場 | 銘柄名と単位 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|---|
| Binance 先物 | `1000PEPEUSDT` (1 = 1,000 PEPE) | 約 51.7 兆 PEPE (約 1.85 億 USDT) | 0.0000001 USDT/1,000 枚 (約 0.27bp) | 価格 0.0000001 / 数量 1 (= 1,000 PEPE) / 最小約定代金 5 USDT |
| OKX 先物 | `PEPE-USDT-SWAP` (1 枚 = 1,000 万 PEPE) | 約 33.5 兆 PEPE (約 1.2 億 USDT) | 0.0000000001 USDT | 価格 0.0000000001 / 数量 0.1 枚 |
| Bybit 先物 | `1000PEPEUSDT` (1 = 1,000 PEPE) | 約 16.1 兆 PEPE (約 5,790 万 USDT) | 0.000001 USDT/1,000 枚 (約 2.75bp) | 価格 0.000001 / 数量 100 (= 10 万 PEPE) / 最小 5 USDT |
| Binance 現物 | `PEPEUSDT` (1 枚単位) | 約 6.14 兆 PEPE (約 2,200 万 USDT) | 0.00000001 USDT (約 27bp) | 価格 0.00000001 / 数量 1 / 最小約定代金 1 USDT |
| Hyperliquid perp | `kPEPE` (1 = 1,000 PEPE) | 約 2.01 兆 PEPE (約 719 万 USD) | 0.000001 USD/1,000 枚 (約 2.75bp) | 価格は有効数字 5 桁・小数 6 桁まで / 数量 1 kPEPE / 最大レバレッジ 10 倍 |
| OKX 現物 | `PEPE-USDT` | 約 2.51 兆 PEPE (約 900 万 USDT) | 約 2.75bp | 未取得 |
| Bybit 現物 | `PEPEUSDT` | 約 1.60 兆 PEPE (約 579 万 USDT) | 0.000000002 USDT (約 5bp) | 価格 0.000000001 / 最小 5 USDT |
| Coinbase 現物 | `PEPE-USD` | 約 0.44 兆 PEPE | 0.00000001 USD (約 27bp) | 価格 0.00000001 / 数量 1 |

- 取得時の価格は 1 PEPE 約 0.00000363 ドル (1,000 PEPE で約 0.00363 ドル)。
- **Binance の現物と Coinbase は刻みが粗い。** 1 刻みが値段の約 27bp で、気配の幅もちょうど 1 刻み。Binance 先物は刻みが 100 分の 1 (約 0.27bp)。
- 建玉: Binance 先物 約 18.7 兆 PEPE (約 6,800 万 USDT)、Bybit 約 3,860 万 USDT、Hyperliquid 約 3.89 兆 PEPE (約 1,420 万ドル)。
- Hyperliquid の kPEPE の板は上位 20 段の合計で買い・売りとも約 121 万ドル (1 回の取得)。この 5 銘柄の中でいちばん厚い。
- Hyperliquid の現物に `PEPE` という名前の銘柄があるが、値段がまったく違う別のトークン (24h の出来高ゼロ)。取り違えない。
- Binance では先物の代金が現物の約 8.4 倍。
- Binance 現物 PEPEUSDT の直近 30 日の平均は 1 日あたり約 4,180 万 USDT。直近 90 日では平日が平均 5,140 万、土日が 3,300 万 USDT で、週末は約 36% 薄い。
- 国内: Coincheck と BitTrade に円建ての組がある。bitFlyer・bitbank・GMO コインには無い (公開 API、2026-12-12 に確認)。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/openInterest` (`symbol=1000PEPEUSDT`)、Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`、OKX `https://www.okx.com/api/v5/market/ticker`・`/public/instruments`、Coinbase Exchange `https://api.exchange.coinbase.com/products/PEPE-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`spotMetaAndAssetCtxs`・`l2Book`、`coin=kPEPE`)

## 値動きの癖 (実測)

Binance 現物 PEPEUSDT の日足終値 (UTC 0 時区切り、2025-12-11〜2026-12-11) から計算。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 106% | 5 日 | 0.59 | 0.75 |
| 直近 90 日 | 約 106% | 21 日 | 0.56 | 1.02 |
| 直近 365 日 | 約 97% | 71 日 (10% 超は 21 日) | 0.63 | 1.30 |

- 直近 30 日は 2026-12 初めの急落 (BTC が 12-03 に -10.3%、12-04 に -13.9%) を含む。PEPE は 12-04 に -15.7%。
- 直近 365 日の高値は 0.00000726 USDT (2026-01-04)、安値は 0.00000223 USDT (2026-07-01)。期間の始めから終わりで -22.0%、終値での最大の下げは -67.5%。最高値は 2024-12-09 の約 0.000028 ドル (CoinGecko、二次情報) で、今はその約 8 分の 1。
- **ミームとしての動き方。** BTC とは 0.6 前後の相関だが、ほかのミームとはもっと強く連動する (DOGE との相関 0.83、[[銘柄の特徴の比較]])。ベータは 1.3 で、上げも下げも BTC より大きい。
- 大きく動いた日: 2026-08-21 +28.3% (BTC +7.3%)、2026-02-14 +27.8% (BTC +1.4%)、2026-01-02 +22.2% (BTC +1.3%)、2026-02-05 -18.3% (BTC -14.0%)、2026-11-11 -16.0% (BTC +0.3%)。BTC が動かない日に 15% 以上動く日がある。11-11 は 11 月初めの上げのあとの反落と報じられたが、はっきりした理由は未確認。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 4.0%、土日 3.7%。週末も値動きがあまり落ちない。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (Hyperliquid は 1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (Hyperliquid `kPEPE` は 2026-09-13 11:00〜2026-12-12 10:00 UTC の 2,160 回、Binance `1000PEPEUSDT` は 2026-09-13 16:00〜2026-12-12 08:00 UTC の 270 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | 0.00021% | 約 1.9% | 28% |
| | 直近 30 日 | -0.00187% | 約 -16.4% | 60% |
| | 直近 7 日 | -0.00426% | 約 -37.3% | 83% |
| Binance 先物 (8 時間ごと) | 直近 90 日 | -0.00664% | 約 -7.3% | 45% |
| | 直近 30 日 | -0.02386% | 約 -26.1% | 78% |
| | 直近 7 日 | -0.03907% | 約 -42.8% | 86% |

- Binance は 90 日の最小が -0.216%/回、最大が +0.069%/回と振れが大きい。上下限は 1 回あたり ±2% (`fundingInfo`)。
- Hyperliquid は全体の 56% の時間が、ちょうど 0.00125%/時 (金利分だけ)。
- Bybit 先物 (`1000PEPEUSDT`、8 時間ごと) は直近 90 日の平均が年率約 1.6%、直近 30 日が約 -3.5%。Binance よりずっと浅い。
- 12 月初めの急落のあと、売りが払う側に大きく傾いている。いつまで続くかは分からない。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`、Bybit `GET https://api.bybit.com/v5/market/funding/history`

## bot で扱うときの注意

- **単位をそろえる。** `PEPEUSDT` (1 枚) と `1000PEPEUSDT` / `kPEPE` (1,000 枚) と OKX の先物 (1 枚 = 1,000 万 PEPE) を混ぜると、数量も値段も 1,000 倍・1,000 万倍ずれる。現物と先物の値段を比べるときは必ず換算する。
- **名前の取り違え。** Hyperliquid の perp は `PEPE` ではなく `kPEPE`。Hyperliquid の現物の `PEPE` は別物。
- **現物の刻みが粗い。** Binance 現物は 1 刻みで約 27bp。細かく指値を置くなら先物の方が刻みが細かい。
- **funding が大きく振れる。** 直近は Binance で年率 -40% 前後。売りで持ち続けると費用が大きい。場によって深さが違う (Bybit は浅い)。
- **最小注文。** Binance 現物は 1 USDT、Binance 先物・Bybit は 5 USDT、Hyperliquid は 10 ドル以上 ([[BTC]] 参照)。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 6) 桁まで。今の値段 (1 kPEPE 約 0.0036 ドル) では 0.000001 ドル刻み (約 2.75bp)。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)

## 出典

一次情報 (すべて 2026-12-12 に確認):

- https://www.pepe.vip/
- https://etherscan.io/token/tokenholderchart/0x6982508145454Ce325dDbE47a25d4ec3d2311933 (保有者の一覧。口座の名前は Etherscan の付けたもの)
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size

二次情報 (2026-12-12 に確認):

- https://cryptobriefing.com/justin-sun-top-pepe-holder-51-million/ (個人の大口)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (流通量・時価総額・最高値)

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages6.py`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (PEPEUSDT と BTCUSDT の日足 366 本、出来事の日の日足)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物 (`1000PEPEUSDT`): `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/openInterest`、`/fundingRate`、`/fundingInfo`
- Hyperliquid (`kPEPE`): `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`spotMetaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Bybit: `https://api.bybit.com/v5/market/tickers`、`/instruments-info`、`/funding/history`
- OKX: `https://www.okx.com/api/v5/market/ticker`、`/public/instruments`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/PEPE-USD`、`/stats`、`/ticker`
- Ethereum の公開 RPC `https://ethereum-rpc.publicnode.com` (PEPE の `totalSupply` と `0x…dEaD` の残高)
- 国内 5 社の銘柄一覧 (bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade の公開 API)

## 検証

未検証
