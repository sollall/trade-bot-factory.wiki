# PAXG (Pax Gold)

確認日: 2026-12-10 (実測値はすべて 2026-12-09 21:51〜21:55 UTC ごろに取得。日本時間では 2026-12-10 06:51〜06:55)

## ひとことで

- 金 (ゴールド) を裏付けにしたトークン。1 枚が金 1 トロイオンスに当たる。値動きは暗号資産よりも金に近い。
- BTC との連動は弱い (日足の相関は直近 90 日で 0.20、30 日で 0.08)。ボラティリティは年率 23〜31% で、BTC の半分ほど。
- 金の本市場が閉まる週末は、出来高が平日の 4 割ほどに落ち、値動きも小さい。ただし週末に動いた分は月曜に戻るより、そのまま続くことが多かった ([[bot試作ログ]] の 2026-12-07)。

## 何のための通貨か

- 発行者は Paxos Trust Company, N.A.。1 枚が London Good Delivery 規格の金 1 トロイオンスを表し、金そのものは同社が保管する。[Paxos: PAX Gold](https://www.paxos.com/pax-gold)
- Paxos は米国の通貨監督庁 (OCC) の監督下にあると自社のページで説明している。保管料はかからない。小数 18 桁まで分けられる。[Paxos: PAX Gold](https://www.paxos.com/pax-gold)
- 「完全に引き換えられる (Fully redeemable)」とある。**2026-12-12 追記:** 金の現物への引き換えは 430 PAXG 以上 (延べ棒 1 本ぶん)、受け渡しは英国の保管庫のみ。ドルへの換金は 0.125〜0.5% で、2026-09-01 から直近 30 日の引き換え量に応じた段階制 ([Paxos: PAX Gold fees](https://support.paxos.com/articles/2899561282-pax-gold-fees)、[Paxos: PAXG overview](https://support.paxos.com/articles/5590384005-pax-gold-paxg-overview)。検索結果の要約での確認で、本文は通して読めていない)。XAUT との比較は [[XAUT]]、ほかの金トークンとは [[トークン化商品の比較]]。出ているチェーンは paxg.com で Ethereum・Solana・Base (同じサイトの別の節は Ethereum と Solana だけ。2026-12-12 確認)。
- 金の値段そのものではなく、トークンの値段。取引所での値段が金のスポット価格とどれだけずれるかは、このページでは測っていない (未確認)。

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
- 国内の取引所での扱いは未確認。DEX (Uniswap V3 型) のプールの様子は [[実測結果]] の金トークンの節にある。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`、Coinbase Exchange `https://api.exchange.coinbase.com/products/PAXG-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`l2Book`)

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

## bot で扱うときの注意

- **週末は薄くて静か、でも動いた分は残りやすい。** 週末の出来高は平日の約 4 割。週末の離れを「戻る」前提で逆張りする試作はダメだった ([[bot試作ログ]])。
- **金の材料で動く。** BTC との相関が低いので、暗号資産の値動きで説明できない動きが来る。BTC と逆に持って値動きを消すことはできない。
- **Hyperliquid の板は薄い。** 上位 20 段で片側 10 万ドル前後。大きい注文は Binance 先物の方が通りやすい。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 3) 桁まで。1,000 ドル以上 1 万ドル未満では 0.1 ドル刻み。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最大レバレッジは 10 倍** (Hyperliquid、公開 API `meta` の値)。
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance は 5 USDT 以上。1 枚が約 3,800 ドルなので、数量の刻み (Hyperliquid 0.001、Binance 先物 0.001) は約 3.8 ドル分。
- **場ごとに funding の間隔が違う。** Hyperliquid は 1 時間、Binance は 4 時間。
- **金の値段とのずれは未確認。** トークンの値段が金のスポット価格からどれだけ離れるかは測っていない。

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

## 検証

2026-12-10 (別の担当が数字・日付・記述を出典と公開 API で照合。指摘のあった点は直した)
