# ZEC (Zcash)

確認日: 2026-12-12 (実測値はすべて 2026-12-12 10:09〜10:13 UTC ごろに取得。日本時間では 2026-12-12 19:09〜19:13)

## ひとことで

- 送り手・受け手・金額を隠して送れる (シールド) プライバシー通貨。PoW、上限 2,100 万 ZEC。2026-11-05 の更新 (NU7) でブロックが 75 秒から 25 秒になったが、半減期の時期は変えていない (次は 2028-11 下旬ごろ)。
- 2025〜26 年に大きく動いた。2025-09 の約 40 ドルから 2025-11 に 750 ドル、2026-02 に 185 ドルまで下げ、2026-09 に 1,698 ドル、いまは約 740 ドル。直近 365 日のボラは年率約 129% で、主な通貨で最も荒い部類。
- BTC との連動は低い (直近 90 日の相関 0.22)。12 月初めの急落では BTC と逆に上げた日がある。一方、プライバシー通貨なので国や取引所ごとの上場廃止・制限の歴史があり、国内には円の板が無い。

## 何のための通貨か

- **秘匿して送れる通貨。** 透明な (Bitcoin のように中身が見える) アドレスと、シールドされた「プール」の両方がある。使う人が選ぶ。
- **シールドの割合** (二次情報。Blockworks Advisory の 2026 年 7〜9 月の報告書):
  - 2026-09 末のシールドされた ZEC は約 494 万 (供給の 29.1%)。3 か月前は 442 万 (26.3%)。
  - プールの内訳: 新しい Ironwood が 406 万、古い Orchard が 37.9 万、Sapling が 47.9 万、Sprout が約 2.2 万。
  - 7〜9 月の取引 (採掘の報酬の取引を除く) のうち、シールドのプールを使ったものが 52.7% (4〜6 月は 27.4%)。
  - 数え方で数字が変わる (追跡サイトどうしで 441 万と 512 万の差がある、という指摘もある。二次情報)。
- **2026 年の大きな更新と不具合:**

| 日 (UTC) | 出来事 | ZEC (Binance 現物の日足) | BTC |
|---|---|---|---|
| 2026-06-04〜05 | Orchard プールに、ZEC を無限に偽造できる不具合が見つかったと公表 (2022-05 からあり、06-01 に緊急の修正。悪用の証拠は見つかっていない) ([The Block](https://www.theblock.co/news/ecosystems/2026-06-04-zcash-vulnerability-zec-drops-403698)、二次情報) | 06-04 -26.0%、06-05 -15.2% (日中の安値は前日比 -45.6%) | -0.4%、-4.4% |
| 2026-07-28 | Ironwood (NU6.3) を有効化 (ブロック 3,428,143)。Orchard の代わりのプールで、偽造できないことを機械で証明したとしている。Orchard は引き出し専用に (Blockworks、二次情報) | 未取得 | |
| 2026-08-25 | Grayscale の ZCSH (米国初の ZEC の現物 ETP) の取引開始。約 38.7 万 ZEC で始まり、9 月末までに約 2.63 億ドルの純流入 (Blockworks、二次情報) | -7.6% | -0.6% |
| 2026-11-05 | NU7 を有効化 (ブロック 3,543,405)。ブロックを 75 秒 → 25 秒、1 ブロックの報酬も 3 分の 1 にして発行の速さは同じ。手数料の 60% を取り置き、2031 年ごろ (ブロック 8,939,664〜) から報酬として戻す。Sprout の古い形の取引を止め、Sprout に残っていた約 12,224 ZEC は使えなくなった ([The Block](https://www.theblock.co/news/markets/2026-11-06-zcashs-nu7-goes-live-435807)、二次情報) | -1.2% | -5.5% |

- **ブロックの速さの実測。** 直近 24 時間のブロックは 3,446 個で、1 ブロック平均 25.1 秒 (Blockchair、2026-12-12 10:10 UTC)。
- **起動の高さと間隔の一次情報 (2026-12-15 検証で追加)。** Zcash のノード Zebra のソースで、メインネットの NU6.3 (Ironwood) は 3,428,143、NU7 は 3,543,405、NU7 からのブロック間隔の目標は 25 秒 (それまで 75 秒)。最初の半減は 1,046,400 (Canopy と同じ高さ)。[Zebra constants.rs](https://github.com/ZcashFoundation/zebra/blob/main/zebra-chain/src/parameters/constants.rs)、[network_upgrade.rs](https://github.com/ZcashFoundation/zebra/blob/main/zebra-chain/src/parameters/network_upgrade.rs)、確認日 2026-12-15。Blockchair の 2026-12-15 の 24 時間のブロックは 3,471 個 (平均 24.9 秒)。
- **半減期。** NU7 で残りのブロック数を 3 倍にしたので、次の半減期は 3,543,405 + (4,406,400 − 3,543,405) × 3 = **ブロック 6,132,390**。いまの高さ 3,668,710 から 25 秒ごとに進むとすると **2028-11-24 ごろ** (自分で計算。同じ数字を出している二次情報もある)。
- **供給。** 流通は約 1,709 万 ZEC (上限の約 81%)、時価総額は約 127 億ドル (CoinGecko、2026-12-12。二次情報)。報酬の 12% は保有者の投票で使い道を決める開発資金に入る (Blockworks、二次情報)。

**上場廃止・制限の経緯 (国・取引所ごと)**

| 時期 | 国・場 | 中身 | 出どころ |
|---|---|---|---|
| 2018-06-18 | 日本 (Coincheck) | XMR・DASH・REP と一緒に ZEC の扱いをやめた。金融庁の意向と報じられた | 二次情報 ([Cointelegraph](https://cointelegraph.com/news/hacked-crypto-exchange-coincheck-confirms-removal-of-four-anonymity-focused-altcoins)) |
| 2019-09-30 | 韓国 (Upbit) | XMR・DASH などと一緒に ZEC を廃止。資金洗浄の対策 (FATF の基準) を理由に | 二次情報 ([Cointelegraph](https://cointelegraph.com/news/upbit-exchange-delists-privacy-coins-due-to-money-laundering-concerns)) |
| 2024-01-05 | OKX | XMR・DASH などと一緒に ZEC の現物の組を廃止 (発表は 2023-12-29。発表の日 12-29 の ZEC は -10.2%、BTC -1.2%。廃止の日 2024-01-05 は -2.6%。2026-12-15 検証で日付を書き分けた) | 二次情報 ([The Block](https://www.theblock.co/news/markets/2023-12-29-okx-privacy-coins-delisting-269613)) |
| 2026-01-12 | ドバイ (DIFC の DFSA) | 認可を受けた場での上場・売買の仲介・広告などを禁止。持つこと自体は違法ではない | 二次情報 ([The Defiant](https://thedefiant.io/news/regulation/dubai-bans-privacy-tokens-on-regulated-exchanges)) |
| 2027-07-01 (予定) | EU | 新しい資金洗浄対策の規則 (AMLR) で、規制を受ける取引所が匿名性を高めた通貨を扱えなくなる。任意のシールドの ZEC が入るかは、細かい基準がまだ決まっていない | 二次情報 ([Cointelegraph](https://cointelegraph.com/features/what-dubai-s-ban-on-monero-and-zcash-signals-for-regulated-crypto)) |

- いま (2026-12-12) の公開 API では、OKX の現物 ZEC-USDT と Bybit の perp・Binance の現物と先物は動いている。**Bybit の現物には ZECUSDT が無い** ("Not supported symbols")。OKX が 2024 年に廃止したあと、いつ戻したかは未確認。
- 国内: 調べた 5 社 (bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade) の公開 API に、円建ての板は無い。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 先物 ZECUSDT | 約 149 万 ZEC (約 10.7 億 USDT) | 0.01 USDT (約 0.13bp) | 価格 0.01 / 数量 0.001 / 最小約定代金 5 USDT |
| Bybit 先物 ZECUSDT | 約 29.8 万 ZEC (約 2.13 億 USDT) | 0.01 USDT | 価格 0.01 / 数量 0.01 / 最小約定代金 5 USDT |
| Hyperliquid ZEC perp | 約 22.1 万 ZEC (約 1.57 億 USD) | 0.01 USD (約 0.13bp) | 価格は有効数字 5 桁・小数 4 桁まで (今の値段では 0.01) / 数量 0.01 ZEC / 最大レバレッジ 10 倍 |
| Binance 現物 ZECUSDT | 約 18.5 万 ZEC (約 1.32 億 USDT) | 0.01 USDT (約 0.13bp) | 価格 0.01 / 数量 0.001 / 最小約定代金 5 USDT |
| Coinbase 現物 ZEC-USD | 約 15.7 万 ZEC (約 1.17 億 USD) | 0.20 USD (約 2.7bp) | 価格 0.01 / 数量 0.00000001 |
| OKX 現物 ZEC-USDT | 約 4,650 万 USDT | 0.13 USDT (1 回の取得) | 未取得 |
| Hyperliquid 現物 UZEC/USDC | 約 297 万 USDC | 未取得 | 未確認 |

- 取得時の価格は約 744 ドル。
- **アルトの中では売買が多い。** Binance 先物の代金は ADA の約 19 倍、LTC の約 8 倍。Binance では先物の代金が現物の約 8.1 倍。
- 建玉: Binance 先物は約 3.55 億ドル ([[銘柄の特徴の比較]])、Bybit 先物は約 1.05 億ドル、Hyperliquid は約 24.6 万 ZEC (約 1.83 億ドル)。Hyperliquid の板の上位 20 段は買い約 7.2 万、売り約 1.8 万ドル (1 回の取得) で、出来高の割に薄い。
- Binance 現物 ZECUSDT の直近 30 日の平均は 1 日あたり約 1.86 億 USDT。直近 90 日では平日が平均 2.42 億、土日が 1.71 億 USDT で、週末は約 29% 薄い。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`、Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`、OKX `https://www.okx.com/api/v5/market/ticker`、Coinbase Exchange `https://api.exchange.coinbase.com/products/ZEC-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`spotMetaAndAssetCtxs`・`l2Book`)

## 値動きの癖 (実測)

Binance 現物 ZECUSDT の日足終値 (UTC 0 時区切り、2025-12-11〜2026-12-11 の 366 本) から計算。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 142% | 13 日 | 0.05 | 0.09 |
| 直近 90 日 | 約 124% | 38 日 | 0.22 | 0.47 |
| 直近 365 日 | 約 129% | 138 日 | 0.48 | 1.29 |

- 直近 30 日は 2026-12 初めの急落を含む。BTC が -10.3% の 12-03 に ZEC は **+22.6%**、BTC が -13.9% の 12-04 に ZEC は -3.2%。30 日の相関がほぼゼロなのはこのため。12-03 の上げの理由は確かめられていない (ETF への流入が続いたとする報道はある。二次情報)。
- **1 年で 5% 超の日が 138 日** (2〜3 日に 1 日)。
- 直近 365 日の高値は 1,698 USDT (2026-09-26)、安値は 184.57 USDT (2026-02-06)。期間の始めから終わりで +59.1%、高値からは -58% (2026-12-11 の終値 717.36)。
- 大きく動いた日: 2026-08-21 に +29.1% (BTC +7.3%)、2026-04-07 に +27.5% (BTC +4.5%)、2026-06-04 に -26.0% (BTC -0.4%。不具合の公表)、2026-02-05 に -18.6% (BTC -14.0%)。
- 2025-10-10 の市場全体の急落では、BTC -7.3% の日に ZEC は終値で +6.0% (日中の安値は前日比 -30.6%)。

**2025〜26 年の値動き** (Binance 現物の月足、UTC の月区切り):

| 月 | 始値 | 高値 | 安値 | 終値 |
|---|---|---|---|---|
| 2025-09 | 40.4 | 77.7 | 38.7 | 74.3 |
| 2025-10 | 74.3 | 414.2 | 74.2 | 404.5 |
| 2025-11 | 404.6 | 750.0 | 367.2 | 427.9 |
| 2026-02 | 303.1 | 333.1 | 184.6 | 220.3 |
| 2026-05 | 350.6 | 690.0 | 342.6 | 569.0 |
| 2026-06 | 569.0 | 644.5 | 250.1 | 399.5 |
| 2026-09 | 848.1 | 1,698.0 | 788.2 | 1,438.4 |
| 2026-11 | 1,251.5 | 1,388.0 | 662.6 | 844.4 |
| 2026-12 (12 日まで) | 844.5 | 984.2 | 683.1 | 744.6 |

- 2025-09〜11 の 3 か月で始値の約 18 倍まで上げ、2026-02 までに高値から 75% 下げ、2026-09 に高値を更新した。半年で数倍・数分の 1 の動きが続いている。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 5.84%、土日 3.42%。土日は平日の 6 割しか動かない (LTC と並んで 28 銘柄で最も小さい。[[銘柄の特徴の比較]])。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (Hyperliquid は 1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (Hyperliquid は 2026-09-13 11:00〜2026-12-12 10:00 UTC の 2,160 回、Binance は 2026-09-13 16:00〜2026-12-12 08:00 UTC の 270 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | 0.00126% | 約 11.0% | 4% |
| | 直近 30 日 | 0.00104% | 約 9.1% | 8% |
| | 直近 7 日 | 0.00080% | 約 7.0% | 17% |
| Binance 先物 (8 時間ごと) | 直近 90 日 | 0.0053% | 約 5.8% | 13% |
| | 直近 30 日 | 0.0053% | 約 5.8% | 10% |
| | 直近 7 日 | 0.0049% | 約 5.3% | 10% |

- **買いが払う側で安定している。** 直近 30 日 (12 月初めの急落を含む) でもほとんど変わらない。
- Hyperliquid は全体の 83% の時間が、ちょうど 0.00125%/時 (金利分だけ。年率約 11%)。90 日の最大は +0.0168%/時、最小は -0.0029%/時。
- Bybit 先物 (8 時間ごと) は直近 90 日 +8.6%/年 (マイナスの回 7%)、直近 30 日 +7.9%、直近 7 日 +4.0%。
- Binance の上下限は 1 回あたり ±2% (`fundingInfo`)。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`、Bybit `GET https://api.bybit.com/v5/market/funding/history`

## bot で扱うときの注意

- **上場廃止・制限のリスクがある。** プライバシー通貨なので、規制の変化で取引所が扱いをやめることがある (上の表)。EU では 2027-07 に向けて規制が入る予定。廃止の発表の日は大きく下げた (OKX の発表の日 -10.2%)。廃止のときの値動きは [[エッジ調査]] の上場廃止の調査も参照。
- **場が限られる。** 国内に円の板が無い。Bybit の現物にも無い。
- **荒い。** 1 年で 5% 超の日が 138 日、1 日 ±25% 前後の日も何度もある。BTC 用の損切り幅をそのまま使わない。
- **BTC で隠せない。期間で連動が大きく変わる。** 相関は 30 日 0.05、365 日 0.48。ベータは 90 日 0.47、365 日 1.29。BTC で打ち消す量を決めても、すぐに合わなくなる。
- **チェーンの不具合が値段に直結する。** 2026-06 は公表から 2 日で日中 -45%。秘匿のプールの不具合は「偽造されたかどうか」がすぐには分からないので、売りが強く出やすい (推測)。
- **ブロックの間隔が変わった。** NU7 から 25 秒。入金の確定の待ち回数をブロック数で決めている場合、時間に直すと 3 分の 1 になる。
- **Hyperliquid の板は出来高の割に薄い。** 上位 20 段で片側 2〜7 万ドル (1 回の取得)。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 4) 桁まで。100 ドル以上 1,000 ドル未満では 0.01 ドル刻み、1,000 ドルを超えると 0.1 ドル刻み。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance と Bybit は 5 USDT 以上。

## 出典

一次情報 (すべて 2026-12-12 に確認):

- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size
- Zcash の公式の文書 (ZIP やリリースの告知) は今回読めていない。更新の中身は下の二次情報による。

二次情報 (2026-12-12 に確認):

- https://blockworks.com/api/investor-report/zcash-token-holder-report-q3-2026/pdf (Blockworks Advisory。シールドの割合・プールの内訳・Ironwood・ZCSH・開発資金)
- https://www.theblock.co/news/markets/2026-11-06-zcashs-nu7-goes-live-435807 (NU7)
- https://www.theblock.co/news/ecosystems/2026-06-04-zcash-vulnerability-zec-drops-403698 (Orchard の不具合)
- https://cointelegraph.com/news/hacked-crypto-exchange-coincheck-confirms-removal-of-four-anonymity-focused-altcoins (Coincheck)
- https://cointelegraph.com/news/upbit-exchange-delists-privacy-coins-due-to-money-laundering-concerns (Upbit)
- https://www.theblock.co/news/markets/2023-12-29-okx-privacy-coins-delisting-269613 (OKX)
- https://thedefiant.io/news/regulation/dubai-bans-privacy-tokens-on-regulated-exchanges (ドバイ)
- https://cointelegraph.com/features/what-dubai-s-ban-on-monero-and-zcash-signals-for-regulated-crypto (ドバイと EU)
- https://coinedition.com/zcash-price-prediction-for-december-2026-can-four-straight-days-of-etf-inflows-carry-zec-past-1000/ (12 月初めの値動き)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (流通量・上限・時価総額)

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages5.py`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (ZECUSDT と BTCUSDT の日足 366 本、月足、出来事の日の日足)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/fundingRate`、`/fundingInfo`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`spotMetaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Bybit: `https://api.bybit.com/v5/market/tickers`、`/instruments-info`、`/funding/history`
- OKX: `https://www.okx.com/api/v5/market/ticker`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/ZEC-USD`、`/stats`、`/ticker`
- Blockchair: `https://api.blockchair.com/zcash/stats` (ブロック高と 24 時間のブロック数)
- 国内: bitFlyer `https://api.bitflyer.com/v1/markets`、bitbank `https://api.bitbank.cc/v1/spot/pairs`、GMO コイン `https://api.coin.z.com/public/v1/symbols`、Coincheck `https://coincheck.com/api/exchange_status`、BitTrade `https://api-cloud.bittrade.co.jp/v1/common/symbols`

## 検証

2026-12-15: 別の目で確認。書いた担当とは別のスクリプト (`scripts/coin_verify_2026_12_15.py`、2026-12-15 10:39 UTC ごろ取得) と公開 API で測り直した。
- 合っていた: 直近 365 日のボラ約 131%・相関 0.48・ベータ 1.30、365 日の高値 1,698 (2026-09-26)・安値 184.57 (2026-02-06)・騰落 +59.1% (2025-12-11〜2026-12-11)、月足の表 (2025-09〜2026-12)、大きく動いた日 (08-21・04-07・06-04・06-05・02-05・2025-10-10・12-03・12-04・08-25・11-05) の騰落率と日中の値、OKX の発表の日 2023-12-29 の −10.2%、Hyperliquid funding 90 日 年率約 10.9%・0.00125% ちょうどの時間 82%、Binance 90 日 約 6.0%、Binance の上下限 ±2%、Hyperliquid の szDecimals 2・最大 10 倍、CoinGecko の流通 約 1,710 万・上限 2,100 万、NU6.3・NU7 の起動の高さと 25 秒・半減期の計算 (ブロック 6,132,390、2028-11-24 ごろ。2026-12-15 の高さ 3,679,166 から計算しても同じ日)、Bybit の現物に ZECUSDT が無いこと・OKX の現物 ZEC-USDT があること、国内 5 社・Upbit・Bithumb に ZEC が無いこと。
- 直した: OKX の廃止の行で「この日の −10.2%」がどの日か分かりにくかったので、発表の日 (2023-12-29、−10.2%) と廃止の日 (2024-01-05、−2.6%) を書き分けた。NU6.3・NU7 の高さと半減の高さに一次情報 (Zebra のソース) を足した。
- 確かめていない: シールドの割合とプールの内訳 (Blockworks の報告書)、Orchard の不具合の中身、ZCSH の流入、各国の上場廃止・規制の経緯 (記事を開き直していない)。板・出来高の表 (1 回の取得)。

