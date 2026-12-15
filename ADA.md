# ADA (Cardano)

確認日: 2026-12-12 (実測値はすべて 2026-12-12 10:09〜10:13 UTC ごろに取得。日本時間では 2026-12-12 19:09〜19:13)

## ひとことで

- Cardano (チェーン) の通貨。手数料の支払いとステーキング (PoS) に使う。発行の上限は 450 億 ADA で、まだ出ていない分 (準備金) から少しずつ報酬として出てくる。
- 値動きは BTC にかなりついていく (日足の相関 0.75〜0.78) が、BTC より荒い (直近 365 日のボラ年率約 74%、ベータ 1.18)。直近 365 日で -71% と、主な通貨の中でも下げが大きい。
- 先物の funding は、直近 30 日は Binance・Hyperliquid とも「売りが払う側」に傾いている。売買の中心は Binance の先物で、Binance 現物は先物の 7 分の 1 ほど。

## 何のための通貨か

- **手数料とステーキング。** Cardano の取引手数料は ADA で払う。ADA をステークプールに委任すると、ブロックを作る権利の重みになり、報酬を受け取れる。
- **供給の決まり。** 上限は 450 億 ADA。毎エポック (5 日)、準備金の 0.3% が報酬の元に回り、そのうち 20% は運営資金 (treasury) に入る。[Cardano Docs: Monetary policy](https://docs.cardano.org/explore-cardano/monetary-policy)
- **いまの数字** (Koios の公開 API、エポック 673、2026-12-12 取得):

| 項目 | いま (エポック 673) | 約 1 年前 (エポック 600) |
|---|---|---|
| 発行済み (上限 450 億から準備金を引いた分) | 390.5 億 ADA | 383.0 億 ADA |
| 準備金 (まだ出ていない分) | 59.5 億 ADA | 67.0 億 ADA |
| 流通 | 368.5 億 ADA | 未取得 |
| 運営資金 (treasury) | 14.4 億 ADA | 16.5 億 ADA |
| 受け取られていない報酬 | 7.5 億 ADA | 未取得 |

- 1 年で準備金から約 7.5 億 ADA (発行済みの約 1.9%) が出た。運営資金は、支出の決議 (オンチェーンの投票) で使われて 1 年で約 2 億減っている。
- CoinGecko の流通量は 376.0 億 ADA (2026-12-12。二次情報)。Koios の「流通」とは数え方が違い、約 7.5 億の差がある (受け取られていない報酬を入れるかどうかの差と見られる。推測)。時価総額は約 47 億ドル (CoinGecko)。
- Cardano の DeFi の預かり額は約 3,760 万ドル (DefiLlama `v2/chains`、2026-12-12)。

**大きな更新と停止の履歴**

| 日 (UTC) | 出来事 | ADA (Binance 現物の日足) | BTC |
|---|---|---|---|
| 2025-11-21 | 本番のチェーンが 2 つに分かれた。壊れた形の委任の取引が、2022 年からあった読み取りの不具合を突いた。ブロックは両方の枝で作られ続け、約 08:00〜22:17 UTC のあいだ分かれていた。全ノードが本線に戻って解決 ([Intersect の報告](https://intersectmbo.org/news/incident-report-network-partition-analysis-and-resolution-strategy)、[Cardano Foundation](https://cardanofoundation.org/blog/november-2025-cardano-shows-resilience)) | -5.4% (日中の安値は前日比 -10.4%) | -1.7% |
| 2026-07-18 | Van Rossem のハードフォーク。プロトコルのバージョン 11 に。主にスマートコントラクトの費用と速さの変更 (二次情報。[Cointelegraph](https://cointelegraph.com/news/cardano-activates-van-rossem-hard-fork-paving-way-for-leios)) | 0.0% | +1.4% |

- Cardano Foundation は 2025-11 の件を「8 年で初めての、合意の層での大きな乱れ」と書いている。
- 処理量を大きく増やす Leios は、2026-12-12 時点で本番の日付が決まっていない (二次情報。2026-06 から公開のテストネットで試験中)。
- 米国の ETF と CME 先物の話は [[銘柄の特徴の比較]] の表 2 にある (このページでは確かめ直していない)。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 先物 ADAUSDT | 約 4.50 億 ADA (約 5,620 万 USDT) | 0.0001 USDT (約 8bp) | 価格 0.0001 / 数量 1 / 最小約定代金 5 USDT |
| Bybit 先物 ADAUSDT | 約 2.15 億 ADA (約 2,690 万 USDT) | 0.0001 USDT | 価格 0.0001 / 数量 1 / 最小約定代金 5 USDT |
| Binance 現物 ADAUSDT | 約 6,110 万 ADA (約 760 万 USDT) | 0.0001 USDT (約 8bp) | 価格 0.0001 / 数量 0.1 / 最小約定代金 5 USDT |
| Coinbase 現物 ADA-USD | 約 4,440 万 ADA (約 550 万 USD) | 0.00001 USD (約 0.8bp) | 価格 0.00001 / 数量 0.00000001 |
| Hyperliquid ADA perp | 約 3,520 万 ADA (約 441 万 USD) | 0.00001 USD (約 0.8bp) | 価格は有効数字 5 桁・小数 6 桁まで (今の値段では 0.00001) / 数量 1 ADA / 最大レバレッジ 10 倍 |
| OKX 現物 ADA-USDT | 約 197 万 USDT | 0.0001 USDT | 未取得 |

- 取得時の価格は約 0.125 ドル。
- **Binance の刻みが粗い。** 0.0001 は今の値段の約 8bp。Binance の現物も先物も気配の幅は刻み 1 つで、板の厚さではなく刻みで決まっている。Coinbase と Hyperliquid は刻みが 10 分の 1。
- Binance では先物の代金が現物の約 7.4 倍。
- 建玉: Binance 先物は約 4,700 万ドル ([[銘柄の特徴の比較]])、Bybit 先物は約 3,310 万ドル、Hyperliquid は約 1.51 億 ADA (約 1,890 万ドル)。Hyperliquid の板の上位 20 段は買い約 29 万、売り約 34 万ドル (1 回の取得)。
- Binance 現物 ADAUSDT の直近 30 日の平均は 1 日あたり約 1,980 万 USDT。直近 90 日では平日が平均 2,860 万、土日が 2,240 万 USDT で、週末は約 22% 薄い。
- 国内: 円建ての板 (取引所形式) があるのは bitbank・GMO コイン・BitTrade (各社の公開 API。bitFlyer・Coincheck には無い。販売所だけの扱いはこの方法では分からない)。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`、Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`、OKX `https://www.okx.com/api/v5/market/ticker`、Coinbase Exchange `https://api.exchange.coinbase.com/products/ADA-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`l2Book`)

## 値動きの癖 (実測)

Binance 現物 ADAUSDT の日足終値 (UTC 0 時区切り、2025-12-11〜2026-12-11 の 366 本) から計算。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 82% | 5 日 | 0.78 | 0.74 |
| 直近 90 日 | 約 76% | 15 日 | 0.75 | 0.97 |
| 直近 365 日 | 約 74% | 61 日 | 0.77 | 1.18 |

- 直近 30 日は 2026-12 初めの急落 (BTC が 12-03 に -10.3%、12-04 に -13.9%) を含む。ADA は 12-04 に -13.6% (日中の安値は前日比 -21.5%)。
- 直近 365 日の高値は 0.455 USDT (2025-12-11、期間の初日)、安値は 0.1104 USDT (2026-12-04)。期間の始めから終わりで -70.6%。
- 大きく動いた日: 2026-08-21 に +15.1% (BTC +7.3%)、2026-02-25 に +14.8% (BTC +6.1%)、2026-02-05 に -14.3% (BTC -14.0%)、2026-06-05 に -12.8% (BTC -4.4%。理由は未確認)。
- 2025-10-10 の市場全体の急落では、Binance 現物の日中の安値が前日比 -66.4% まで付いた (終値は -22.1%)。板が一時的に空になると、ここまで外れる。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 2.91%、土日 2.26%。
- ほかの銘柄との連動も強い (365 日でほかの 27 銘柄との相関の平均 0.67、DOGE とは 0.87。[[銘柄の特徴の比較]])。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (Hyperliquid は 1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (Hyperliquid は 2026-09-13 11:00〜2026-12-12 10:00 UTC の 2,160 回、Binance は 2026-09-13 16:00〜2026-12-12 08:00 UTC の 270 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | -0.00043% | 約 -3.8% | 48% |
| | 直近 30 日 | -0.00112% | 約 -9.8% | 68% |
| | 直近 7 日 | -0.00163% | 約 -14.3% | 81% |
| Binance 先物 (8 時間ごと) | 直近 90 日 | +0.0012% | 約 +1.3% | 37% |
| | 直近 30 日 | -0.0056% | 約 -6.2% | 61% |
| | 直近 7 日 | -0.0083% | 約 -9.1% | 67% |

- **直近ほど売りが払う側に寄っている。** 直近 30 日には 12 月初めの急落が入るが、直近 7 日はさらにマイナスが深い。
- Hyperliquid で金利分ちょうど (0.00125%/時) だったのは 33% の時間。90 日の最大は +0.0055%/時、最小は -0.0101%/時。
- Bybit 先物 (8 時間ごと) は直近 90 日 +2.4%/年 (マイナスの回 36%)、直近 30 日 -0.2%、直近 7 日 -2.8%。
- Hyperliquid が Binance より低い (マイナスが深い) のは、28 銘柄の中で ADA・AVAX・TRUMP だけ ([[銘柄の特徴の比較]])。
- Binance の上下限は 1 回あたり ±0.375% (`fundingInfo`)。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`、Bybit `GET https://api.bybit.com/v5/market/funding/history`

## bot で扱うときの注意

- **Binance の刻みが値段の約 8bp。** 指値を 1 刻み動かすだけで 8bp 変わる。値段が下がるほど刻みの割合は大きくなる。小さな値幅を取る作りは、Coinbase か Hyperliquid (刻み 0.00001) の方が合う。
- **荒い BTC。** 相関 0.77、ベータ 1.18。BTC と逆に持てば大半は消えるが、下げの日は BTC より大きく下げることがある。
- **板が空になる日がある。** 2025-10-10 の Binance 現物の安値は -66%。成行の損切りが極端な値で約定しうる。
- **チェーンが分かれたことがある。** 2025-11-21 は約 14 時間、2 本の履歴が並んだ。入出金の確定を待つ回数を多めにとる (推測。取引所ごとの対応は未確認)。
- **funding の符号が場で違う。** 90 日では Binance がプラス、Hyperliquid がマイナス。比べるときは 1 時間あたりか年率にそろえる。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 6) 桁まで。今の値段では 0.00001 ドル刻み。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance と Bybit は 5 USDT 以上。

## 出典

一次情報 (すべて 2026-12-12 に確認):

- https://docs.cardano.org/explore-cardano/monetary-policy
- https://intersectmbo.org/news/incident-report-network-partition-analysis-and-resolution-strategy (検索結果の抜粋で確認)
- https://cardanofoundation.org/blog/november-2025-cardano-shows-resilience (検索結果の抜粋で確認)
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size

二次情報 (2026-12-12 に確認):

- https://cointelegraph.com/news/cardano-activates-van-rossem-hard-fork-paving-way-for-leios (Van Rossem と Leios の状況)
- https://www.theblock.co/news/ecosystems/2025-11-23-hoskinson-involves-fbi-after-developers-careless-experiment-splits-cardano-blockchain-380056 (2025-11 の分岐の背景)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (流通量と時価総額)

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages5.py`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (ADAUSDT と BTCUSDT の日足 366 本、出来事の日の日足)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/fundingRate`、`/fundingInfo`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Bybit: `https://api.bybit.com/v5/market/tickers`、`/instruments-info`、`/funding/history`
- OKX: `https://www.okx.com/api/v5/market/ticker`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/ADA-USD`、`/stats`、`/ticker`
- Koios: `https://api.koios.rest/api/v1/totals` (供給・準備金・運営資金)
- DefiLlama: `https://api.llama.fi/v2/chains`
- 国内: bitFlyer `https://api.bitflyer.com/v1/markets`、bitbank `https://api.bitbank.cc/v1/spot/pairs`、GMO コイン `https://api.coin.z.com/public/v1/symbols`、Coincheck `https://coincheck.com/api/exchange_status`、BitTrade `https://api-cloud.bittrade.co.jp/v1/common/symbols`

## 検証

- 2026-12-15: 別の目で確認。書いた担当とは別のスクリプト (`scripts/coin_verify_2026_12_15.py`、2026-12-15 10:39 UTC ごろ取得) と公開 API で取り直した。
  - 合っていた: 2025-12-11〜2026-12-11 の高値 0.455・安値 0.1104・騰落率 −70.6%・5% 超は 61 日、2025-11-21 の −5.4% (日中 −10.4%、BTC −1.7%)、2026-07-18 の 0.0% (BTC +1.4%)、12-04 の −13.6% (日中 −21.5%)、2026-08-21・02-25・02-05・06-05 の騰落率と BTC、2025-10-10 の日中 −66.4%・終値 −22.1%。Binance 現物の日足と一致。
  - 合っていた (時点差の範囲): 365 日の相関 0.77・ベータ 1.17・ボラ 74%。funding の 90 日 年率は Hyperliquid −4.4%・Binance +0.7% (ページは 12-12 時点で −3.8%・+1.3%)。Binance の上下限 ±0.375%。
  - 合っていた (Koios): エポック 673 と 600 の発行済み・準備金・流通・運営資金・受け取られていない報酬は表の値と一致。準備金から報酬に回す率 0.003・運営資金への割合 0.2 (`epoch_params`) は「0.3%・20%」と一致。Cardano の TVL 約 3,490 万ドル (DefiLlama、12-15。ページの 3,760 万は 12-12 の値)。国内は bitbank・GMO コイン・BitTrade に円の板があり、bitFlyer・Coincheck には無い。
  - 直したところは無い。2025-11-21 の分岐の時刻、Van Rossem の日付、Leios の状況 (報道・公式ブログ) は開き直していない (未確認)。
