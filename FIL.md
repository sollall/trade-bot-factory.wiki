# FIL (Filecoin)

確認日: 2026-12-12 (実測値はすべて 2026-12-12 10:09〜10:16 UTC ごろに取得。日本時間では 2026-12-12 19:09〜19:16)。2026-12-15 に追記 (「2026-12-15 追記」と書いた箇所。その実測値は 2026-12-15 02:52〜02:57 UTC ごろ、日本時間 12-15 11:52〜11:57 に取得)

## ひとことで

- 分散ストレージの Filecoin の通貨。データを預かる側 (ストレージ提供者) が担保として預け、報酬として受け取る。
- 値動きは BTC についていくが、BTC より荒い (日足の相関 0.58〜0.74、ベータ 0.85〜1.14、365 日のボラ 年率約 90%)。直近 365 日で -71%。
- 2026-10 中旬に、Protocol Labs と財団の 6 年がかりの解除が終わった。新しく出回る量は年 2% ほどに減った (計算は下)。国内の取引所に円の板は無い。
- **2026-12-15 追記:** BTC が下げる日は BTC 以上に下げ、上げる日はあまりついていかない (直近 90 日のベータは下げの日 1.19、上げの日 0.54)。直近 90 日で −54% (BTC −40%)。Hyperliquid と Bybit の先物は板がとても薄い (中値 ±1% で片側 5 万ドル前後)。上場廃止や監視の印は無い。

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

### チェーンの数字の取り直し (2026-12-15 追記)

取得は 2026-12-15 02:52〜02:57 UTC (日本時間 11:52〜11:57)。BTC は約 45,500 ドルで、12-03・12-04 の急落の 11 日後。BTC は直近 30 日で −28.7%、90 日で −39.5% (日足の終値、12-14 まで)。FIL は約 0.374 ドル。

Filfox `https://filfox.info/api/v1/overview` (ブロック高 6,633,225):

| 項目 | 12-12 | 12-15 |
|---|---|---|
| 流通量 | 約 9.30 億 FIL | 約 9.30 億 FIL |
| 発行済み (totalSupply) | 約 9.86 億 | 約 9.86 億 |
| 担保としてロック中 | 約 5,657 万 | 約 5,634 万 (3 日で約 23 万減) |
| 焼かれた累計 | 約 4,320 万 | 約 4,321 万 |
| 1 日に新しく採掘された量 | 約 5.10 万 | 約 5.06 万 (取得時の値段で約 1.9 万ドル) |
| 容量 (生 / 品質調整後) | 約 1.07 EiB / 約 10.3 EiB | 約 1.08 EiB / 約 10.35 EiB |
| 24 時間の生の容量の増減 | 約 6.5 PiB 減 | 約 8.1 PiB 増 |
| 活動中のストレージ提供者 | 416 | 414 |

- **新しく出る量は売買に比べて小さい。** 1 日の採掘 約 5.06 万 FIL (約 1.9 万ドル) は、Binance 現物の 24h の代金 (約 306 万ドル) の約 0.6%。採掘された分の 75% は 180 日かけて受け取る (上)。
- 担保のロック (流通の約 6%) が解けて売られる量は、今回も測っていない (**未確認**)。
- CoinGecko の流通は約 8.57 億 FIL、時価総額 約 3.2 億ドル、109 位 (二次情報)。12-12 と同じく Filfox (9.30 億) と数え方が違う。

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

### ほかの場と板の厚み (2026-12-15 追記)

取得は 2026-12-15 02:52〜02:57 UTC (火曜の昼、日本時間)。価格は約 0.374 ドル。ウォンは Upbit の KRW-USDT (1 USDT = 1,350 ウォン) でドルに直した。

| 場 | 24h の代金 | 建玉 | 中値から ±0.5% の指値 (買い / 売り) | ±1% (買い / 売り) | 気配の幅 |
|---|---|---|---|---|---|
| Binance 先物 FILUSDT | 約 5,100 万ドル | 約 2,340 万ドル (6,270 万 FIL) | 約 38 万 / 54 万ドル | 約 87 万 / 89 万ドル | 2.7bp |
| OKX 先物 FIL-USDT-SWAP | 約 2,580 万ドル | 約 710 万ドル | 約 21 万 / 27 万 | 約 41 万 / 42 万 | 2.7bp |
| OKX 現物 | 約 390 万ドル | — | 約 11 万 / 4.5 万 | 約 17 万 / 5.1 万 | 5.3bp |
| Bybit 先物 | 約 350 万ドル | 約 600 万ドル | 約 3.6 万 / 3.7 万 | 約 4.4 万 / 4.5 万 | 2.7bp |
| Binance 現物 | 約 310 万ドル | — | 約 20 万 / 15 万 | 約 26 万 / 19 万 | 5.4bp |
| Gate 先物 | 約 300 万ドル | (下の注) | 未取得 | 未取得 | — |
| Bybit 現物 | 約 74 万ドル | — | 約 2.9 万 / 2.7 万 | 約 4.4 万 / 3.2 万 | 2.7bp |
| Upbit KRW-FIL | 約 56 万ドル | — | 約 3.5 万 / 1.0 万 | 約 6.1 万 / 2.7 万 | 40bp |
| Coinbase FIL-USD | 約 51 万ドル | — | 約 7.8 万 / 3.7 万 | 約 12 万 / 6.0 万 | 8.0bp |
| Gate 現物 | 約 49 万ドル | — | 未取得 | 未取得 | — |
| Hyperliquid FIL perp | 約 39 万ドル | 約 200 万ドル (538 万 FIL) | 4.9 万 / 5.9 万 以上 (20 段で ±0.5% に届かない) | 同じ | 0.27bp |
| Kraken FILUSD | 約 34 万ドル | — | 約 7.1 万 / 3.2 万 | 約 12 万 / 7.6 万 | 8.0bp |
| Bithumb KRW-FIL | 約 19 万ドル | — | 未取得 | 未取得 | — |

- **24 時間の代金は 12-12 より多い。** Binance 先物は約 3,450 万 → 5,100 万ドル、Binance 現物は約 217 万 → 306 万ドル。12-12 の 24 時間は金曜〜土曜、今回は月曜〜火曜。建玉は Binance 約 2,460 万 → 2,340 万ドル、Hyperliquid 約 220 万 → 200 万ドルでやや減。
- **Binance 先物の次に厚いのは OKX 先物。** Bybit 先物は代金のわりに板が薄く、±1% で片側 4.5 万ドルほどしか無い (1 回の取得)。
- **Hyperliquid の板の 20 段は全部で片側 5〜6 万ドル。** 気配の幅は 0.27bp と狭いが、その奥が無い。12-12 (買い約 2.3 万 / 売り約 5.6 万ドル) と大きくは変わらない。
- **韓国。** Upbit (KRW・BTC・USDT 建て) と Bithumb (KRW 建て) にある。Upbit の値段は Binance 現物より約 +0.31%、Bithumb は約 −0.68% (USDT 建てに直して比べた 1 回の値)。
- 国内 5 社に円建ての組が無いことは、今回は確かめ直していない (12-12 の結果のまま)。
- Gate 先物の建玉は API から計算した値がほかの場と合う数え方か確かめていないので載せない (**未確認**)。
- 刻みと上限: Bybit 先物は最大 25 倍、OKX 先物は 1 枚 = 0.1 FIL・最小 1 枚・最大 50 倍、Hyperliquid は最大 5 倍。
- 出典 (公開 API): Binance `/api/v3/depth`・`/fapi/v1/depth`・`/openInterest`、OKX `/api/v5/market/books`・`/public/open-interest`・`/public/instruments`、Bybit `/v5/market/orderbook`・`/tickers`・`/instruments-info`、Hyperliquid `l2Book`・`metaAndAssetCtxs`、Coinbase `/products/FIL-USD/book?level=2`、Kraken `/0/public/Depth`、Gate `/api/v4/spot/tickers`・`/futures/usdt/tickers`、Upbit `/v1/ticker`・`/v1/orderbook`、Bithumb `/v1/ticker`

### 上場廃止・監視の印 (2026-12-15 追記)

- **Binance:** 銘柄のタグは `storage-zone` だけ。監視タグ (Monitoring Tag) も Seed タグも付いていない (`get-products`)。
- **Upbit:** `KRW-FIL`・`BTC-FIL`・`USDT-FIL` とも、注意 (caution) の 5 項目はすべて付いていない。**Bithumb** も警告なし (`NONE`)。
- **廃止のお知らせ:** Binance (廃止の分類の直近 50 件)・Bybit (直近 100 件)・OKX (1 ページ目) の題に FIL は出てこない (2026-06-09 以降の計 170 件)。Gate の先物の `in_delisting` は `false`。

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

### 取り直しと、上場からの長い目の値動き (2026-12-15 追記)

Binance 現物 FILUSDT の日足 (最初の足は 2020-10-15、終わりは 2026-12-14)。計算のやり方は上と同じ。「日中」は前日の終値から見たその日の安値・高値。

| 期間 | ボラ (年率) | BTC との相関 | ベータ | BTC が上げた日だけのベータ | BTC が下げた日だけのベータ | 期間の騰落 (BTC) |
|---|---|---|---|---|---|---|
| 直近 30 日 | 約 97% | 0.73 | 0.81 | 0.48 | 1.06 | −39.0% (−28.7%) |
| 直近 90 日 | 約 101% | 0.63 | 1.07 | 0.54 | 1.19 | −53.8% (−39.5%) |
| 直近 365 日 | 約 90% | 0.61 | 1.14 | 0.92 | 1.16 | −71.4% (−48.1%) |

- **下げにだけ強くついていく。** 直近 90 日は、BTC が下げた日のベータが 1.19、上げた日は 0.54。BTC が戻る日にはあまり戻らず、下げる日には BTC 以上に下げた。直近 30 日の騰落も BTC より 10 ポイント悪い。
- 直近 30 日のほかの銘柄との相関は DOGE 0.85、SOL 0.84、ETH 0.76 で、BTC (0.73) より高い。直近 365 日は SOL 0.68、DOGE 0.68、ETH 0.65。
- 日中の値幅 (高値 ÷ 安値 − 1) の平均は、直近 365 日で 7.8%、直近 90 日で 9.3%。
- **上場からの位置。** 終値の高値は 190.86 USDT (2021-03-31) で、今はそこから −99.8%。上場の日 (2020-10-15) の日中の高値 430 USDT は、上場直後の一時的な値。
- 年ごとの騰落率: 2020 年 (10-15 から) −61%、2021 年 +41%、2022 年 −91%、2023 年 +130%、2024 年 −28%、2025 年 −74%、2026 年 (12-14 まで) −71%。2025 年から 2 年続けて 7 割を超える下げ。
- 上場からの大きく動いた日 (終値どうし、かっこ内は BTC):

| 日付 (UTC) | FIL | BTC | メモ |
|---|---|---|---|
| 2025-11-07 | **+79.2%** (日中の高値 +109.9%) | +2.0% | AI・DePIN の話題、Grayscale の FIL の保有が過去最高、売りの清算の連鎖などが報じられた。決まった理由は無い ([Invezz](https://invezz.com/news/2025/11/07/filecoin-price-soars-as-depin-and-ai-hype-revive-investor-confidence/)、[BeInCrypto](https://beincrypto.com/grayscales-filecoin-fil-holdings-hit-record-high)。二次、検索結果の要約で確認) |
| 2021-02-09 | +59.5% | +0.1% | 理由は確かめていない |
| 2020-10-25 | +49.8% | −0.6% | 上場の 10 日後 |
| 2021-05-19 | −34.8% | −14.4% | 市場全体の急落 |
| 2020-10-16 | −29.1% | −1.6% | 上場の翌日 |
| 2022-12-16 | −27.3% (日中の安値 −41.7%) | −4.2% | 理由は確かめていない |
| 2025-10-10 | −26.7% (**日中の安値 −86.1%**) | −7.3% | 市場全体の急落 (上) |

- 2025-11-07 の急騰は、上の 2025-10-10 の急落の 4 週間後。その後 2026 年は −71%。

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

### 4 つの場の比較 (2026-12-15 追記)

実測は 2026-09-16〜2026-12-15 02:5x UTC の 90 日。年率は「期間の率の合計 ÷ 日数 × 365」。かっこ内はマイナスだった回の割合。

| 場 (間隔) | 直近 90 日 | 直近 30 日 | 直近 7 日 | 1 回の上下限 |
|---|---|---|---|---|
| Binance FILUSDT (8 時間) | +1.7% (35%) | −2.9% (60%) | −5.9% (90%) | ±2% |
| OKX FIL-USDT-SWAP (8 時間) | +2.3% (36%) | +0.2% (48%) | −2.7% (71%) | ±1% |
| Bybit FILUSDT (8 時間) | +0.1% (43%) | −2.4% (57%) | −3.7% (67%) | ±2% |
| Hyperliquid FIL (1 時間) | +2.8% (28%) | −11.0% (68%) | −9.2% (72%) | ([[Hyperliquid]]) |

- **売りが払う向きは Hyperliquid だけが深い。** 直近 30 日、ほかの 3 場は年率 −3〜+0% なのに、Hyperliquid は −11%。Hyperliquid は板が薄く (上)、売りの持ち高に偏りやすい場と見える (推測)。
- 直近 7 日は Binance で 90% の回がマイナス。率は小さい (年率 −6%)。
- 取得した瞬間の次の回の率 (`predictedFundings`): Bybit −0.038%/8 時間 (年率に直すと約 −41%)、Binance −0.0127%/8 時間、Hyperliquid −0.0005%/時。1 回の値なので、続くかは分からない。
- 出典: 上に加えて OKX `GET https://www.okx.com/api/v5/public/funding-rate-history`・`/public/funding-rate`、Bybit `/v5/market/instruments-info`、Hyperliquid `predictedFundings`

## bot で扱うときの注意

- **Hyperliquid は薄い。** 24 時間で約 70 万ドル、板の上位 20 段で片側 2〜6 万ドル。最大レバレッジも 5 倍。値段の基準と売買の中心は Binance 先物。
- **BTC で半分ほどしか消えない。** 相関 0.6 前後。BTC と逆に持っても FIL 固有の動きが残る。
- **刻みが値段に対して粗い。** Binance は現物も先物も 0.0001 USDT 刻みで、今の値段 (約 0.39) では 1 刻み約 2.6bp。値段がもっと下がると刻みの割合は大きくなる。
- **大きな外れ値。** 2025-10-10 には日中に前日比 -86% まで付いた。逆指値 (ストップ) が想定よりずっと下で約定しうる。
- **供給の出来事は終わった。** 大口の解除は 2026-10 で終わり、いまの新規の供給は採掘の報酬だけ (年約 2%)。担保のロック (流通の約 6%) が解けて売られる動きは測っていない (未確認)。
- **週末も薄くならない。** 代金も値動きも土日が平日並み。週末に止める前提の仕組みでは注意。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 5) 桁まで。今の値段では 0.00001 ドル刻み。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance と Bybit は 5 USDT 以上。

### 2026-12-15 追記

- **下げの日のベータが大きい。** 直近 90 日は BTC が下げた日に 1.19、上げた日に 0.54。BTC との逆の持ち高で値動きを消すつもりでも、上げの日と下げの日で効き方が違う。
- **厚いのは Binance 先物と OKX 先物だけ。** Bybit 先物と Hyperliquid は中値 ±1% で片側 5 万ドル前後。数万ドルの成行で 1% 動きうる。
- **Hyperliquid の funding が別の動きをする。** 直近 30 日は年率 −11% で、ほかの場 (−3〜0%) と離れている。
- **大きな上げも一日で来る。** 2025-11-07 は終値 +79%、日中 +110%。2025-10-10 の日中 −86% と合わせて、上にも下にも 1 日で大きく外れる。
- 上場廃止・監視の印は無い (上)。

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

### 2026-12-15 の追記の出典

二次情報 (2026-12-15 に確認、検索結果の要約で確認し本文は読んでいない):

- https://invezz.com/news/2025/11/07/filecoin-price-soars-as-depin-and-ai-hype-revive-investor-confidence/ 、https://beincrypto.com/grayscales-filecoin-fil-holdings-hit-record-high (2025-11-07 の急騰)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (流通量・時価総額・順位)

実測に使った公開 API (読み取りだけ、認証なし、2026-12-15 02:52〜02:57 UTC。スクリプトは `scripts/coin_pages_2026_12_15.py`):

- Binance: 現物の日足 (2020-10-15 から全部)・`/api/v3/depth`、先物 `/fapi/v1/ticker/24hr`・`/depth`・`/openInterest`・`/premiumIndex`・`/fundingRate`・`/fundingInfo`・`/exchangeInfo`、銘柄のタグ `https://www.binance.com/bapi/asset/v2/public/asset-service/product/get-products`、廃止のお知らせ `https://www.binance.com/bapi/composite/v1/public/cms/article/list/query` (`catalogId=161`)
- OKX `https://www.okx.com/api/v5/market/ticker`・`/market/books`・`/public/open-interest`・`/public/instruments`・`/public/funding-rate-history`・`/public/funding-rate`・`/support/announcements`
- Bybit `https://api.bybit.com/v5/market/tickers`・`/orderbook`・`/instruments-info`・`/funding/history`・`/v5/announcements/index`
- Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`、`predictedFundings`)
- Coinbase `https://api.exchange.coinbase.com/products/FIL-USD/stats`・`/book?level=2`、Kraken `https://api.kraken.com/0/public/Ticker`・`/Depth`、Gate `https://api.gateio.ws/api/v4/spot/tickers`・`/futures/usdt/tickers`・`/futures/usdt/contracts/FIL_USDT`
- Upbit `https://api.upbit.com/v1/ticker`・`/v1/orderbook`・`/v1/market/all?isDetails=true`、Bithumb `https://api.bithumb.com/v1/ticker`・`/v1/market/all?isDetails=true`
- Filfox `https://filfox.info/api/v1/overview`

## 検証

2026-12-15: 別の目で確認。書いた担当とは別のスクリプト (`scripts/coin_verify_2026_12_15.py`、2026-12-15 10:39 UTC ごろ取得) と公開 API・公式文書で測り直した。
- 合っていた: 直近 365 日のボラ約 90%・相関 0.61・ベータ 1.14・騰落 −71.4%、365 日の高値 1.689 (2026-01-05)・安値 0.3597 (2026-12-04)、上場からの終値の高値 190.86 (2021-03-31)、年ごとの騰落率 (2020 年は上場の日の終値 62.54 から)、大きく動いた日 (2025-11-07・2021-02-09・2020-10-25・2021-05-19・2020-10-16・2022-12-16・2025-10-10・2026-02-25・09-13・06-05・10-15・12-03・12-04) の騰落率と日中の値、Hyperliquid funding 30 日 年率約 −10.8%・90 日 約 +2.7%、Binance の上下限 ±2%、Binance の刻み (現物・先物とも 0.0001)、Hyperliquid の szDecimals 1・最大 5 倍、公式文書の上限 20 億・baseline 7.7 億・simple 3.3 億・予備 3 億・75% を 180 日・Protocol Labs と財団 6 年・SAFT 3 年、Filfox の流通 約 9.30 億・発行済み 約 9.87 億・担保 約 5,634 万・焼却 約 4,321 万・1 日の採掘 約 5.06 万、CoinGecko の流通 約 8.57 億、Upbit・Bithumb にあること、国内 5 社に無いこと。
- 直したところは無い。
- 確かめていない: 解除の終わった日 (10-14 か 10-15)、解除前後の発行量の報道、Onchain Cloud の支払い額、2025-11-07 の理由 (記事を開き直していない)。板・出来高の表 (1 回の取得)。

