# DOGE (Dogecoin)

確認日: 2026-12-10 (実測値はすべて 2026-12-09 21:51〜21:55 UTC ごろに取得。日本時間では 2026-12-10 06:51〜06:55)。2026-12-15 に追記 (「2026-12-15 追記」と書いた箇所。その実測値は 2026-12-14 22:17〜22:24 UTC ごろ、日本時間 12-15 07:17〜07:24 に取得)

## ひとことで

- 発行に終わりの無い、送金用の暗号資産。売買は先物が中心で、Binance では先物の代金が現物の約 8 倍。
- 値動きは BTC に強く連動し (日足の相関 0.80〜0.86、ベータ 1.0〜1.1)、BTC より荒い。直近 1 年で高値から約 7 割下げた。
- Hyperliquid の perp の funding は、直近 30 日は売り持ちが払う時間の方が長い (55%)。
- **2026-12-15 追記:** 発行済みは約 1,572 億 DOGE。1 日に約 1,400 万 DOGE (約 65 万ドル) が新しく出ていて、年に約 3.3% 増える計算。値段は SNS と著名人の話題で桁が変わるほど動いたことがある (2021-01-28 に 1 日で +392%、実測)。2025-10-10 の急落では日中に −62% まで付けた。

## 何のための通貨か

- 「オープンソースの P2P のデジタル通貨」と公式サイトは説明している。[dogecoin.com](https://dogecoin.com/)、[Dogepedia: What is Dogecoin](https://dogecoin.com/dogepedia/articles/what-is-dogecoin/)
- 発行量には 1 ブロック・1 日・1 年あたりの上限があるが、発行が止まる時期は無い。BTC の 2,100 万枚のような総量の上限は無い。[Dogepedia: Putting a cap on Dogecoin](https://dogecoin.com/dogepedia/faq/putting-a-cap-on-dogecoin/)
- 採掘の報酬は 1 ブロック 10,000 DOGE (公式サイトのトップの FAQ の文面。詳しいページは開いていない)。[dogecoin.com](https://dogecoin.com/)
- ブロックの間隔、1 年あたりの新規発行量、始まった年、最小単位は、このページでは一次情報で確かめていない (未確認)。

### 供給・採掘・手数料 (2026-12-15 追記)

取得は 2026-12-14 22:17〜22:24 UTC (日本時間 12-15 07:17〜07:24)。BTC は約 46,300 ドルで、12-03・12-04 の急落の 10 日後。上で未確認としていた項目の一部を埋めた。

- **発行済みは約 1,571.6 億 DOGE** (dogechain.info の `totalbc`。ブロック高は 6,498,706、BlockCypher)。CoinGecko の値 (約 1,571.6 億、時価総額 約 72.9 億ドル、13 位) と合う。
- **新規発行は 1 日 約 1,400 万 DOGE。** 直近 24 時間のブロックは 1,365 個で、間隔は平均 約 63 秒 (Blockchair)。1 ブロック 10,000 DOGE (上の公式サイト) なので、この 24 時間は約 1,365 万 DOGE、取得時の値段で約 63 万ドル。1 分に 1 ブロックなら年に約 52.6 億 DOGE で、いまの発行済みの約 3.3%。発行済みが増えるぶん、この割合は毎年少しずつ下がる。
  - 比べる数字: Binance 現物 DOGEUSDT の 24h の代金は約 2,530 万 USDT。新規発行はその 2〜3% に当たる。
- **採掘の方式は Scrypt のプルーフ・オブ・ワーク** ([Dogecoin Core の README](https://github.com/dogecoin/dogecoin/blob/master/README.md))。2014 年から Litecoin と同時に掘れる仕組み (マージマイニング) になっている (報道。[CoinDesk 2014-09-11](https://www.coindesk.com/dogecoin-celebrates-litecoin-merge-mining)、[litecoin.com](https://litecoin.com/news/how-litecoin-and-dogecoin-created-one-of-the-most-robust-pow-networks)。検索結果の要約で確認。始まった日は資料で 2014-07〜09 と食い違う)。
- **手数料。** Dogecoin Core の推奨は 1 キロバイトあたり 0.01 DOGE、これより小さい出力 (0.01 DOGE 未満) は弾かれる ([fee-recommendation.md](https://github.com/dogecoin/dogecoin/blob/master/doc/fee-recommendation.md)、1.14.6 向け)。直近 24 時間の実際の手数料は、中央値で約 0.098 DOGE (約 0.005 ドル)、平均で約 0.56 DOGE (約 0.026 ドル) だった (Blockchair)。
- ロックやアンロックの予定は無い (発行は採掘だけ)。大口の保有の偏りは調べていない (**未確認**)。始まった年と最小単位は引き続き **未確認**。
- 米国の現物 ETF は [[銘柄の特徴の比較]] の表 2。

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
- 国内の取引所での扱いは未確認。 (2026-12-15 追記: bitbank・GMO コイン・Coincheck・BitTrade にある。下の「ほかの場と国内」)
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`、Coinbase Exchange `https://api.exchange.coinbase.com/products/DOGE-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`l2Book`)

### ほかの場と国内 (2026-12-15 追記)

取得は 2026-12-14 22:17〜22:24 UTC。価格は約 0.0464 ドル。

| 場 | 24h の代金 | 建玉 | 刻み・最小・そのほか |
|---|---|---|---|
| Binance 先物 DOGEUSDT | 約 1.68 億 USDT (約 35.3 億 DOGE) | 約 20.9 億 DOGE (約 9,720 万ドル) | (上の表) |
| OKX 先物 DOGE-USDT-SWAP | 約 22.6 億 DOGE (約 1.05 億ドル) | 約 3,630 万ドル | 価格 0.00001 / 1 枚 = 1,000 DOGE、最小 0.01 枚 (10 DOGE) / 最大 50 倍 |
| Bybit 先物 DOGEUSDT | 約 4,630 万 USDT | 約 4,350 万ドル | 価格 0.00001 / 数量 1 DOGE / 最小 5 USDT / 最大 75 倍 |
| Binance 現物 DOGEUSDT | 約 2,530 万 USDT | — | (上の表) |
| Hyperliquid DOGE perp | 約 1,770 万ドル | 約 3.77 億 DOGE (約 1,750 万ドル) | (上の表) |
| OKX 現物 / Bybit 現物 | 約 1,070 万 / 約 280 万 USDT | — | Bybit 現物は価格 0.00001 / 数量 0.1 DOGE |
| Coinbase DOGE-USD | 約 5,930 万 DOGE (約 275 万ドル) | — | (上の表) |
| Kraken DOGE/USD | 約 3,120 万 DOGE (約 145 万ドル) | — | 最良気配 0.0463901 / 0.0463902 |
| bitbank DOGE/JPY | 約 2,230 万 DOGE (約 1.7 億円、約 103 万ドル) | — | 最良気配 7.520 / 7.521 円 (約 1.3bp) |
| GMO コイン (レバレッジ) DOGE_JPY | 約 2,100 万 DOGE (約 1.6 億円) | — | 最良気配 7.510 / 7.512 円 |

- **上で未確認だった国内の扱い:** bitbank・GMO コイン・Coincheck・BitTrade の公開 API に円建ての DOGE がある。bitFlyer には無い。bitbank と GMO コイン (レバレッジ) はどちらも 1 日 1.6〜1.7 億円ほど。円換算は ECB の参考レート 1 ドル = 161.87 円 (2026-12-14)。
- **Kraken は刻みが細かい。** Binance・Bybit・OKX の 0.00001 は約 2bp だが、Kraken は小数 7 桁まで気配が出ていた。
- **中値から ±0.1% の中にある指値の合計 (1 回の取得):** Binance 先物は買い 約 21 万 / 売り 約 24 万ドル、Binance 現物は 約 20 万 / 約 22 万ドル、Hyperliquid は 約 12 万 / 約 19 万ドル (API が返す片側 20 段の中での値)。刻みが粗い (1 刻み = 約 2bp) ので、±0.1% の中には 4〜5 段しか無い。
- 出典 (公開 API): Binance 先物 `/fapi/v1/ticker/24hr`・`/openInterest`・`/depth`、Bybit `/v5/market/tickers`・`/instruments-info`、OKX `/api/v5/market/ticker`・`/public/open-interest`・`/public/instruments`、Kraken `/0/public/Ticker`、bitbank `https://public.bitbank.cc/doge_jpy/ticker`、GMO コイン `/public/v1/ticker`・`/symbols`、bitFlyer `/v1/markets`、Coincheck `/api/rate/all`、BitTrade `/v1/common/symbols`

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

### 長い目で見た値動きと過去の出来事 (2026-12-15 追記)

Binance 現物 DOGEUSDT の日足 (最初の足は 2019-07-05)。騰落率は終値どうし、「日中」は前日の終値から見たその日の安値・高値。かっこ内は同じ日の BTC。

- **高値は 0.73995 USDT (2021-05-08)。いまはそこから −94%。** 年ごとの騰落率は 2020 年 +132%、2021 年 +3,545%、2022 年 −59%、2023 年 +27%、2024 年 +253%、2025 年 −63%、2026 年は 12-14 まで −60%。

| 日付 (UTC) | 出来事 | DOGE | 出典 |
|---|---|---|---|
| 2021-01-28〜30 | Reddit の掲示板 (SatoshiStreetBets) が GameStop 株の騒ぎをまねて買いを呼びかけた。Elon Musk 氏の投稿も話題になった | **+392.4% (+9.9%)**、+25.8% (日中の高値 +139.7%)、**−38.4%** (日中の安値 −51.6%) | [CoinDesk](https://www.coindesk.com/markets/2021/01/28/wallstreetbets-fever-hits-dogecoin-price-soars-142/)、[Bloomberg](https://www.bloomberg.com/news/articles/2021-01-28/dogecoin-surges-77-as-retail-fever-pitch-stretches-into-crypto) (二次。検索結果の要約で確認) |
| 2021-04-15〜17 | 理由は確かめていない | +50.2%、+100.4% (−2.9%)、−22.8% | 実測 |
| 2021-05-08・09 | Musk 氏が米国のテレビ番組 (Saturday Night Live) に出て、番組の中で DOGE を「hustle (いんちき)」と呼ぶ冗談に乗った。放送中に急落 | −7.6% (+2.7%)、−10.4% (−1.1%)。05-09 の日中の安値 −34.7% | [NBC News](https://www.nbcnews.com/news/us-news/dogecoin-plunges-nearly-30-percent-during-elon-musk-s-snl-n1266774)、[Al Jazeera](https://www.aljazeera.com/economy/2021/5/10/dogecoin-sees-value-slash-after-musk-calls-it-a-hustle) (二次。検索結果の要約で確認) |
| 2021-05-19 | 暗号資産全体の急落 | −30.7% (−14.4%)。日中の安値 −55.6% | [Decrypt](https://decrypt.co/344676/9-biggest-bitcoin-crashes-history) (二次) |
| 2022-10-29 | 理由は確かめていない | +45.2% (+1.1%)。日中の高値 +80.6% | 実測 |
| 2025-10-10 | 市場全体の急落 (約 190 億ドルの清算、[[Hyperliquid]]) | −22.1% (−7.3%)。**日中の安値 −61.8%** | 実測 (下) |
| 2026-12-04 | 市場全体の急落 | −16.6% (−13.9%)。日中の安値 −23.8% | 実測 |

- **高値 (2021-05-08) は番組の放送の直前。** 05-07 の終値から 2 日で −17%、11 日後の 05-19 にさらに −31%。話題が頂点に来たところが値段の頂点だった。
- **上げの大きい日の直後に、大きい下げが来ている。** 2021-01-28〜30 は +392% → +26% → −38%、2021-04-16〜17 は +100% → −23%。
- **2025-10-10 の下ひげ。** Binance 現物の 1 分足で、20:30 UTC の 0.23447 から 21:20 UTC に 0.095 まで付けた (前日の終値から −61.8%)。Binance 先物の安値は 0.08385 (−66.2%)、Hyperliquid の perp は 0.085065 (−65.8%)。BTC の安値は −16〜17%。終値は −22% まで戻った。
- 直近 1 年の相関 0.80 は、こういう話題が無かった期間の値。話題が出た日は BTC と関係なく動く (2021-01-28 の BTC は +9.9%、2022-10-29 は +1.1%)。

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

### Bybit を足した比較 (2026-12-15 追記)

実測 (2026-09-15〜2026-12-14 の 90 日、Bybit は 8 時間ごとで 270 回)。年率は「期間の率の合計 ÷ 日数 × 365」。

| 場 | 直近 90 日 (年率 / マイナスの割合) | 直近 30 日 | 直近 7 日 |
|---|---|---|---|
| Bybit 先物 (8 時間ごと) | +2.0% / 39% | +0.8% / 48% | +0.4% / 48% |

- Bybit は 3 つの期間とも平均がわずかにプラスで、Binance (上の表) に近い。Hyperliquid だけが直近 30 日・7 日でマイナス、という形は変わらない。90 日の最小は 1 回 −0.0141%。
- 上下限は Bybit ±0.58%、OKX ±0.75% (どちらも 8 時間ごとの 1 回あたり)。場どうしの差の比べ方は [[fundingの比較]]。
- 出典: Bybit `/v5/market/funding/history`・`/instruments-info`、OKX `/api/v5/public/funding-rate`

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

### 2026-12-15 追記

- **話題で動く銘柄。** 過去の大きな動きは、掲示板の呼びかけやテレビ番組のような、値段の数字からは読めないきっかけで起きた。1 日で数倍になった翌々日に −38% という並びもある。値動きの大きさから決めた注文の大きさや損切り幅は、こういう日には足りない。
- **急落のときの下ひげは BTC の約 4 倍。** 2025-10-10 は日中に −62% (BTC は −16%)。先物と Hyperliquid では −66% まで行った。
- **入出金は 1 分 1 ブロック。** Bitget は入金 6 承認・出金の手数料 4 DOGE、KuCoin は 36 承認 (12 承認で残高に出る)・手数料 約 6.6 DOGE (公開 API、2026-12-14)。場によって 6 分〜40 分ほどの差になる。Binance・Bybit・OKX の値は鍵が要るので見ていない。
- **送金の手数料は額に比べてごく小さい** (中央値で約 0.005 ドル)。ただし 0.01 DOGE 未満の出力は弾かれる (上の推奨)。
- **新規発行は毎日ある。** 1 日 約 1,400 万 DOGE (約 65 万ドル) が採掘者に出る。上の「総量の上限が無い」の量の目安になる。採掘者がどれだけ売るかは測っていない (**未確認**)。
- **国内でも円建てで売買できる** (bitbank・GMO コインなど)。板は 1 日 1.6〜1.7 億円ほどで、海外の先物の 100 分の 1 以下。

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

### 2026-12-15 の追記の出典

一次情報 (2026-12-15 に確認):

- https://github.com/dogecoin/dogecoin/blob/master/README.md (Scrypt のプルーフ・オブ・ワーク)
- https://github.com/dogecoin/dogecoin/blob/master/doc/fee-recommendation.md (推奨の手数料 0.01 DOGE/kB、ダストの下限)
- チェーンの値: dogechain.info `https://dogechain.info/chain/Dogecoin/q/totalbc` (発行済み)、BlockCypher `https://api.blockcypher.com/v1/doge/main` (ブロック高)、Blockchair `https://api.blockchair.com/dogecoin/stats` (24 時間のブロック数・手数料。同じ API の発行済みの欄は dogechain.info・CoinGecko と合わなかったので使っていない)

二次情報 (2026-12-15 に確認。Decrypt 以外は検索結果の要約で確認し、本文は読んでいない):

- https://www.coindesk.com/markets/2021/01/28/wallstreetbets-fever-hits-dogecoin-price-soars-142/ 、https://www.bloomberg.com/news/articles/2021-01-28/dogecoin-surges-77-as-retail-fever-pitch-stretches-into-crypto (2021-01-28)
- https://www.nbcnews.com/news/us-news/dogecoin-plunges-nearly-30-percent-during-elon-musk-s-snl-n1266774 、https://www.aljazeera.com/economy/2021/5/10/dogecoin-sees-value-slash-after-musk-calls-it-a-hustle (2021-05-08 の番組)
- https://www.coindesk.com/dogecoin-celebrates-litecoin-merge-mining 、https://litecoin.com/news/how-litecoin-and-dogecoin-created-one-of-the-most-robust-pow-networks (Litecoin とのマージマイニング)
- https://decrypt.co/344676/9-biggest-bitcoin-crashes-history (2021-05-19 のきっかけ)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (発行済み・時価総額)

実測に使った公開 API (読み取りだけ、認証なし、2026-12-14 22:17〜22:24 UTC。スクリプトは `scripts/` にまだ置いていない):

- Binance: 現物の日足 (2019-07-05 から全部) と 2025-10-10 の 1 分足、先物の `/fapi/v1/ticker/24hr`・`/openInterest`・`/depth`・`/klines`
- Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`・`/funding/history`、OKX `https://www.okx.com/api/v5/market/ticker`・`/public/open-interest`・`/public/instruments`・`/public/funding-rate`、Kraken `https://api.kraken.com/0/public/Ticker`
- Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`candleSnapshot` の日足)
- 入出金: Bitget `https://api.bitget.com/api/v2/spot/public/coins`、KuCoin `https://api.kucoin.com/api/v3/currencies/DOGE`
- 国内: bitbank・GMO コインの ticker、bitFlyer・Coincheck・BitTrade の銘柄一覧。為替 `https://api.frankfurter.app/latest`

## 検証

2026-12-10 (別の担当が数字・日付・記述を出典と公開 API で照合。指摘のあった点は直した)
