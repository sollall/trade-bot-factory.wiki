# AVAX (Avalanche)

確認日: 2026-12-10 (実測値は 2026-12-09 21:11〜21:20 UTC ごろに取得)

## ひとことで

- Avalanche というチェーンの手数料とステーキングに使う通貨。BTC と比べるとずっと薄い (Binance 現物の 1 日の代金は直近 30 日の平均で約 1,570 万 USDT、実測)。
- 荒い。直近 1 年の実現ボラティリティは年率約 72% (BTC は約 47%)。1 年で高値 14.95 → 安値 5.00 USDT と、3 分の 1 になった (実測)。
- BTC との日次の相関は約 0.70、ベータは約 1.06 (直近 365 日、実測)。ただし BTC と関係なく 1 日 +23% 動いた日もある。
- Hyperliquid の無期限先物 (perp) の funding は BTC と違い、**直近 30 日は 7 割の時間がマイナス** (売り持ちが払う側)。

## 何のための通貨か

- Avalanche の主なネットワーク (Primary Network) の 3 つのチェーン (X / P / C) の共通の通貨。取引の手数料は AVAX で払う。[Avalanche Builder Hub: AVAX token](https://build.avax.network/docs/quick-start/avax-token)
  - C-Chain: Ethereum と同じ形 (EVM) のスマートコントラクトのチェーン。Chain ID は 43114。DEX やトークンはたいていここ。
  - P-Chain: バリデーターとステーキング、L1 (独自のチェーン) の作成。
  - X-Chain: Avalanche ネイティブのトークンの作成と送金。
- ステーキング: バリデーターは 2,000 AVAX 以上、委任は 25 AVAX 以上。期間はバリデーターが 48 時間〜1 年、委任が 2 週間〜1 年。報酬は稼働率 90% 以上が条件。[Builder Hub: How to stake](https://build.avax.network/docs/primary-network/validate/how-to-stake)
- 発行の上限は 7.2 億 AVAX。最初に 3.6 億を発行し、残りはステーキングの報酬として少しずつ出る。手数料は burn され (X / P / C と AVAX をガスに使う L1 の分)、burn した分は上限から戻らない。[Avalanche Tokenomics FAQ](https://support.avax.network/en/articles/6912428-tokenomics-faq) (いまの総量と burn の累計は **未確認**)

## 流動性と主な取引の場 (実測)

| 場 | 24h の代金 | 最良気配 | 刻み・最小 |
|---|---|---|---|
| Binance 現物 AVAXUSDT | 約 945 万 USDT (直近 30 日の平均は 1 日 約 1,570 万 USDT) | 5.776 / 5.777 (約 1.7bp) | 価格 0.001 / 数量 0.01 AVAX / 最小 5 USDT |
| Binance 先物 AVAXUSDT (無期限) | 未取得 | 未取得 | 価格 0.001 / 数量 1 AVAX / 最小 5 USDT |
| Coinbase AVAX-USD | 約 74.6 万 AVAX (約 430 万 USD) | 未取得 | 価格 0.001 / 数量 0.00000001 / 成行の最小 1 USD |
| Hyperliquid AVAX perp | 約 346 万 USD | 5.7768 / 5.7769 | 数量 0.01 AVAX、価格は有効数字 5 桁かつ小数 4 桁まで (5 ドル台なら 0.0001)、最小の注文代金 10 USD、最大レバレッジ 10 倍 |
| bitbank AVAX/JPY (国内) | 未取得 | 未取得 | 価格の小数 3 桁 / 最小数量 0.0001 AVAX、手数料 maker −0.02% / taker 0.12% |

- 取得時の価格は約 5.77 ドル。
- Hyperliquid AVAX perp の建玉は約 148 万 AVAX (約 850 万ドル)。板の上位 20 段は買い約 6.9 万ドル、売り約 8.8 万ドル (1 回の取得)。BTC (上位 20 段で数百万ドル) とは桁が違う。
- GMO コインの公開 API の銘柄一覧 (2026-12-09 取得) に AVAX は無い。国内では bitbank にある。
- 出典 (公開 API): Binance `GET /api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、`/fapi/v1/exchangeInfo`・`/fapi/v1/fundingInfo`、Coinbase `GET /products/AVAX-USD`・`/stats`、Hyperliquid `POST /info` (`metaAndAssetCtxs`・`l2Book`・`fundingHistory`)、bitbank `GET /v1/spot/pairs`

## 値動きの癖 (実測)

Binance AVAXUSDT と BTCUSDT の日足終値 (UTC 0 時区切り、2025-12-09〜2026-12-08) から計算。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは普通の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 89% | 5 日 | 0.73 | 0.83 |
| 直近 90 日 | 約 91% | 16 日 | 0.57 | 0.95 |
| 直近 365 日 | 約 72% | 46 日 | 0.70 | 1.06 |

- 直近 365 日の高値は 14.95 USDT (2026-01-14)、安値は 5.00 USDT (2026-12-04)。
- 大きく動いた日 (終値どうしの騰落率): 2026-02-05 に −14.4% (BTC −14.0%)、2026-11-14 に −13.7% (BTC −6.1%)、2026-12-04 に −12.8% (BTC −13.9%)。上げは 2026-09-19 に +23.0%、翌 09-20 に +12.1% で、どちらも BTC はほぼ動いていない。理由は調べていない (**未確認**)。
- BTC が大きく下げた日は一緒に下げるが、AVAX だけが大きく動く日もある。ヘッジの比率を BTC からの回帰だけで決めると外れる。

## 先物の資金調達率 (funding)

仕組みは [[Hyperliquid]] と [[BTC]] のページと同じ (1 時間ごと、金利分は 1 時間 0.00125%、上限 1 時間 0.5%)。Binance の AVAXUSDT は 8 時間ごとで、上限と下限は ±0.375% (`/fapi/v1/fundingInfo`、2026-12-09)。

Hyperliquid の AVAX perp の傾向 (実測。`fundingHistory`、2026-09-10 22:00 〜 2026-12-09 21:00 UTC の 2,160 時間分):

| 期間 | 平均 (1 時間あたり) | 年率換算 | マイナスだった時間の割合 | 金利分ちょうどの割合 |
|---|---|---|---|---|
| 直近 90 日 | +0.00015% | 約 +1.3% | 40% | 37% |
| 直近 30 日 | −0.00081% | 約 −7.1% | 70% | 8% |
| 直近 7 日 | −0.00083% | 約 −7.3% | 75% | 7% |

- 90 日の最大は +0.0102%/時、最小は −0.0056%/時。上限には遠い。
- 直近 30 日は最大でも金利分 (+0.00125%) で、上に振れた時間が無い。下げ相場で売り持ちが増え、売り持ちが買い持ちに払う時間が多い。
- [[Hyperliquid]] のページの 180 日 (2026-06〜12) では平均 +0.00029%/時、マイナス 34%。BTC・ETH (マイナス 1 割前後) よりマイナスに寄りやすい。
- 年率換算は単純に 24 × 365 を掛けただけ。将来の率を約束するものではない。

## bot で扱うときの注意

- **板が薄い。** Hyperliquid の上位 20 段の合計が 10 万ドルに届かない時間がある。数万ドルの成行で値が動く前提で、注文の大きさと滑りを見積もる。
- **最大レバレッジは Hyperliquid で 10 倍** (BTC は 40 倍)。維持証拠金は 5% (最大レバレッジの必要証拠金の半分)。建玉が大きくなると段階で下がる ([[Hyperliquid]] の清算の節)。
- **funding の向きが BTC と逆になりやすい。** 長く持つ戦略では、BTC と同じ「買い持ちが払う」前提で見積もらない。
- **場ごとに最小注文が違う。** Binance 先物は数量 1 AVAX 刻み・最小 5 USDT、Hyperliquid は 0.01 AVAX 刻み・最小 10 USD。
- **国内は bitbank だけ (調べた 2 社の中で)。** 手数料は taker 0.12% と海外より高い。GMO コインには無い。
- **入出金に使うチェーンを間違えない。** C-Chain と X-Chain はアドレスの形が違う。取引所がどちらに対応しているかは場ごとに確かめる (各取引所の対応は **未確認**)。

## 出典

一次情報 (2026-12-10 に確認):

- https://build.avax.network/docs/quick-start/avax-token
- https://build.avax.network/docs/primary-network/validate/how-to-stake
- https://support.avax.network/en/articles/6912428-tokenomics-faq (上限 7.2 億、最初の 3.6 億、burn。2026-12-10 の検証で本文を確認)
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding

実測に使った公開 API (読み取りだけ、認証なし、2026-12-09 21:11〜21:20 UTC):

- Binance: `https://data-api.binance.vision/api/v3/klines` (AVAXUSDT と BTCUSDT の日足 366 本)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`https://fapi.binance.com/fapi/v1/exchangeInfo`、`/fapi/v1/fundingInfo`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/AVAX-USD`、`/stats`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`fundingHistory`、`l2Book`)
- bitbank: `https://api.bitbank.cc/v1/spot/pairs`、GMO コイン: `https://api.coin.z.com/public/v1/symbols`
- スクリプト: `scripts/pages.py` (`avax`)

## 検証

2026-12-10 (別の担当が数字・日付・記述を出典と公開 API で照合。指摘のあった点は直した)
