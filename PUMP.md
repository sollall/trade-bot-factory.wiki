# PUMP (pump.fun)

確認日: 2026-12-12 (実測値はすべて 2026-12-12 10:09〜10:16 UTC ごろに取得。日本時間では 2026-12-12 19:09〜19:16)

## ひとことで

- Solana のミームコイン発行サービス pump.fun の通貨。2025-07 の ICO で 1 枚 0.004 ドルで売られた。いまは約 0.0023 ドルで、ICO の値段を約 4 割下回る。
- pump.fun は稼ぎで PUMP を買い戻して焼いてきた (burn)。発行量は最初の 1 兆から約 8,174 億に減った (チェーン上の値)。2026-04 からは純収益の半分を買い戻しに回す形に変わり、買い戻しの額は頂点の 2025-09 から大きく減っている。
- 値動きは荒い (365 日のボラ 年率約 118%、5% 超の日が 139 日)。BTC との相関は 0.51〜0.76。Hyperliquid の建玉が Binance より大きい数少ない銘柄。国内の取引所に円の板は無い。

## 何のための通貨か

- **pump.fun の通貨。** pump.fun は Solana の上でミームコインを作って売買できるサービスで、自前の DEX (PumpSwap)、売買の画面 (Terminal) などを持つ。PUMP を持つと手数料の割引などの用途があるかは未確認。いちばん大きな仕組みは、収益での買い戻しと burn。
- **発行の経緯 (ICO)。** 2025-07-12 に 1 枚 0.004 ドル (完全希薄化後の時価総額 40 億ドル) で売り、約 12 分で売り切れた。公開の販売で 6 億ドル、全体で 13.2 億ドルを集めたと報道されている ([The Block 2025-07-12](https://www.theblock.co/news/ecosystems/2025-07-12-pump-fun-raises-500-million-in-12-minutes-as-pump-tokens-fully-sell-out-362320)、二次情報。記事の題は 5 億ドルのまま、本文は 6 億ドル。売った割合は 12.5% とする記事と 15% とする記事がある)。
- **配分 (二次情報)。** ICO 33%、コミュニティとエコシステム 24%、チーム 20%、既存の投資家 13%、ほか (ライブ配信 3%、流動性 2.6%、エコシステム基金 2.4%、財団 2%)。Tokenomist (解除の追跡サイト) の数字 ([CryptoSlate 2026-07-08](https://cryptoslate.com/pump-funs-upcoming-127m-insider-token-unlock-is-nearly-twice-pumps-recent-daily-volume/))。
- **解除 (二次情報)。** チームと投資家の分は 12 か月のロックのあと、2026-07-12 ごろから解け始めた (最初に約 825 億 PUMP と報道)。解除は 2029 年まで続く。pump.fun 自身の公式の解除予定表は無く、追跡サイトどうしで数字が食い違う (CryptoSlate、検索結果の要約で見た BloFin・DefiLlama の記述)。月ごとの量は未確認。

**買い戻しと burn**

- 2025-07〜2026-04 は収益の全部を買い戻しに使っていた。2026-04-28 に、それまでに買い戻した PUMP をまとめて焼いた。報道では当時の価値で約 3.7 億ドル、流通量の約 36% ([The Block 2026-04-28](https://www.theblock.co/news/ecosystems/2026-04-28-pump-fun-burns-370-million-pump-399288)、[CoinDesk 2026-04-29](https://www.coindesk.com/markets/2026/04/29/pump-fun-burns-36-of-pump-supply-in-usd370-million-wipe-locks-50-revenue-into-ongoing-buybacks)、二次情報)。焼いた枚数は記事に無い。
- 同時に、bonding curve (発行直後の売買)・PumpSwap・Terminal の純収益の 50% を、取り消せないスマートコントラクトで 1 年間自動で買い戻して焼く形に変えた。残りの 50% は開発・採用・宣伝・買収に使う (同じ記事)。1 年なので 2027-04 ごろまで。
- **チェーン上の発行量** (Solana の公開 RPC `getTokenSupply`、2026-12-12 10:16 UTC): 約 8,174.3 億 PUMP。1 兆より約 1,826 億少ない。CoinGecko の総量 (約 8,174 億) と合う。流通量は CoinGecko で約 3,496 億 (二次情報)。
- **買い戻しの額** (DefiLlama が pump の「保有者向けの収益 (holders revenue)」として数えている額。買い戻しに回った額にあたるとみられる。2026-12-12 取得):

| 月 | 額 (百万ドル) |
|---|---|
| 2025-09 (頂点) | 56.0 |
| 2025-12 | 32.7 |
| 2026-03 | 25.7 |
| 2026-06 | 12.1 |
| 2026-08 | 27.1 |
| 2026-10 | 29.0 |
| 2026-11 | 16.7 |

- 累計は約 4.83 億ドル (2025-07 から)。直近 30 日は約 1,500 万ドルで、同じ期間の純収益 (約 3,515 万ドル) の約 43%、手数料の総額 (約 8,445 万ドル) の約 18%。直近 30 日の額は時価総額 (約 8.1 億ドル、CoinGecko) の約 1.9%。
- 2026-06 の額は記事によって違う (KuCoin の記事は 920 万ドル、DefiLlama は 1,210 万ドル。二次情報どうしの食い違い)。
- burn の日の PUMP は、2026-04-28 に +7.0%、翌 04-29 に -8.3% (Binance 現物)。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 先物 PUMPUSDT | 約 158 億 PUMP (約 3,675 万 USDT) | 0.000001 USDT (約 4.3bp) | 価格 0.000001 / 数量 1 / 最小約定代金 5 USDT |
| OKX 先物 PUMP-USDT-SWAP | 約 131 億 PUMP (約 3,030 万 USDT) | 0.000001 USDT | 未取得 |
| Bybit 先物 PUMPFUNUSDT | 約 855 万 USDT | 未取得 | 未取得 |
| Hyperliquid PUMP perp | 約 34.3 億 PUMP (約 798 万 USD) | 0.000001 USD (約 4.3bp) | 価格は有効数字 5 桁・小数 6 桁まで / 数量 1 PUMP / 最大レバレッジ 10 倍 |
| Binance 現物 PUMPUSDT | 約 16.8 億 PUMP (約 392 万 USDT) | 0.000001 USDT | 価格 0.000001 / 数量 1 / 最小約定代金 5 USDT |
| OKX 現物 PUMP-USDT | 約 11.6 億 PUMP (約 270 万 USDT) | 0.000001 USDT | 未取得 |
| Coinbase 現物 PUMP-USD | 約 6.08 億 PUMP | 0.000003 USD | 価格 0.000001 / 数量 1 |
| Hyperliquid 現物 UPUMP/USDC | 約 28 万 USDC | 未取得 | 未確認 |

- 取得時の価格は約 0.00231 ドル。24 時間は金曜 10 時〜土曜 10 時 (UTC)。Bybit の perp の名前は PUMPUSDT ではなく PUMPFUNUSDT (Bybit の行だけ 10:16 UTC の取得)。
- **刻みが粗い。** どの場も 0.000001 刻みで、今の値段では 1 刻み約 4.3bp。
- **建玉は Hyperliquid が最大。** Hyperliquid 約 168.7 億 PUMP (約 3,900 万ドル)、Binance 先物 約 154.0 億 PUMP (約 3,560 万ドル)、Bybit 約 1,580 万ドル。
- Hyperliquid の板の上位 20 段の合計は、買い約 180 万ドル、売り約 181 万ドル (1 回の取得)。調べた 5 銘柄で飛びぬけて厚い。
- Binance では先物の代金が現物の約 9 倍。
- Binance 現物 PUMPUSDT の直近 30 日の平均は 1 日あたり約 1,009 万 USDT。直近 90 日では平日が平均 2,269 万、土日が 1,699 万 USDT で、週末は約 25% 薄い。
- 国内: bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade の公開 API に円建ての組は無い (2026-12-12 10:16 UTC)。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/openInterest`、Bybit `https://api.bybit.com/v5/market/tickers`、OKX `https://www.okx.com/api/v5/market/ticker`、Coinbase Exchange `https://api.exchange.coinbase.com/products/PUMP-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`spotMetaAndAssetCtxs`・`l2Book`)

## 値動きの癖 (実測)

Binance 現物 PUMPUSDT の日足終値 (UTC 0 時区切り、2025-12-11〜2026-12-11、366 本) から計算。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 116% | 10 日 | 0.76 | 1.02 |
| 直近 90 日 | 約 125% | 32 日 | 0.54 | 1.18 |
| 直近 365 日 | 約 118% | 139 日 | 0.51 | 1.26 |

- 直近 30 日は 2026-12 初めの急落 (BTC が 12-03 に -10.3%、12-04 に -13.9%) を含む。この 2 日の PUMP は -8.1% と -15.1%。急落の局面では BTC と同じ向きに動いた (30 日の相関 0.76)。
- **365 日で 5% 超の日が 139 日** (約 2.6 日に 1 日)。
- 直近 365 日の高値は 0.006806 USDT (2026-10-04)、安値は 0.001151 USDT (2026-06-25)。安値から高値まで約 5.9 倍、そこから 12-11 までに -65%。期間の始めから終わりでは -17.8%。
- 大きく動いた日: 2026-08-20 に +27.7% (BTC +5.3%)、08-22 に +22.2% (BTC -1.6%)、07-19 に +20.1% (BTC -0.2%)、11-14 に -15.4% (BTC -6.1%)、12-04 に -15.1% (BTC -13.9%)。上げの大きな日の理由は未確認。
- 2025-10-10 の市場全体の急落では、終値で -27.3%、**日中の安値は前日比 -92.6%** (Binance 現物)。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 4.88%、土日 4.88%。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (Hyperliquid は 1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (Hyperliquid は 2026-09-13 11:00〜2026-12-12 10:00 UTC の 2,160 回、Binance は 2026-09-13 12:00〜2026-12-12 08:00 UTC の 540 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | 0.00112% | 約 9.8% | 9% |
| | 直近 30 日 | 0.00085% | 約 7.4% | 12% |
| | 直近 7 日 | 0.00122% | 約 10.7% | 1% |
| Binance 先物 (4 時間ごと) | 直近 90 日 | 0.00301% | 約 6.6% | 13% |
| | 直近 30 日 | 0.00240% | 約 5.3% | 16% |
| | 直近 7 日 | 0.00177% | 約 3.9% | 24% |

- **ずっと買いが払う側。** 12 月の急落のあとも符号は変わらなかった (ほかの 4 銘柄は直近 30 日でマイナスに振れた)。
- Hyperliquid は全体の 74% の時間が、ちょうど 0.00125%/時 (金利分だけ。年率約 11%)。90 日の最大は +0.0110%/時、最小は -0.0075%/時。
- Binance の PUMPUSDT は 4 時間ごとの受け払い (`fundingInfo` の `fundingIntervalHours` が 4)。上下限は 1 回あたり ±2%。90 日の最大は 0.005%/回 (金利分を 4 時間に直した値) で、それより上には振れていない。
- Bybit の PUMPFUNUSDT は 4 時間ごと (`tickers` の `fundingIntervalHour`)。90 日の履歴は取っていない (未取得)。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`

## bot で扱うときの注意

- **事業の通貨。** 値段は pump.fun の稼ぎ (ミームコインの売買の盛り上がり) と買い戻しの額に左右される。買い戻しの方針は運営が変えられる (2026-04 に 100% → 50% に変えた)。いまの仕組みは 2027-04 ごろまでの 1 年の約束。
- **解除が続く。** チームと投資家の分は 2029 年まで解ける。公式の予定表が無いので、量と日付は追跡サイトで食い違う。
- **荒い。** 365 日で 5% 超の日が 139 日。2025-10-10 には日中に前日比 -93% まで付いた。逆指値 (ストップ) が想定よりずっと下で約定しうる。
- **Hyperliquid が主な場の 1 つ。** 建玉は Binance より大きく、板も厚い (上位 20 段で片側約 180 万ドル)。ほかの 4 銘柄と違い、Hyperliquid だけで十分な大きさを扱える (推測。約定の試験はしていない)。
- **刻みが粗い。** 1 刻み約 4.3bp。値段が下がると割合はさらに大きくなる。
- **場ごとに名前が違う。** Bybit の perp は PUMPFUNUSDT。Hyperliquid の現物は UPUMP (Unit 経由) で、PUMP という名前の現物は別のトークン (値段が違い、出来高はほぼ 0)。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 6) 桁まで。今の値段では 0.000001 ドル刻み。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance は 5 USDT 以上。

## 出典

一次情報 (すべて 2026-12-12 に確認):

- Solana の公開 RPC `https://api.mainnet-beta.solana.com` (`getTokenSupply`、PUMP のミントアドレス `pumpCmXqMfrsAkQ5r49WcJnRayYRqmXz6ae8H7H9Dfn`)
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size

二次情報 (2026-12-12 に確認):

- https://www.theblock.co/news/ecosystems/2025-07-12-pump-fun-raises-500-million-in-12-minutes-as-pump-tokens-fully-sell-out-362320 (ICO。検索結果の要約で確認)
- https://www.theblock.co/news/ecosystems/2026-04-28-pump-fun-burns-370-million-pump-399288 (2026-04-28 の burn と新しい方針)
- https://www.coindesk.com/markets/2026/04/29/pump-fun-burns-36-of-pump-supply-in-usd370-million-wipe-locks-50-revenue-into-ongoing-buybacks (同上)
- https://cryptoslate.com/pump-funs-upcoming-127m-insider-token-unlock-is-nearly-twice-pumps-recent-daily-volume/ (配分と 2026-07 の解除)
- https://www.kucoin.com/news/flash/pump-faces-1-25m-unlock-pressure-amid-shrinking-buybacks (買い戻しの減少、最初の解除の量)
- DefiLlama `https://api.llama.fi/summary/fees/pump` (`dailyFees`・`dailyRevenue`・`dailyHoldersRevenue`)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (流通量・総量・時価総額)

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages7.py`、建玉・Bybit の PUMPFUNUSDT・チェーン上の発行量は `--addon`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (PUMPUSDT と BTCUSDT の日足 366 本、出来事の日の日足)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/fundingRate`、`/fundingInfo`、`/openInterest`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`spotMetaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Bybit: `https://api.bybit.com/v5/market/tickers`、`/instruments-info`
- OKX: `https://www.okx.com/api/v5/market/ticker`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/PUMP-USD`、`/stats`、`/ticker`
- 国内: bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade の銘柄一覧

## 検証

2026-12-15: 別の目で確認。Binance 現物の日足 (2025-12-11〜2026-12-11) から 30/90/365 日のボラ・相関・ベータ・5% 超の日数、365 日の高値 0.006806 (2026-10-04)・安値 0.001151 (2026-06-25)・期間の騰落率 -17.8%、大きく動いた日・12-03/12-04・burn の日 (04-28 +7.0%、04-29 -8.3%)・2025-10-10 (終値 -27.3%、日中の安値 0.000411 で前日比 -92.6%) を計算し直し、すべて合った。DefiLlama の `dailyHoldersRevenue` の月ごとの額と累計 (約 4.84 億ドル) も合った。Bybit の perp が PUMPFUNUSDT という名前であることを `https://api.bybit.com/v5/market/tickers?category=linear&symbol=PUMPFUNUSDT` で確認 (PUMPUSDT では返らない)。Hyperliquid の建玉 (約 180 億 PUMP) が Binance 先物 (約 156 億 PUMP) より大きいこと、最大 10 倍も 2026-12-15 10:40 UTC ごろに確認。チェーン上の発行量は 2026-12-15 に約 8,168.6 億 PUMP (12-12 の 8,174.3 億から減った。買い戻しの burn が続いているため)。直したところは無い。ICO・配分・解除の報道の中身は開き直していない (未確認のまま)。スクリプトは `scripts/coin_verify_2026_12_15.py`。
