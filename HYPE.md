# HYPE (Hyperliquid)

確認日: 2026-12-10 (実測値はすべて 2026-12-09 21:51〜21:55 UTC ごろに取得。日本時間では 2026-12-10 06:51〜06:55)

## ひとことで

- Hyperliquid (取引所を兼ねた専用チェーン) の自前の通貨。いちばん売買されているのは Hyperliquid 自身の無期限先物 (perp) と Binance の先物で、Binance の現物は 2026-09 下旬からと新しい。
- BTC との連動は弱めで (日足の相関 0.45〜0.53)、独自の材料で動く。直近 1 年は 1 日に 5% 超動いた日が 85 日あった (BTC は 19 日)。
- Hyperliquid の perp の funding は、BTC と同じく平常時は「買い持ちが 1 時間に 0.00125% 払う」に張り付く (90 日の 74%)。

## 何のための通貨か

- Hyperliquid のチェーンでステーキングに使う。仕組みは委任型のプルーフ・オブ・ステーク (PoS) で、ステーキングは HyperCore (取引の仕組みが載っている層) の中で行う。[Hyperliquid Docs: Staking](https://hyperliquid.gitbook.io/hyperliquid-docs/hypercore/staking)
- バリデーターになるには自分で 10,000 HYPE を預ける必要がある。ステーキングの報酬は、将来の発行分としてとってある枠から出る。[Hyperliquid Docs: Staking](https://hyperliquid.gitbook.io/hyperliquid-docs/hypercore/staking)
- 委任には 1 日のロックがあり、ステーキング口座から現物口座に戻すには 7 日の待ちがある。すぐ売りたいときに出せない。[Hyperliquid Docs: Staking](https://hyperliquid.gitbook.io/hyperliquid-docs/hypercore/staking)
- 発行の上限、始まった日、HyperEVM のガス代に使うこと、手数料の割引、手数料での買い戻しの仕組みは、このページでは一次情報で確かめていない (未確認)。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Hyperliquid HYPE perp | 約 712 万 HYPE (約 4.4 億 USD) | 0.001 USD (約 0.16bp) | 価格は有効数字 5 桁・小数 4 桁まで (今の値段では 0.001) / 数量 0.01 HYPE / 最大レバレッジ 10 倍 |
| Binance 先物 HYPEUSDT | 約 1,008 万 HYPE (約 6.2 億 USDT) | 0.001 USDT | 価格 0.001 / 数量 0.01 / 最小約定代金 5 USDT |
| Hyperliquid 現物 HYPE/USDC | 約 7,660 万 USDC | 未取得 | 未確認 |
| Binance 現物 HYPEUSDT | 約 68.5 万 HYPE (約 4,270 万 USDT) | 0.01 USDT | 価格 0.01 / 数量 0.001 / 最小約定代金 5 USDT |
| Coinbase 現物 HYPE-USD | 約 91 万 HYPE | 0.01 USD | 価格 0.01 / 数量 0.001 |

- 取得時の価格は約 63 ドル。
- Hyperliquid の HYPE perp の建玉は約 1,858 万 HYPE (約 11.7 億ドル)。板の上位 20 段の合計は 2 回の取得で「買い 17 万 / 売り 13 万ドル」と「買い 0.2 万 / 売り 26 万ドル」で、1 段目の厚さは数秒で大きく変わる。
- Hyperliquid の現物には HYPE/USDT0 (24h 約 4 万ドル) と HYPE/USDH (24h ほぼ 0) もあるが、ほとんど売買されていない。USDH は 2026-05 に終了が決まり、USDC への切り替えが進んでいる (報道、[[ステーブルコインの比較]])。
- 出来高は先物が中心。Binance では先物の代金が現物の約 15 倍。
- Binance 先物 HYPEUSDT の直近 30 日の平均は 1 日あたり約 6.9 億 USDT。直近 90 日では平日が平均 7.5 億、土日が 4.7 億 USDT で、週末は約 4 割薄い。
- 国内の取引所での扱いは未確認。
- 出典 (公開 API): Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`spotMetaAndAssetCtxs`・`l2Book`)、Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Coinbase Exchange `https://api.exchange.coinbase.com/products/HYPE-USD`・`/stats`・`/ticker`

## 値動きの癖 (実測)

Binance 先物 HYPEUSDT の日足終値 (UTC 0 時区切り、2025-12-08〜2026-12-08) から計算。Binance 現物は 2026-09-24 からしかないので、先物を使った。BTC との比較も同じ場の先物 BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 82% | 9 日 | 0.53 | 0.56 |
| 直近 90 日 | 約 72% | 16 日 | 0.46 | 0.61 |
| 直近 365 日 | 約 88% | 85 日 | 0.45 | 0.84 |

- 直近 365 日の高値は 98.06 USDT (2026-09-23)、安値は 20.48 USDT (2026-01-21)。期間の始めから終わりで +101%。同じ期間に BTC は高値から半値以下になっており ([[BTC]])、向きがまったく違う。
- 大きく動いた日: 2026-01-27 に +23.5% (BTC は +1.0%)、2026-08-19 に +19.3% (この日は BTC も +7.1%)、2026-06-04 に -13.6% (BTC は -0.4%)。BTC がほとんど動かない日に 10% 以上動くことがある。
- 一方、BTC が大きく下げた日にはつられて下げる (例: 2026-11-14 に HYPE -10.3%、BTC -6.1%。いずれも Binance 現物)。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 3.0%、土日 2.3%。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (2026-09-10 22:00〜2026-12-09 21:00 UTC。Hyperliquid は 2,160 回、Binance は 540 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | 0.00116% | 約 10.2% | 9% |
| | 直近 30 日 | 0.00103% | 約 9.0% | 10% |
| | 直近 7 日 | 0.00117% | 約 10.2% | 9% |
| Binance 先物 (4 時間ごと) | 直近 90 日 | 0.00317% | 約 6.9% | 15% |
| | 直近 30 日 | 0.00338% | 約 7.4% | 11% |
| | 直近 7 日 | 0.00277% | 約 6.1% | 21% |

- Hyperliquid は全体の 74% の時間が、ちょうど 0.00125%/時 (金利分だけ。年率約 11%)。90 日の最大は +0.0217%/時、最小は -0.0097%/時。
- Binance の HYPEUSDT は 4 時間ごとの受け払い (`fundingInfo` の `fundingIntervalHours` が 4)。上下限は 1 回あたり ±2%。90 日の最大は 0.005%/回 (= 8 時間 0.01% の金利分を 4 時間に直した値) で、それより上には振れていない。
- 両方の場で買い持ちが払う側が多いが、Hyperliquid の方が年率で 3 ポイントほど高い。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`

## bot で扱うときの注意

- **Hyperliquid 自身の通貨。** Hyperliquid の不具合・障害・規制の話は、HYPE の値段と Hyperliquid での売買のしやすさに同時に効く (推測。実測していない)。Hyperliquid で HYPE を証拠金代わりに持つ、HYPE で稼いで HYPE で持つ、のように偏りが重なりやすい。
- **BTC で隠せない。** 相関が 0.5 前後なので、BTC と逆に持って値動きを消すつもりでも半分ほどしか消えない。
- **最大レバレッジは 10 倍** (Hyperliquid、公開 API `meta` の値)。BTC の 40 倍より低い。
- **場ごとに funding の間隔が違う。** Hyperliquid は 1 時間、Binance は 4 時間。比べるときは 1 時間あたりか年率にそろえる。Binance の間隔は銘柄ごとに変わることがあるので `fundingInfo` を見る。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 4) 桁まで。今の値段 (約 63 ドル) では 0.001 ドル刻み。100 ドルを超えると 0.01 ドル刻みに変わる。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance 先物は 5 USDT 以上。
- **データの長さ。** Binance 現物の日足は 2026-09-24 からしかない。長い期間を見るときは先物か Hyperliquid の足を使う。
- **荒れ方。** 1 年で 5% 超の日が 85 日 (約 4 日に 1 日)。BTC 用の損切り幅をそのまま使わない。

## 出典

一次情報 (すべて 2026-12-10 に確認):

- https://hyperliquid.gitbook.io/hyperliquid-docs/hypercore/staking
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages3.py`):

- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`spotMetaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Binance 現物: `https://data-api.binance.vision/api/v3/klines`、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/klines` (日足 366 本)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/fundingRate`、`/fundingInfo`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/HYPE-USD`、`/stats`、`/ticker`

## 検証

2026-12-10 (別の担当が数字・日付・記述を出典と公開 API で照合。指摘のあった点は直した)
