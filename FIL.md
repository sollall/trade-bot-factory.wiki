# FIL (Filecoin)

確認日: 2026-12-12 (実測値はすべて 2026-12-12 10:09〜10:16 UTC ごろに取得。日本時間では 2026-12-12 19:09〜19:16)

## ひとことで

- 分散ストレージの Filecoin の通貨。データを預かる側 (ストレージ提供者) が担保として預け、報酬として受け取る。
- 値動きは BTC についていくが、BTC より荒い (日足の相関 0.58〜0.74、ベータ 0.85〜1.14、365 日のボラ 年率約 90%)。直近 365 日で -71%。
- 2026-10 中旬に、Protocol Labs と財団の 6 年がかりの解除が終わった。新しく出回る量は年 2% ほどに減った (計算は下)。国内の取引所に円の板は無い。

## 何のための通貨か

- **担保と報酬。** ストレージ提供者は、受け取れそうな報酬をもとに決まる量の FIL を担保 (pledge collateral) として預ける。約束どおりに保管しないと担保と報酬が削られる。[Filecoin Docs: Crypto-economics](https://docs.filecoin.io/basics/what-is-filecoin/crypto-economics)
- **ブロック報酬の出し方。** 報酬の 75% は 180 日かけて少しずつ受け取れ、25% はすぐ使える。報酬の原資は 2 つで、ネットワークの容量の伸びに応じて出る最大 7.7 億 FIL (baseline minting) と、半減期 6 年で出る 3.3 億 FIL (simple minting)。将来の採掘の仕組みのための 3 億 FIL の枠もある (同じ公式文書)。
- **上限。** 流通量の上限は 20 億 FIL。ガス代や罰金で焼かれる (burn) 分があるので、20 億には届かない (同じ公式文書)。Filfox の公開 API も最大供給を 20 億としている。
- **Protocol Labs と財団の分は 6 年、SAFT の投資家の分は 3 年で解除** (同じ公式文書)。2020-10 の開始から 6 年なので、2026-10 で解除が終わった。終わった日は 10-14 とする記事と 10-15 とする記事がある (二次情報)。

チェーン上の数字 (Filfox `https://filfox.info/api/v1/overview`、2026-12-12 10:13 UTC、ブロック高 6,625,462):

| 項目 | 値 |
|---|---|
| 流通量 | 約 9.30 億 FIL |
| 発行済み (totalSupply) | 約 9.86 億 FIL |
| 担保としてロック中 | 約 5,657 万 FIL (流通量の約 6.1%) |
| 焼かれた累計 | 約 4,320 万 FIL |
| 1 日に新しく採掘された量 | 約 5.10 万 FIL (365 倍で年約 1,860 万 FIL、流通量の約 2.0%) |
| 容量 (生のバイト数 / 品質調整後) | 約 1.07 EiB / 約 10.3 EiB。24 時間で生の容量が約 6.5 PiB 減った |
| 活動中のストレージ提供者 | 416 |

- CoinGecko の流通量は約 8.56 億 FIL で、Filfox (9.30 億) と数え方が違う (二次情報、2026-12-12)。
- **解除の終わりで出回る量が減った。** 報道では、解除が終わる前は年 88〜89 百万 FIL (うち解除が 67〜68 百万)、終わった後は年 21〜22 百万 FIL で、約 75% 減 ([Crypto Briefing 2026-10-10](https://cryptobriefing.com/filecoin-six-year-vesting-ends-fil-issuance/)、二次情報)。上の Filfox の採掘量 (年約 1,860 万) とおおむね合う。
- **保管の需要。** 財団などの 2026 年の方針は、容量を増やすことから「お金を払う利用 (paid onchain deals) を増やす」ことに軸を移す、というもの。Filecoin Onchain Cloud を支払いの標準にし、ステーブルコインでの支払いも入れる。容量や保管量の数字は出していない ([Filecoin: The 2026 Filecoin Network Strategy](https://filecoin.io/blog/the-2026-filecoin-network-strategy)、2026-02-19)。報道では、Onchain Cloud の年換算の支払いは 2026-08 で約 5.9 万ドルと、まだ小さい (Crypto Briefing、二次情報)。
- **値動き。** 解除が終わった 2026-10-15 の FIL は +6.1% (BTC +0.7%)。そこから 12-11 までに約 66% 下げている (1.16 → 0.40 USDT、Binance 現物の日足)。解除の終わりが値段を支えたとは言えない。
- 米国の現物 ETF は無い。Grayscale Filecoin Trust は店頭のみ ([[銘柄の特徴の比較]] の表 2。このページでは確かめ直していない)。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 先物 FILUSDT | 約 8,761 万 FIL (約 3,447 万 USDT) | 0.0001 USDT (約 2.6bp) | 価格 0.0001 / 数量 0.1 / 最小約定代金 5 USDT |
| OKX 先物 FIL-USDT-SWAP | 約 5,258 万 FIL (約 2,060 万 USDT) | 0.0001 USDT | 未取得 |
| Bybit 先物 FILUSDT | 約 593 万 FIL (約 233 万 USDT) | 0.0001 USDT | 価格 0.0001 / 数量 0.1 / 最小約定代金 5 USDT |
| Binance 現物 FILUSDT | 約 550 万 FIL (約 217 万 USDT) | 0.0001 USDT | 価格 0.0001 / 数量 0.01 / 最小約定代金 5 USDT |
| OKX 現物 FIL-USDT | 約 553 万 FIL (約 218 万 USDT) | 0.0002 USDT | 未取得 |
| Hyperliquid FIL perp | 約 178 万 FIL (約 70 万 USD) | 0.00001 USD (約 0.26bp) | 価格は有効数字 5 桁・小数 5 桁まで / 数量 0.1 FIL / 最大レバレッジ 5 倍 |
| Coinbase 現物 FIL-USD | 約 83 万 FIL | 0.0004 USD | 価格 0.0001 / 数量 0.001 |

- 取得時の価格は約 0.392 ドル。24 時間は金曜 10 時〜土曜 10 時 (UTC)。
- 建玉: Binance 先物 約 6,282 万 FIL (約 2,460 万ドル)、Bybit 約 1,734 万 FIL (約 680 万ドル)、Hyperliquid 約 569 万 FIL (約 220 万ドル)。
- Hyperliquid の板の上位 20 段の合計は、買い約 2.3 万ドル、売り約 5.6 万ドル (1 回の取得)。最良気配は狭いが、薄い。
- Binance では先物の代金が現物の約 16 倍。
- Binance 現物 FILUSDT の直近 30 日の平均は 1 日あたり約 579 万 USDT。直近 90 日では平日が平均 1,140 万、土日が 1,246 万 USDT で、**土日の方がわずかに多い** (多くの銘柄は土日が 2〜4 割薄い)。
- 国内: bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade の公開 API に円建ての組は無い (2026-12-12 10:16 UTC)。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/openInterest`、Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`、OKX `https://www.okx.com/api/v5/market/ticker`、Coinbase Exchange `https://api.exchange.coinbase.com/products/FIL-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`l2Book`)

## 値動きの癖 (実測)

Binance 現物 FILUSDT の日足終値 (UTC 0 時区切り、2025-12-11〜2026-12-11、366 本) から計算。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 104% | 4 日 | 0.74 | 0.85 |
| 直近 90 日 | 約 110% | 26 日 | 0.58 | 1.09 |
| 直近 365 日 | 約 90% | 71 日 | 0.61 | 1.14 |

- 直近 30 日は 2026-12 初めの急落 (BTC が 12-03 に -10.3%、12-04 に -13.9%) を含むので、ボラティリティが高く出ている。この 2 日の FIL は -2.9% と -20.3%。
- 直近 365 日の高値は 1.689 USDT (2026-01-05)、安値は 0.3597 USDT (2026-12-04)。期間の始めから終わりで -71.2%。
- 大きく動いた日: 2026-12-04 に -20.3% (BTC -13.9%)、2026-02-25 に +20.7% (BTC +6.1%)、2026-09-13 に +18.8% (BTC -0.6%。理由は未確認)、2026-06-05 に -15.1% (BTC -4.4%)。
- 2025-10-10 の市場全体の急落では、終値で -26.7%、日中の安値は前日比 -86.1% (Binance 現物)。板の薄い時間には値が大きく外れることがある。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 4.01%、土日 4.11%。週末も平日と同じくらい動く。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (Hyperliquid は 1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (Hyperliquid は 2026-09-13 11:00〜2026-12-12 10:00 UTC の 2,160 回、Binance は 2026-09-13 16:00〜2026-12-12 08:00 UTC の 270 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | 0.00038% | 約 3.3% | 27% |
| | 直近 30 日 | -0.00116% | 約 -10.2% | 65% |
| | 直近 7 日 | -0.00210% | 約 -18.3% | 89% |
| Binance 先物 (8 時間ごと) | 直近 90 日 | 0.00182% | 約 2.0% | 33% |
| | 直近 30 日 | -0.00204% | 約 -2.2% | 54% |
| | 直近 7 日 | -0.00353% | 約 -3.9% | 71% |

- **直近 30 日は売りが払う側。** 12 月の急落のあと、両方の場でマイナスが多い。90 日で見ると買いが払う側だが、年率 2〜3% と小さい。
- Hyperliquid は全体の 60% の時間が、ちょうど 0.00125%/時 (金利分だけ)。90 日の最大は +0.0140%/時、最小は -0.0124%/時。
- Binance の上下限は 1 回あたり ±2% (`fundingInfo`)。90 日の最小は -0.0729%/回。
- Bybit 先物 (8 時間ごと) は直近 90 日の平均が年率約 0.4%、マイナスの回が 41%。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`、Bybit `GET https://api.bybit.com/v5/market/funding/history`

## bot で扱うときの注意

- **Hyperliquid は薄い。** 24 時間で約 70 万ドル、板の上位 20 段で片側 2〜6 万ドル。最大レバレッジも 5 倍。値段の基準と売買の中心は Binance 先物。
- **BTC で半分ほどしか消えない。** 相関 0.6 前後。BTC と逆に持っても FIL 固有の動きが残る。
- **刻みが値段に対して粗い。** Binance は現物も先物も 0.0001 USDT 刻みで、今の値段 (約 0.39) では 1 刻み約 2.6bp。値段がもっと下がると刻みの割合は大きくなる。
- **大きな外れ値。** 2025-10-10 には日中に前日比 -86% まで付いた。逆指値 (ストップ) が想定よりずっと下で約定しうる。
- **供給の出来事は終わった。** 大口の解除は 2026-10 で終わり、いまの新規の供給は採掘の報酬だけ (年約 2%)。担保のロック (流通の約 6%) が解けて売られる動きは測っていない (未確認)。
- **週末も薄くならない。** 代金も値動きも土日が平日並み。週末に止める前提の仕組みでは注意。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 5) 桁まで。今の値段では 0.00001 ドル刻み。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance と Bybit は 5 USDT 以上。

## 出典

一次情報 (すべて 2026-12-12 に確認):

- https://docs.filecoin.io/basics/what-is-filecoin/crypto-economics
- https://filecoin.io/blog/the-2026-filecoin-network-strategy
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size

二次情報 (2026-12-12 に確認):

- https://cryptobriefing.com/filecoin-six-year-vesting-ends-fil-issuance/ (解除の終わりと発行量の変化、Onchain Cloud の支払い額)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (流通量)

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages7.py`、建玉は `--addon`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (FILUSDT と BTCUSDT の日足 366 本、出来事の日の日足)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/fundingRate`、`/fundingInfo`、`/openInterest`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Bybit: `https://api.bybit.com/v5/market/tickers`、`/instruments-info`、`/funding/history`
- OKX: `https://www.okx.com/api/v5/market/ticker`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/FIL-USD`、`/stats`、`/ticker`
- Filfox: `https://filfox.info/api/v1/overview` (流通量・担保・焼かれた量・採掘量・容量)
- 国内: bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade の銘柄一覧

## 検証

未検証
