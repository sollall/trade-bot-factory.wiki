# ARB (Arbitrum)

確認日: 2026-12-12 (実測値はすべて 2026-12-12 10:10〜10:18 UTC ごろに取得。日本時間では 2026-12-12 19:10〜19:18)

## ひとことで

- Arbitrum (Ethereum の上の L2) のガバナンスの通貨。ガス代には使わない (ガス代は ETH)。
- チームと投資家の分の解除が毎月あり、2027-03 で終わる。1 回は約 9,265 万 ARB (発行量の約 0.9%)。
- 値動きは BTC との相関 0.51〜0.65、ボラは年率 88〜107%。2026-08〜09 に BTC と関係なく 2 倍以上に上げてから、半値以下に戻った。funding は Binance で直近 30 日マイナスに傾いている。

## 何のための通貨か

- **ガバナンス。** ArbitrumDAO の投票に使う。DAO は Arbitrum One と Nova のチェーンの更新や、運営資金の使い道を決める。
- **供給。** 最初の発行量は 100 億 ARB。配分は DAO の運営資金 35.28%、チーム・協力者・顧問 26.94%、投資家 17.53%、利用者への配布 11.62%、Arbitrum Foundation 7.5%、DAO への配布 1.13%。[Arbitrum Foundation Docs](https://docs.arbitrum.foundation/airdrop-eligibility-distribution)
  - チェーン上の `totalSupply` は約 99.99999 億 ARB (実測)。これまで追加発行は無い。ただし公式文書の「Token properties at launch」に「Inflation: Max 2% per year」とあり、年 2% までの追加発行の仕組みはある (使うかは DAO が決める。使われたことがあるかは未確認)。[Arbitrum Foundation Docs](https://docs.arbitrum.foundation/airdrop-eligibility-distribution) (2026-12-15 検証で訂正。前は「報道はあるが一次情報で未確認」と書いていた)
  - CoinGecko の値は、流通 約 70.0 億、時価総額 約 6.9 億ドル (二次情報)。
- **解除の予定。** チームと投資家の分 (合わせて 44.47 億) は 4 年のロック。最初の 1 年 (2023-03-16 から) は解除なし、そのあと毎月解除 ([公式文書](https://docs.arbitrum.foundation/airdrop-eligibility-distribution))。公式文書は 1 回の量と終わりの日を書いていない。
  - 報道と DefiLlama では、毎月 15〜16 日ごろに約 9,265 万 ARB、最後は 2027-03 ([DefiLlama](https://defillama.com/unlocks/arbitrum)、二次情報)。この量は「1 年後に 4 分の 1、残りを 36 か月で割る」とした計算 (44.47 億 × 3/4 ÷ 36 ≒ 9,265 万) と合う。
  - 残りは、2026-12-16・2027-01・02・03 の 4 回ほど (推測)。今の値段 (約 0.098 ドル) で 1 回 約 900 万ドル。Binance 先物の 1 日の代金 (約 4,000 万ドル) の 4 分の 1 ほど。
  - Foundation の分 (7.5%) は 2023-04-17 から 4 年かけて直線的に解ける ([公式文書](https://docs.arbitrum.foundation/airdrop-eligibility-distribution))。
- **DAO の財務。** 運営資金の ARB は約 26.6 億 (2026-03-31 時点、[Arbitrum Foundation のブログ](https://blog.arbitrum.foundation/three-years-of-arbitrumdao-the-path-to-arbitrum-everywhere.md)。Dune の集計を引用)。ARB 以外の資産は 2026-06 末で約 1.25 億ドル、2026 年上期の DAO の収入は約 619 万ドル ([The Block](https://www.theblock.co/news/ecosystems/2026-09-02-arbitrum-dao-reports-6-2-million-income-robinhood-chain-adds-new-revenue-stream-413345)、二次情報)。
  - 収入の新しい柱は、Arbitrum の技術で作った別のチェーンからの使用料 (純収入の 10%)。Robinhood Chain (2026-07 開始) の分が 2026-07 の DAO の収入の 35% (36 万ドル) だった (同じ記事)。
- **取引の並び順の変更 (Timeboost の廃止)。** Arbitrum One では 2025-04 から、取引を先に並べてもらう権利を前もって競り (Timeboost) で売っていた。これをやめ、取引ごとに付けた優先手数料の高い順に並べる方式 (PGA) に変えた。[Arbitrum Docs: Timeboost](https://docs.arbitrum.io/how-arbitrum-works/timeboost)
  - 理由: Timeboost の収入が年 200 万ドルほどに落ち、裁定取引の約 87% と清算の約 98% が Timeboost を通っていなかった。勝つのは 3 者でほぼ全部 (約 97%)。[提案](https://forum.arbitrum.foundation/t/constitutional-aip-transition-arbitrum-one-ordering-policy-to-priority-gas-auctions-pga/30942)
  - 切り替えは 2026-09-24 ([Crypto Briefing](https://cryptobriefing.com/arbitrum-priority-gas-auctions-replace-timeboost/)、二次情報。公式文書は日付を書いていない)。
  - 優先手数料の 97% は DAO の運営資金に、3% は Arbitrum Developer Guild に入る。分配は半年ごとに別の投票で決める ([Arbitrum Docs](https://docs.arbitrum.io/how-arbitrum-works/timeboost))。ARB を焼く仕組みではない。
  - ARB の値段との関係: 切り替えの日の ARB は +0.3% (BTC +0.0%) で、目立った動きは無かった。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 先物 ARBUSDT | 約 4.11 億 ARB (約 4,060 万 USDT) | 0.00001 USDT (約 1bp) | 価格 0.00001 / 数量 0.1 / 最小約定代金 5 USDT |
| OKX 先物 ARB-USDT-SWAP | 約 1.75 億 ARB (1 枚 = 10 ARB) | 0.00001 USDT | 価格 0.00001 / 数量 0.1 枚 |
| Bybit 先物 ARBUSDT | 約 1.40 億 ARB (約 1,380 万 USDT) | 0.00001 USDT | 価格 0.00001 / 数量 0.1 / 最小 5 USDT |
| Binance 現物 ARBUSDT | 約 5,490 万 ARB (約 549 万 USDT) | 0.0001 USDT (約 10bp) | 価格 0.0001 / 数量 0.1 / 最小約定代金 5 USDT |
| Hyperliquid ARB perp | 約 2,460 万 ARB (約 243 万 USD) | 0.00003 USD (約 3bp、3 刻み) | 価格は有効数字 5 桁・小数 5 桁まで (今の値段では 0.00001) / 数量 0.1 ARB / 最大レバレッジ 10 倍 |
| OKX 現物 ARB-USDT | 約 2,320 万 ARB (約 230 万 USDT) | 0.00003 USDT | 未取得 |
| Coinbase 現物 ARB-USD | 約 480 万 ARB | 0.00011 USD (約 11bp) | 価格 0.00001 / 数量 0.01 |

- 取得時の価格は約 0.098 ドル。
- 建玉: Binance 先物 約 2.16 億 ARB (約 2,120 万 USDT)、Bybit 約 1,210 万 USDT、Hyperliquid 約 5,230 万 ARB (約 510 万ドル)。
- **Binance の現物は刻みが粗い。** 0.0001 USDT は今の値段の約 10bp。先物は 10 分の 1 の 0.00001。
- Hyperliquid の板は上位 20 段の合計で買い 約 18 万 / 売り 約 19 万ドル (1 回の取得)。
- Binance では先物の代金が現物の約 7.4 倍。
- Binance 現物 ARBUSDT の直近 30 日の平均は 1 日あたり約 690 万 USDT。直近 90 日では平日が平均 1,790 万、土日が 1,190 万 USDT で、週末は約 3 分の 1 薄い。90 日の平均が高いのは 9 月の急騰の分。
- 国内: bitbank と BitTrade に円建ての組がある。bitFlyer・GMO コイン・Coincheck には無い (公開 API、2026-12-12 に確認)。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/openInterest`、Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`、OKX `https://www.okx.com/api/v5/market/ticker`・`/public/instruments`、Coinbase Exchange `https://api.exchange.coinbase.com/products/ARB-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`l2Book`)

## 値動きの癖 (実測)

Binance 現物 ARBUSDT の日足終値 (UTC 0 時区切り、2025-12-11〜2026-12-11) から計算。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 88% | 6 日 | 0.65 | 0.66 |
| 直近 90 日 | 約 107% | 30 日 | 0.51 | 0.96 |
| 直近 365 日 | 約 95% | 72 日 (10% 超は 19 日) | 0.56 | 1.14 |

- 直近 30 日は 2026-12 初めの急落 (BTC が 12-03 に -10.3%、12-04 に -13.9%) を含む。ARB は 12-03 に +3.0%、12-04 に -13.0%。
- 直近 365 日の高値は 0.2555 USDT (2026-09-23)、安値は 0.0705 USDT (2026-06-25)。期間の始めから終わりで -54.1%、終値での最大の下げは -67.3%。
- **2026-08〜09 の急騰。** 2026-08-31 +29.8% (BTC +1.2%)、09-05 +34.3% (BTC +0.2%)、09-18 +24.8% (BTC +5.8%)。6 月の安値から 9 月の高値までで約 3.6 倍。Robinhood Chain の開始 (2026-07) とその使用料が材料と報じられた ([Invezz 2026-07-09](https://invezz.com/news/2026/07/09/arb-jumps-after-robinhood-chain-launch-puts-dao-revenue-in-spotlight/)、二次情報)。個々の日の理由は未確認。
- 大きく下げた日: 2026-02-05 -16.1% (BTC -14.0%)、2026-12-04 -13.0% (BTC -13.9%)、2026-11-14 -11.7% (BTC -6.1%)。
- 毎月の解除の日 (例: 2026-11-16 は -2.6%、BTC -0.7%) に決まった動きがあるかは測っていない (未確認)。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 4.5%、土日 3.4%。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (Hyperliquid は 1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (Hyperliquid は 2026-09-13 11:00〜2026-12-12 10:00 UTC の 2,160 回、Binance は 2026-09-13 16:00〜2026-12-12 08:00 UTC の 270 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | 0.00058% | 約 5.1% | 24% |
| | 直近 30 日 | -0.00026% | 約 -2.3% | 45% |
| | 直近 7 日 | -0.00010% | 約 -0.9% | 43% |
| Binance 先物 (8 時間ごと) | 直近 90 日 | -0.00046% | 約 -0.5% | 50% |
| | 直近 30 日 | -0.00329% | 約 -3.6% | 62% |
| | 直近 7 日 | -0.00928% | 約 -10.2% | 86% |

- Hyperliquid は全体の 57% の時間が、ちょうど 0.00125%/時 (金利分だけ)。
- Binance は 90 日でちょうど半分の回がマイナス。最小は -0.038%/回。上下限は 1 回あたり ±2% (`fundingInfo`)。直近 7 日は 86% の回がマイナスで、売りが払う側に傾いている。
- Bybit 先物 (8 時間ごと) は直近 90 日の平均が年率約 2.8%、マイナスの回が 36%。同じ時期でも場によって符号が違う。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`、Bybit `GET https://api.bybit.com/v5/market/funding/history`

## bot で扱うときの注意

- **毎月の解除。** 15〜16 日ごろに約 9,265 万 ARB が解ける。2027-03 で終わるので、そのあとは供給の増え方が変わる (Foundation の分は 2027-04 まで)。
- **Binance の現物は刻みが粗い。** 1 刻みで約 10bp。値段がさらに下がると刻みの割合はもっと大きくなる。先物は刻みが 10 分の 1。
- **場によって funding の符号が違う。** 直近は Binance がマイナス、Bybit はプラス寄り。場をまたぐときは 1 時間あたりか年率にそろえる。
- **BTC で隠しきれない。** 相関 0.5〜0.65。2026-08〜09 のような独自の上げ下げは残る。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 5) 桁まで。今の値段 (約 0.098 ドル) では 0.00001 ドル刻み (約 1bp)。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance と Bybit は 5 USDT 以上。

## 出典

一次情報 (すべて 2026-12-12 に確認):

- https://docs.arbitrum.foundation/airdrop-eligibility-distribution
- https://docs.arbitrum.io/how-arbitrum-works/timeboost
- https://forum.arbitrum.foundation/t/constitutional-aip-transition-arbitrum-one-ordering-policy-to-priority-gas-auctions-pga/30942
- https://blog.arbitrum.foundation/three-years-of-arbitrumdao-the-path-to-arbitrum-everywhere.md (運営資金の ARB。数字は Dune の集計の引用)
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size

二次情報 (2026-12-12 に確認):

- https://defillama.com/unlocks/arbitrum (毎月の解除)
- https://cryptobriefing.com/arbitrum-priority-gas-auctions-replace-timeboost/ (切り替えの日)
- https://www.theblock.co/news/ecosystems/2026-09-02-arbitrum-dao-reports-6-2-million-income-robinhood-chain-adds-new-revenue-stream-413345 (2026 年上期の収入)
- https://invezz.com/news/2026/07/09/arb-jumps-after-robinhood-chain-launch-puts-dao-revenue-in-spotlight/ (Robinhood Chain)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (流通量と時価総額)

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages6.py`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (ARBUSDT と BTCUSDT の日足 366 本、出来事の日の日足)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/openInterest`、`/fundingRate`、`/fundingInfo`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Bybit: `https://api.bybit.com/v5/market/tickers`、`/instruments-info`、`/funding/history`
- OKX: `https://www.okx.com/api/v5/market/ticker`、`/public/instruments`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/ARB-USD`、`/stats`、`/ticker`
- Arbitrum One の公開 RPC `https://arb1.arbitrum.io/rpc` (ARB の `totalSupply`)
- 国内 5 社の銘柄一覧 (bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade の公開 API)

## 検証

2026-12-15: 別の目で確認。書いた担当とは別のスクリプト (`scripts/coin_verify_2026_12_15.py`、2026-12-15 10:39 UTC ごろ取得) と公開 API・公式文書で取り直した。
- 合っていた: 直近 365 日 (2025-12-11〜2026-12-11) の高値 0.2555 (2026-09-23)・安値 0.0705 (2026-06-25)・期間の騰落 −54.1%・5% 超の日 72 日・10% 超 19 日、大きく動いた日の騰落率 (08-31・09-05・09-18・02-05・12-04・11-14・09-24)。BTC との相関 0.56・ベータ 1.13 (直近 365 日)。Hyperliquid の funding (90 日 年率 +4.9%・マイナス 24%・金利分ちょうど 56%、30 日 −1.9%・44%)、Binance の 90 日 (−0.6%・マイナス 51%) と 8 時間ごと・上下限 ±2% (`fundingInfo`)。Hyperliquid の最大 10 倍。Arbitrum One 上の `totalSupply` 約 99.99999 億。CoinGecko の流通 約 70.0 億・時価総額 約 6.8 億ドル。公式文書の配分 6 項目と「1 年のロックのあと 3 年かけて毎月」。上場先 (Binance 現物・先物、Bybit、OKX、Hyperliquid)。どれも時点差の範囲。
- 直した: 「年 2% までの追加発行は未確認」→ 公式文書に「Max 2% per year」とあるので、仕組みはあると訂正 (出典は本文)。
- 未確認のまま: 毎月の解除の量 9,265 万と最後の月 (二次情報と計算だけ)、Timeboost から PGA への切り替えの日、DAO の財務・収入の数字 (報道)。板の厚み・24h の出来高は 1 回の取得なので測り直していない。最高値は 2.425 USDT (2024-01-11、Binance 日足の高値)・今は約 −96% (本文に書いていない。参考)。
