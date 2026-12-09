# XRP

確認日: 2026-12-10 (実測値はすべて 2026-12-09 21:51〜21:55 UTC ごろに取得。日本時間では 2026-12-10 06:51〜06:55)

## ひとことで

- XRP Ledger というチェーンの通貨。売買は多く、Binance の先物だけで 1 日約 7 億 USDT (取得時の 24 時間)。ほかの通貨との順位は未確認。
- 値動きは BTC にかなり強く連動する (日足の相関 0.85〜0.87、ベータ 1 前後)。BTC より荒い。直近 1 年で日中の高値 2.42 から直近の終値 0.79 USDT まで約 -67%。
- Hyperliquid の perp の funding は、直近 30 日は売り持ちが払う時間が半分近くあり、平均はほぼ 0。

## 何のための通貨か

- XRP Ledger は「事業向けに作られた分散型の公開ブロックチェーン」と公式サイトは説明している。用途として送金とトークン化を挙げる。[xrpl.org: About](https://xrpl.org/about/)
- XRP はこのチェーンの通貨。[xrpl.org: What is XRP](https://xrpl.org/docs/introduction/what-is-xrp)
- 採掘はしない。バリデーターが合意をとる方式で、3〜5 秒ごとに取引の順番と結果を確定させる。[xrpl.org: About](https://xrpl.org/about/)
- 作られたときに 1,000 億 XRP があり、2012 年に 800 億が Ripple 社に渡された。2017 年に 550 億をエスクロー (時間で解ける預け) に入れた。[xrpl.org: What is XRP](https://xrpl.org/docs/introduction/what-is-xrp) 今の流通量・エスクローの残りは未確認。
- 最小単位 (drop) や、口座を作るのに要る最低残高 (reserve) は、このページでは一次情報で確かめていない (未確認)。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 先物 XRPUSDT | 約 8.7 億 XRP (約 7.0 億 USDT) | 0.0001 USDT (約 1.2bp) | 価格 0.0001 / 数量 0.1 / 最小約定代金 5 USDT |
| Binance 現物 XRPUSDT | 約 1.5 億 XRP (約 1.2 億 USDT) | 0.0001 USDT (約 1.2bp) | 価格 0.0001 / 数量 0.1 / 最小約定代金 5 USDT |
| Coinbase 現物 XRP-USD | 約 1.5 億 XRP | 0.0001〜0.0002 USD | 価格 0.0001 / 数量 0.000001 |
| Hyperliquid XRP perp | 約 6,030 万 XRP (約 4,860 万 USD) | 0.00002〜0.0001 USD (約 0.3〜1.2bp、2 回の取得) | 価格は有効数字 5 桁・小数 6 桁まで (今の値段では 0.00001) / 数量 1 XRP / 最大レバレッジ 20 倍 |

- 取得時の価格は約 0.815 ドル。
- Hyperliquid の XRP perp の建玉は約 7,150 万 XRP (約 5,800 万ドル)。板の上位 20 段の合計は片側 9〜23 万ドル (2 回の取得)。
- **Binance の価格の刻みが粗い。** 0.0001 USDT は今の値段の約 1.2bp。最良気配の幅はこれより狭くならない。
- Binance 現物 XRPUSDT の直近 30 日の平均は 1 日あたり約 1.35 億 USDT。直近 90 日では平日が平均 1.85 億、土日が 1.12 億 USDT で、週末は約 4 割薄い。
- 国内の取引所での扱いは未確認。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`、Coinbase Exchange `https://api.exchange.coinbase.com/products/XRP-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`l2Book`)

## 値動きの癖 (実測)

Binance 現物 XRPUSDT の日足終値 (UTC 0 時区切り、2025-12-08〜2026-12-08) から計算。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 79% | 5 日 | 0.87 | 0.87 |
| 直近 90 日 | 約 68% | 12 日 | 0.85 | 1.03 |
| 直近 365 日 | 約 64% | 32 日 | 0.86 | 1.17 |

- 直近 365 日の高値は 2.4172 USDT (2026-01-06)、安値は 0.6461 USDT (2026-12-04)。期間の始めから終わりで -62%。
- 大きく動いた日: 2026-02-05 に -19.7% (BTC -14.0%)、翌 02-06 に +21.0% (BTC +12.2%)。2026-12-04 に -13.5% (BTC -13.9%)。BTC の大きな日にそのまま、またはそれ以上に動く。
- BTC が小さく動いた日に大きく動くこともある: 2026-08-20・08-21 にそれぞれ +14.7% (BTC +5.3%・+7.3%)、2026-09-15 に -9.8% (BTC -3.3%)。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 2.6%、土日 1.7%。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (2026-09-10 22:00〜2026-12-09 21:00 UTC。Hyperliquid は 2,160 回、Binance は 270 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | 0.00073% | 約 6.4% | 20% |
| | 直近 30 日 | -0.00005% | 約 -0.4% | 45% |
| | 直近 7 日 | -0.00058% | 約 -5.1% | 62% |
| Binance 先物 (8 時間ごと) | 直近 90 日 | 0.00382% | 約 4.2% | 26% |
| | 直近 30 日 | 0.00194% | 約 2.1% | 36% |
| | 直近 7 日 | -0.00087% | 約 -0.9% | 52% |

- Hyperliquid でちょうど 0.00125%/時 (金利分だけ) だったのは全体の 57%。BTC (63%) より少なく、下げ局面でマイナスに振れる時間が多い。90 日の最大は +0.0093%/時、最小は -0.0038%/時。
- 直近 30 日は最大でも 0.00125%/時で、上に振れた時間がない。直近 7 日は売り持ちが払う側。
- Binance の XRPUSDT は 8 時間ごとの受け払い。上下限は 1 回あたり ±0.375% (`fundingInfo`)。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`

## bot で扱うときの注意

- **ほぼ「荒い BTC」。** 相関 0.85 前後、ベータ 1 前後なので、BTC と同時に持つと同じ向きの賭けが重なる。分散のつもりで足しても分散にならない。
- **Binance は刻みが値段に比べて粗い。** 0.0001 USDT が約 1.2bp。値段がさらに下がると、刻み 1 つの比率はもっと大きくなる。Hyperliquid の perp は 0.00001 ドル刻みで細かい。
- **funding の向きが変わりやすい。** 直近 7 日は両方の場でマイナス。「買い持ちが払う」前提を置かない。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 6) 桁まで。1 ドル未満では有効数字 5 桁が効いて 0.00001 ドル刻み、1 ドル以上 10 ドル未満では 0.0001 ドル刻み。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **数量は整数 (Hyperliquid)。** szDecimals が 0 なので 1 XRP 単位。
- **最大レバレッジは 20 倍** (Hyperliquid、公開 API `meta` の値)。
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance は 5 USDT 以上。
- **送金は速い。** チェーン上は 3〜5 秒で確定する (上の公式の説明)。ただし取引所ごとの入出金の処理時間は未確認。

## 出典

一次情報 (すべて 2026-12-10 に確認):

- https://xrpl.org/about/
- https://xrpl.org/docs/introduction/what-is-xrp
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages3.py`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (XRPUSDT と BTCUSDT の日足 366 本)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/fundingRate`、`/fundingInfo`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/XRP-USD`、`/stats`、`/ticker`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`)

## 検証

2026-12-10 (別の担当が数字・日付・記述を出典と公開 API で照合。指摘のあった点は直した)
