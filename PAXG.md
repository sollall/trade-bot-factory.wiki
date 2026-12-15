# PAXG (Pax Gold)

確認日: 2026-12-10 (実測値はすべて 2026-12-09 21:51〜21:55 UTC ごろに取得。日本時間では 2026-12-10 06:51〜06:55)。2026-12-15 に追記 (「2026-12-15 追記」と書いた箇所。その実測値は 2026-12-14 22:17〜22:24 UTC ごろ、日本時間 12-15 07:17〜07:24 に取得)

## ひとことで

- 金 (ゴールド) を裏付けにしたトークン。1 枚が金 1 トロイオンスに当たる。値動きは暗号資産よりも金に近い。
- BTC との連動は弱い (日足の相関は直近 90 日で 0.20、30 日で 0.08)。ボラティリティは年率 23〜31% で、BTC の半分ほど。
- 金の本市場が閉まる週末は、出来高が平日の 4 割ほどに落ち、値動きも小さい。ただし週末に動いた分は月曜に戻るより、そのまま続くことが多かった ([[bot試作ログ]] の 2026-12-07)。
- **2026-12-15 追記:** 金の値段からのずれ・週末の動き・凍結の実例は [[トークン化商品の比較]] に実測がある (直近 30 日は金より約 0.4% 安い)。このページには、発行量 (Ethereum に約 43.2 万枚)、場ごとの厚さ、2025-10-10 に先物だけが一瞬 −23% まで飛んだ件を足した。

## 何のための通貨か

- 発行者は Paxos Trust Company, N.A.。1 枚が London Good Delivery 規格の金 1 トロイオンスを表し、金そのものは同社が保管する。[Paxos: PAX Gold](https://www.paxos.com/pax-gold)
- Paxos は米国の通貨監督庁 (OCC) の監督下にあると自社のページで説明している。保管料はかからない。小数 18 桁まで分けられる。[Paxos: PAX Gold](https://www.paxos.com/pax-gold)
- 「完全に引き換えられる (Fully redeemable)」とある。**2026-12-12 追記:** 金の現物への引き換えは 430 PAXG 以上 (延べ棒 1 本ぶん)、受け渡しは英国の保管庫のみ。ドルへの換金は 0.125〜0.5% で、2026-09-01 から直近 30 日の引き換え量に応じた段階制 ([Paxos: PAX Gold fees](https://support.paxos.com/articles/2899561282-pax-gold-fees)、[Paxos: PAXG overview](https://support.paxos.com/articles/5590384005-pax-gold-paxg-overview)。検索結果の要約での確認で、本文は通して読めていない)。XAUT との比較は [[XAUT]]、ほかの金トークンとは [[トークン化商品の比較]]。出ているチェーンは paxg.com で Ethereum・Solana・Base (同じサイトの別の節は Ethereum と Solana だけ。2026-12-12 確認)。
- 金の値段そのものではなく、トークンの値段。取引所での値段が金のスポット価格とどれだけずれるかは、このページでは測っていない (未確認)。 (2026-12-15 追記: [[トークン化商品の比較]] に実測がある)

### 発行量・ずれ・凍結 (2026-12-15 追記)

取得は 2026-12-14 22:17〜22:24 UTC (日本時間 12-15 07:17〜07:24)。PAXG は約 3,650 ドル。

- **発行量は Ethereum に 432,422.61 枚** (コントラクト `0x45804880De22913dAFE09f4980848ECE6EcbAf78` の `totalSupply`。公開の RPC で読んだ。アドレスは CoinGecko の掲載によるもので、Paxos のページでは照合していない)。金にして約 13.4 トン (1 トロイオンス = 31.1035 g で計算)、約 15.8 億ドル。
- CoinGecko (二次情報) の総量は 437,332.65 枚、時価総額は約 16.0 億ドル (47 位)。Ethereum の分との差 約 4,900 枚は Solana と Base の分と見る (推測。CoinGecko は Ethereum・Base・Solana の 3 つを載せている)。XAUT は約 82.7 万枚で、PAXG の約 2 倍 ([[XAUT]])。
- **コントラクトは発行者が止められる作り。** 取得時は止まっていない (`paused` が false)。アドレスごとの凍結は実際に使われている (2022-11 に FTX 関連の 11,184.38 枚、2026-10 末に 1,906.67 枚。[[トークン化商品の比較]] の「過去のずれと事故」)。
- **金の値段からのずれは測ってある。** 上で「未確認」とした点は、[[トークン化商品の比較]] の「本物の値段からのずれ」にある。要点だけ:
  - 市場が開いている時間の PAXG (Binance 現物) と金の指数の差は、1 年の平均で −0.02%。月ごとに水準が動き、直近 30 日は平均 −0.38% (金より安い)。
  - 週末はトークンが先に動き、月曜の金はだいたい同じ向きに開く。
  - PAXG ÷ XAUT は平均 +0.2%、金が荒れた時に 1〜2% 開く。
- 作る・戻すときの手数料と最小の量 (作るのは最小 0.03 枚、現物への引き換えは 430 枚以上など) も [[トークン化商品の比較]] の表にある。オンチェーンの送金にかかる手数料のいまの率は、今回もコントラクトから読めなかった (**未確認**)。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 先物 PAXGUSDT | 約 28,300 PAXG (約 1.06 億 USDT) | 0.01 USDT | 価格 0.01 / 数量 0.001 / 最小約定代金 5 USDT |
| Binance 現物 PAXGUSDT | 約 4,070 PAXG (約 1,530 万 USDT) | 0.01 USDT | 価格 0.01 / 数量 0.0001 / 最小約定代金 5 USDT |
| Hyperliquid PAXG perp | 約 1,690 PAXG (約 634 万 USD) | 0.1〜0.3 USD (約 0.3〜0.8bp、2 回の取得) | 価格は有効数字 5 桁・小数 3 桁まで (今の値段では 0.1) / 数量 0.001 PAXG / 最大レバレッジ 10 倍 |
| Coinbase 現物 PAXG-USD | 約 824 PAXG | 約 2 USD (約 5bp) | 価格 0.01 / 数量 0.00001 |

- 取得時の価格は約 3,810 ドル。
- Hyperliquid の PAXG perp の建玉は約 4,775 PAXG (約 1,820 万ドル)。板の上位 20 段の合計は買い 11〜13 万ドル、売り 10 万ドル前後 (2 回の取得)。BTC と比べるとずっと薄い。
- Binance 現物 PAXGUSDT の直近 30 日の平均は 1 日あたり約 1,510 万 USDT。直近 90 日では平日が平均 1,700 万、土日が 690 万 USDT で、**週末は約 6 割薄い** (BTC は約 3 割)。
- 国内の取引所での扱いは未確認。 (2026-12-15 追記: 調べた 5 社の公開 API に無い)DEX (Uniswap V3 型) のプールの様子は [[実測結果]] の金トークンの節にある。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`、Coinbase Exchange `https://api.exchange.coinbase.com/products/PAXG-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`l2Book`)

### ほかの場を足した表 (2026-12-15 追記)

取得は 2026-12-14 22:17〜22:24 UTC。価格は約 3,650 ドル。月曜の米国の取引時間のあと。

| 場 | 24h の代金 | 建玉 | 刻み・最小・そのほか |
|---|---|---|---|
| Binance 先物 PAXGUSDT | 約 5,510 万 USDT (約 15,000 枚) | 約 17,590 枚 (約 6,420 万ドル) | (上の表) |
| Binance 現物 PAXGUSDT | 約 1,450 万 USDT (約 3,950 枚) | — | (上の表) |
| Bybit 先物 PAXGUSDT | 約 372 万 USDT | 約 2,120 万ドル | 価格 0.01 / 数量 0.001 枚 / 最小 5 USDT / 最大 75 倍。4 時間ごと |
| Hyperliquid PAXG perp | 約 170 万ドル | 約 5,030 枚 (約 1,830 万ドル) | (上の表) |
| Kraken PAXG/USD | 約 345 枚 (約 126 万ドル) | — | 最良気配 3,646.13 / 3,646.45 (約 0.9bp) |
| OKX 現物 PAXG-USDT | 約 247 枚 (約 91 万 USDT) | — | 最良気配 3,650.0 / 3,650.3 |
| Coinbase PAXG-USD | 約 226 枚 (約 82 万ドル) | — | (上の表) |

- **無い場:** Bybit の現物、OKX の先物 (どちらも公開 API が「その銘柄は無い」と返す)。
- **建玉のわりに売買が少ない場がある。** Bybit は建玉 約 2,120 万ドルに対し 24h の代金は約 372 万ドル。Hyperliquid も建玉 約 1,830 万ドルに対し約 170 万ドル。持ったまま動かさない建玉が多い。
- **中値から ±0.1% の中にある指値の合計 (1 回の取得):** Binance 先物は買い 約 46 万 / 売り 約 19 万ドル、Binance 現物は 約 4.7 万 / 約 5.9 万ドル、Hyperliquid は 約 9.4 万 / 約 10.6 万ドル (API が返す片側 20 段の中での値)。現物の板は先物よりずっと薄い。
- **上で未確認だった国内の扱い:** 調べた 5 社 (bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade) の公開 API に PAXG は無い。
- 出典 (公開 API): Binance 先物 `/fapi/v1/ticker/24hr`・`/openInterest`・`/depth`、Bybit `/v5/market/tickers`・`/instruments-info`、OKX `/api/v5/market/ticker`、Kraken `/0/public/Ticker`、Coinbase `/products/PAXG-USD/stats`、Hyperliquid `metaAndAssetCtxs`・`l2Book`、国内 5 社の銘柄一覧

## 値動きの癖 (実測)

Binance 現物 PAXGUSDT の日足終値 (UTC 0 時区切り、2025-12-08〜2026-12-08) から計算。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 31% | 0 日 | 0.08 | 0.03 |
| 直近 90 日 | 約 23% | 0 日 | 0.20 | 0.08 |
| 直近 365 日 | 約 30% | 4 日 | 0.36 | 0.22 |

- 直近 365 日の高値は 5,650.86 USDT (2026-01-29)、安値は 3,425.17 USDT (2026-11-25)。期間の始めから終わりで -11%。
- 大きく動いた日: 2026-01-28 に +6.7%、翌 01-30 に -10.1% (BTC はどちらもほぼ横ばい)。2026-02-05 に -6.6% (BTC -14.0%)、02-06 に +5.2% (BTC +12.2%)。金としては荒い動きの日が年に数回ある。
- 365 日の相関 0.36 は、2026-02-05〜06 のように BTC と一緒に大きく動いた数日に引っぱられている (推測。日を除いた計算はしていない)。直近 90 日ではほぼ無関係。
- **週末:** 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は平日 1.09%、土日 0.39%。週末はほとんど動かない。
- **週末の離れは戻らない側。** 金曜の引けから離れた分に逆張りして月曜に手仕舞う試作は、コスト込みでマイナスだった。週末の動きはノイズより、月曜の金の寄り付きの先取りであることが多い。詳しくは [[bot試作ログ]] の「2026-12-07 PAXG の週末の離れに逆張り — 無い」。

### 長い目で見た値動きと、ひげの出た日 (2026-12-15 追記)

Binance 現物 PAXGUSDT の日足 (最初の足は 2020-08-28)。騰落率は終値どうし、「日中」は前日の終値から見たその日の安値・高値。

- 年ごとの騰落率は 2021 年 −5%、2022 年 −1%、2023 年 +11%、2024 年 +30%、2025 年 +65%、2026 年は 12-14 まで −16%。高値は 5,650.86 USDT (2026-01-29) で、いまはそこから −35%。
- **終値で 5% を超えて動いたのは、6 年余りで 5 日だけ** (下げ: 2026-01-30 に −10.1%、2026-02-05 に −6.6%、2025-10-21 に −6.1%。上げ: 2026-01-28 に +6.7%、2026-02-06 に +5.2%)。全部が 2025-10 以降。
- **終値は静かでも、日中にひげが出た日がある。**

| 日付 (UTC) | 何が起きたか | Binance 現物 (1 分足) | ほかの場 |
|---|---|---|---|
| 2024-04-13 (土) | イラン・イスラエルの週末 ([[トークン化商品の比較]]) | 20:48 に高値 3,295 (前日の終値から +39.9%)。終値は +4.1% | 報道の高値は 2,923 ドル (場は記事に無い)。場で高値が違う |
| 2025-10-10 (金) | 暗号資産全体の急落 (約 190 億ドルの清算、[[Hyperliquid]]) | 21:22 に安値 3,600 (**−10.0%**)。終値は −0.4% | Binance 先物は 21:20 に安値 3,087 (**−22.8%**)、3 分後に高値 4,352.72 (+8.8%)。Hyperliquid の perp の安値は 3,060.1 (**−23.6%**)。どちらも終値は −0.4〜−0.5% |
| 2026-01-30 (金) | 金・銀の急落 ([[トークン化商品の比較]]) | 終値 −10.1%、日中の安値 −13.2% | — |

- **2025-10-10 は、金は動いていないのに PAXG の先物だけが飛んだ。** その日の金は約 4,018 ドルで、PAXG の現物の終値もほぼ同じ ([[トークン化商品の比較]] の同じ日の行)。先物は数分のあいだ 3,087〜4,353 の幅で約定した。暗号資産の清算の連鎖が、同じ口座で持たれていた PAXG の先物にも及んだと見る (推測)。現物の板も薄いので 10% 下まで付いた。
- 先物のひげは Binance と Hyperliquid でほぼ同じ深さだった (−22.8% と −23.6%)。「場を変えれば避けられた」形ではない。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (2026-09-10 22:00〜2026-12-09 21:00 UTC。Hyperliquid は 2,160 回、Binance は 540 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | 0.00095% | 約 8.3% | 9% |
| | 直近 30 日 | 0.00065% | 約 5.7% | 21% |
| | 直近 7 日 | 0.00091% | 約 7.9% | 14% |
| Binance 先物 (4 時間ごと) | 直近 90 日 | 0.00312% | 約 6.8% | 12% |
| | 直近 30 日 | 0.00251% | 約 5.5% | 18% |
| | 直近 7 日 | 0.00188% | 約 4.1% | 33% |

- Hyperliquid は全体の 70% の時間が、ちょうど 0.00125%/時 (金利分だけ。年率約 11%)。90 日の最大は +0.0024%/時、最小は -0.0041%/時。BTC より振れ幅が小さい。
- 直近 30 日は最大でも 0.00125%/時で、上に振れた時間がない。
- Binance の PAXGUSDT は 4 時間ごとの受け払い。上下限は 1 回あたり ±2%。
- **金を買い持ちする費用として見ると高い。** 平常時は年率 6〜11% を払う。PAXG 現物には保管料がかからない (上の Paxos のページ) ので、長く持つなら perp より現物の方が安い (推測。現物側の売買手数料と滑りは比べていない)。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`

### Bybit を足した比較 (2026-12-15 追記)

実測 (2026-09-15〜2026-12-14 の 90 日、Bybit は 4 時間ごとで 540 回)。年率は「期間の率の合計 ÷ 日数 × 365」。

| 場 | 直近 90 日 (年率 / マイナスの割合) | 直近 30 日 | 直近 7 日 |
|---|---|---|---|
| Bybit 先物 (4 時間ごと) | +9.9% / 3% | +8.7% / 8% | +9.1% / 5% |

- Bybit は 3 つの場でいちばん高く、ほとんどの回が金利分 (1 回 0.005%) に張り付いている。90 日の最大は 0.005%/回、最小は −0.0053%/回。上下限は ±0.58%。
- どの場でも「買い持ちが年 6〜10% 払う」形は同じ。金の perp (Binance の XAUUSDT、Hyperliquid の xyz:GOLD など) との比較は [[トークン化商品の比較]] の「資金調達率」。
- 出典: Bybit `/v5/market/funding/history`・`/instruments-info`

## bot で扱うときの注意

- **週末は薄くて静か、でも動いた分は残りやすい。** 週末の出来高は平日の約 4 割。週末の離れを「戻る」前提で逆張りする試作はダメだった ([[bot試作ログ]])。
- **金の材料で動く。** BTC との相関が低いので、暗号資産の値動きで説明できない動きが来る。BTC と逆に持って値動きを消すことはできない。
- **Hyperliquid の板は薄い。** 上位 20 段で片側 10 万ドル前後。大きい注文は Binance 先物の方が通りやすい。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 3) 桁まで。1,000 ドル以上 1 万ドル未満では 0.1 ドル刻み。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最大レバレッジは 10 倍** (Hyperliquid、公開 API `meta` の値)。
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance は 5 USDT 以上。1 枚が約 3,800 ドルなので、数量の刻み (Hyperliquid 0.001、Binance 先物 0.001) は約 3.8 ドル分。
- **場ごとに funding の間隔が違う。** Hyperliquid は 1 時間、Binance は 4 時間。
- **金の値段とのずれは未確認。** トークンの値段が金のスポット価格からどれだけ離れるかは測っていない。 (2026-12-15 追記: その後 [[トークン化商品の比較]] で測った。要点は上の「発行量・ずれ・凍結」)

### 2026-12-15 追記

- **先物の逆指値は、金が動かなくても刺さることがある。** 2025-10-10 は、金がほぼ動かない日に PAXG の先物が数分で −23% まで付き、すぐ戻った。Binance でも Hyperliquid でも同じだった。PAXG の先物を「金の値動きしかしない」前提で、狭い損切りや高いレバレッジで持たない。
- **現物の板は先物より薄い。** ±0.1% の中の指値は、Binance 現物で片側 5〜6 万ドル。数万ドルの成行で値が動く。
- **金の値段の代わりに使うなら、ずれを別に読む。** いまは金より約 0.4% 安く、月ごとに水準が変わる ([[トークン化商品の比較]])。PAXG の値段をそのまま「金の値段」として他の商品と比べると、この分だけずれる。
- **入出金は Ethereum (ERC-20)。** Bitget と KuCoin の公開 API では PAXG のチェーンは ERC-20 だけ。出金の手数料は Bitget 0.000275 枚 (約 1.0 ドル)、KuCoin 0.0007 枚 (約 2.6 ドル)。入金は Bitget 12 承認、KuCoin 64 承認 (12 承認で先に反映)。Solana・Base の PAXG を受ける取引所があるかは確かめていない (**未確認**)。
- **発行者がアドレスを凍結できる。** 実例が 2 回ある (上)。取引所や DEX の相手側が凍結されると、自分の資金も動かせなくなることがある ([[ステーブルコインの比較]] の同じ注意)。
- **国内の取引所には無い** (調べた 5 社)。

## 出典

一次情報 (すべて 2026-12-10 に確認):

- https://www.paxos.com/pax-gold
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages3.py`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (PAXGUSDT と BTCUSDT の日足 366 本)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/fundingRate`、`/fundingInfo`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/PAXG-USD`、`/stats`、`/ticker`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`)

### 2026-12-15 の追記の出典

- 発行量: Ethereum の公開 RPC `https://ethereum-rpc.publicnode.com` で `totalSupply`・`paused`・`decimals` を読んだ (2026-12-14 22:21 UTC)。コントラクトのアドレスと対応チェーンは CoinGecko `https://api.coingecko.com/api/v3/coins/pax-gold` (二次情報)。
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (総量・時価総額。二次情報)
- 金の値段からのずれ、週末、手数料、凍結、2024-04-13・2026-01-30 の出来事は [[トークン化商品の比較]] (出典はあちら)。

実測に使った公開 API (読み取りだけ、認証なし、2026-12-14 22:17〜22:24 UTC。スクリプトは `scripts/` にまだ置いていない):

- Binance: 現物の日足 (2020-08-28 から全部)、2024-04-13 と 2025-10-10 の 1 分足 (現物・先物)、先物の `/fapi/v1/ticker/24hr`・`/openInterest`・`/depth`
- Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`candleSnapshot` の日足)
- Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`・`/funding/history`、OKX `https://www.okx.com/api/v5/market/ticker`、Kraken `https://api.kraken.com/0/public/Ticker`、Coinbase `https://api.exchange.coinbase.com/products/PAXG-USD/stats`
- 入出金: Bitget `https://api.bitget.com/api/v2/spot/public/coins`、KuCoin `https://api.kucoin.com/api/v3/currencies/PAXG`
- 国内 5 社 (bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade) の銘柄一覧

## 検証

2026-12-10 (別の担当が数字・日付・記述を出典と公開 API で照合。指摘のあった点は直した)
