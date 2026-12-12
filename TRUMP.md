# TRUMP (OFFICIAL TRUMP)

確認日: 2026-12-12 (実測値はすべて 2026-12-12 10:10〜10:18 UTC ごろに取得。日本時間では 2026-12-12 19:10〜19:18)

## ひとことで

- Solana の上のミームの通貨。米国の大統領の就任の直前 (2025-01) に出た。総量 10 億枚のうち 80% を大統領に関係する 2 社が持ち、2028 年初めごろまで毎日少しずつ解けていく。
- 値段は最高値 (2025-01-19 の約 73 ドル) から約 99% 下がった。直近 1 年でも -87%。BTC との相関は 0.36〜0.42 と低く、政治の出来事の日に BTC と関係なく大きく動く。
- funding は Binance でも Hyperliquid でも売りが払う側 (直近 90 日で年率 -9〜-11%)。

## 何のための通貨か

- **ミーム。** 公式サイトは「支持を表すためのもので、投資の対象ではない」と書いている。大統領本人や Trump Organization が配ったり売ったりしているものではない、とも書いている。[gettrumpmemes.com](https://gettrumpmemes.com/)
- **発行の経緯。** 2025-01-17〜18 に Solana で発行された (報道。公式サイトは日付を書いていない)。就任式 (2025-01-20) の前日の 2025-01-19 に最高値 73.43 ドル (CoinGecko、二次情報)。
- **供給と配分。** 公式サイトによる ([gettrumpmemes.com](https://gettrumpmemes.com/)):
  - 総量は 3 年かけて 10 億枚まで増える。発行時に出たのは 2 億枚 (公開の配布 10%、流動性 10%)。
  - 残りの 80% は「Creators & CIC Digital」の 6 つの組。ロックは 3・6・12・3・6・12 か月で、ロックが明けた日にそれぞれ 10%・25%・25%・10%・25%・25% が解け、残りは 24 か月かけて毎日解ける。
  - いちばん遅い組は 12 か月 + 24 か月 = 36 か月で終わるので、解除は 2028-01 ごろまで (計算)。
  - 免責の文では、CIC Digital LLC と Fight Fight Fight LLC の 2 社が合わせて 80% を持つと書いている。図の名前 (Creators & CIC Digital) と食い違うが、サイトは説明していない。
- **流通。** Solana 上の総量は約 9.99999 億枚 (実測)。CoinGecko の流通は約 3.24 億 (32%)、時価総額 約 2.4 億ドル (二次情報)。DefiLlama は流通 約 2.94 億、解除は週 約 633 万枚 (1 日 約 90 万枚) としている ([DefiLlama](https://defillama.com/unlocks/official-trump)、二次情報)。数え方で数千万枚の差がある。
- **発行元の大口。** 上の 80% の大半はまだロック中か、解けても発行元の口座にある (推測)。Solana の公開 RPC で大口の口座の一覧を取ろうとしたが、制限で取れなかった (未確認)。
- **政治の出来事との連動** (Binance 現物の日足、終値どうしの騰落率):

| 日 (UTC) | 出来事 | TRUMP | BTC |
|---|---|---|---|
| 2025-01-20 | 大統領の就任式 | -21.5% | +0.9% |
| 2025-04-23 | 上位 220 の保有者を大統領との夕食会 (05-22) に招くと発表 ([Axios](https://www.axios.com/2025/04/23/trump-meme-coin-dinner)) | +44.0% | +0.3% |
| 2026-01-18 | 発行元の組の 5% (5,000 万枚) のロック明け (報道) | -4.3% | -1.5% |
| 2026-11-04 | 米国の中間選挙 (11-03) の翌日 ([economy.ac](https://economy.ac/news/2026/11/202611300621)) | -19.9% | +3.9% |
| 2026-11-23 | 3 回目の夕食会 (11-22) の翌日 | -0.3% | -0.0% |

- 中間選挙の翌日は、BTC が上げた日に -20% だった。2026-11-14〜23 は 1 ドルを下回り続けた (同じ記事、CoinGecko の値を引用)。
- 3 回目の夕食会の資格を得た口座の保有額は合計 860 万ドルで、1 回目 (1.48 億ドル) の 6% 未満だった (同じ記事)。
- 数例だけなので、傾向とは言えない。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 先物 TRUMPUSDT | 約 5,890 万 TRUMP (約 4,400 万 USDT) | 0.001 USDT (約 13.5bp) | 価格 0.001 / 数量 0.01 / 最小約定代金 5 USDT |
| OKX 先物 TRUMP-USDT-SWAP | 約 5,120 万 TRUMP (1 枚 = 0.1 TRUMP) | 0.0001 USDT (約 1.4bp) | 価格 0.0001 / 数量 1 枚 |
| Bybit 先物 TRUMPUSDT | 約 1,570 万 TRUMP (約 1,170 万 USDT) | 0.001 USDT | 価格 0.001 / 数量 0.1 / 最小 5 USDT |
| Hyperliquid TRUMP perp | 約 684 万 TRUMP (約 511 万 USD) | 0.00022 USD (約 3bp) | 価格は有効数字 5 桁・小数 5 桁まで (今の値段では 0.00001) / 数量 0.1 TRUMP / 最大レバレッジ 10 倍 |
| Binance 現物 TRUMPUSDT | 約 744 万 TRUMP (約 558 万 USDT) | 0.001 USDT (約 13.5bp) | 価格 0.001 / 数量 0.001 / 最小約定代金 1 USDT |
| OKX 現物 TRUMP-USDT | 約 278 万 TRUMP (約 209 万 USDT) | 0.0005 USDT | 未取得 |
| Coinbase 現物 TRUMP-USD | 約 119 万 TRUMP | 0.0012 USD (約 16bp) | 価格 0.0001 / 数量 0.001 |

- 取得時の価格は約 0.74 ドル。
- **Binance は刻みが粗い。** 現物も先物も 0.001 USDT で、今の値段の約 13.5bp。OKX の先物と Hyperliquid は細かい。
- 建玉: Binance 先物 約 3,990 万 TRUMP (約 2,950 万 USDT)、Bybit 約 1,510 万 USDT、Hyperliquid 約 1,130 万 TRUMP (約 830 万ドル)。
- Hyperliquid の板は上位 20 段の合計で買い 約 6.3 万 / 売り 約 1.1 万ドル (1 回の取得)。とても薄い。
- Hyperliquid の現物に `TRUMP` という名前の銘柄があるが、値段がまったく違う別のトークン (24h の出来高ゼロ)。
- Binance では先物の代金が現物の約 7.9 倍。
- Binance 現物 TRUMPUSDT の直近 30 日の平均は 1 日あたり約 1,060 万 USDT。直近 90 日では平日が平均 1,480 万、土日が 1,060 万 USDT で、週末は約 3 割薄い。
- 国内: BitTrade に円建ての組がある。bitFlyer・bitbank・GMO コイン・Coincheck には無い (公開 API、2026-12-12 に確認)。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/openInterest`、Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`、OKX `https://www.okx.com/api/v5/market/ticker`・`/public/instruments`、Coinbase Exchange `https://api.exchange.coinbase.com/products/TRUMP-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`spotMetaAndAssetCtxs`・`l2Book`)

## 値動きの癖 (実測)

Binance 現物 TRUMPUSDT の日足終値 (UTC 0 時区切り、2025-12-11〜2026-12-11) から計算。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 124% | 12 日 | 0.36 | 0.52 |
| 直近 90 日 | 約 104% | 26 日 | 0.38 | 0.65 |
| 直近 365 日 | 約 93% | 57 日 (10% 超は 17 日) | 0.42 | 0.81 |

- 直近 30 日は 2026-12 初めの急落 (BTC が 12-03 に -10.3%、12-04 に -13.9%) を含む。TRUMP は 12-03 に +5.4%、12-04 に -15.6% で、12-04 に 365 日の安値 0.625 USDT を付けた。30 日のボラは中間選挙のあとの下げも含む。
- 直近 365 日の高値は 5.784 USDT (2026-01-14)。期間の始めから終わりで -86.8%、終値での最大の下げは -87.9%。ほぼ一本調子の下げ。
- 大きく動いた日: 2026-03-13 +31.6% (BTC +0.6%)、2026-08-22 +27.6% (BTC -1.6%)、2026-08-19 +27.3% (BTC +7.1%)、2026-11-04 -19.9% (BTC +3.9%)、2026-02-05 -17.2% (BTC -14.0%)。2026-03-13 と 08-22 の理由は未確認。
- 2025-10-10 の市場全体の急落では、日中の安値が前日比 -80.1% (終値は -28.5%) まで落ちた。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 3.9%、土日 3.4%。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (Hyperliquid は 1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (Hyperliquid は 2026-09-13 11:00〜2026-12-12 10:00 UTC の 2,160 回、Binance は 2026-09-13 12:00〜2026-12-12 08:00 UTC の 540 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | -0.00124% | 約 -10.8% | 42% |
| | 直近 30 日 | -0.00384% | 約 -33.6% | 77% |
| | 直近 7 日 | -0.00242% | 約 -21.2% | 79% |
| Binance 先物 (4 時間ごと) | 直近 90 日 | -0.00428% | 約 -9.4% | 50% |
| | 直近 30 日 | -0.01015% | 約 -22.2% | 76% |
| | 直近 7 日 | -0.00498% | 約 -10.9% | 76% |

- **Binance の TRUMPUSDT は 4 時間ごと** (`fundingInfo` の `fundingIntervalHours` が 4)。上下限は 1 回あたり ±2%。90 日の最大は 0.005%/回 (= 8 時間 0.01% の金利分を 4 時間に直した値) で、それより上には振れていない。最小は -0.096%/回。
- Bybit 先物も 4 時間ごと。直近 90 日の平均は年率約 -2.8%、直近 30 日は約 -10.9%。
- Hyperliquid の方が Binance よりマイナスが深い (多くの銘柄では逆)。
- 直近 30 日は中間選挙のあとの下げと 12 月初めの急落の両方を含む。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`、Bybit `GET https://api.bybit.com/v5/market/funding/history`

## bot で扱うときの注意

- **政治の予定が材料。** 選挙や夕食会などの日に BTC と関係なく 20〜40% 動いた。日付が事前に分かるものもあるが、向きは読めない。
- **毎日の解除。** 1 日 約 90 万枚 (報道) が 2028-01 ごろまで出てくる。発行元の 2 社の売りの有無は外から見えにくい。
- **BTC で隠せない。** 相関 0.4 前後。BTC と逆に持っても値動きの大半は残る。
- **売りで持つと funding を払う。** 直近 90 日で年率 -9〜-11%、直近 30 日は -20〜-30%。
- **Binance は刻みが粗い。** 1 刻みで約 13.5bp。Hyperliquid の板は売りが 1 万ドル程度しかないことがある。
- **funding の間隔が違う。** Binance と Bybit は 4 時間、Hyperliquid は 1 時間。比べるときは 1 時間あたりか年率にそろえる。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 5) 桁まで。今の値段 (約 0.74 ドル) では 0.00001 ドル刻み。1 ドルを超えると 0.0001 ドル刻み。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最小注文。** Binance 現物は 1 USDT、Binance 先物・Bybit は 5 USDT、Hyperliquid は 10 ドル以上 ([[BTC]] 参照)。

## 出典

一次情報 (すべて 2026-12-12 に確認):

- https://gettrumpmemes.com/
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size

二次情報 (2026-12-12 に確認):

- https://defillama.com/unlocks/official-trump (流通と解除の速さ)
- https://www.axios.com/2025/04/23/trump-meme-coin-dinner (1 回目の夕食会の発表)
- https://economy.ac/news/2026/11/202611300621 (中間選挙のあとの値動きと 3 回目の夕食会。Reuters と CoinGecko・CoinMarketCap の値を引用)
- https://airdropalert.com/blogs/trump-under-1/ (2026-11-14 に 1 ドル割れ)
- https://cryptoslate.com/trump-tokens-unlocks-begin-saturday-worth-300m-followed-by-daily-insider-payouts/ (解除の始まり)
- https://www.datawallet.com/crypto/trump-meme-coin-explained (2026-01-18 の 5,000 万枚のロック明け)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (流通量・時価総額・最高値)

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages6.py`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (TRUMPUSDT と BTCUSDT の日足 366 本、出来事の日の日足)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/openInterest`、`/fundingRate`、`/fundingInfo`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`spotMetaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Bybit: `https://api.bybit.com/v5/market/tickers`、`/instruments-info`、`/funding/history`
- OKX: `https://www.okx.com/api/v5/market/ticker`、`/public/instruments`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/TRUMP-USD`、`/stats`、`/ticker`
- Solana の公開 RPC `https://api.mainnet-beta.solana.com` (`getTokenSupply`。`getTokenLargestAccounts` は 429 で取れなかった)
- 国内 5 社の銘柄一覧 (bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade の公開 API)

## 検証

未検証
