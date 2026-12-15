# UNI (Uniswap)

確認日: 2026-12-12 (実測値はすべて 2026-12-12 10:10〜10:18 UTC ごろに取得。日本時間では 2026-12-12 19:10〜19:18)

## ひとことで

- Uniswap (分散型の取引所、DEX) のガバナンスの通貨。2025-12 から、Uniswap の手数料の一部で UNI を買って焼く (burn) 仕組みが動いている。
- 値動きは「荒い BTC」。日足の BTC との相関 0.65〜0.77、ベータ 1.0〜1.2、ボラは年率 91〜111%。直近 1 年で 5% 超動いた日が 75 日 (BTC は 19 日)。
- 売買の中心は Binance の先物 (現物の約 4.4 倍)。funding は買いが払う側だが、直近 30 日はほぼゼロ。国内の取引所に円の板は無い。

## 何のための通貨か

- **ガバナンス。** UNI を持つ人 (か委任を受けた人) が Uniswap の手数料の設定や運営資金の使い道を投票で決める。[Uniswap Docs: UNI](https://developers.uniswap.org/docs/ecosystem/governance/uni)
- **供給。** 発行時は 10 億 UNI。ガバナンスは年に発行量の 2% まで追加で発行できるが、まだ使っていない (公式文書)。チームや投資家の分の解除 (ベスティング) は 2025-09 に全部終わった。[Uniswap Docs: UNI](https://developers.uniswap.org/docs/ecosystem/governance/uni)
  - チェーン上の `totalSupply` はちょうど 10 億 UNI (実測)。追加発行は無い。
  - 焼いた分は焼却用のアドレス (`0x…dEaD`) に送る形なので `totalSupply` は減らない。このアドレスの残高は約 1.157 億 UNI (実測)。下の 1 億枚の一括 burn を含む。
  - CoinGecko の値は、流通 約 6.06 億、総量 約 8.84 億 (焼いた分を引いた数)、時価総額 約 23 億ドル (二次情報)。
- **手数料の還元 (UNIfication)。** 2025-11-10 に Uniswap Labs と Uniswap Foundation が提案し、2025-12-25 に可決 ([The Block](https://www.theblock.co/news/ecosystems/2025-12-25-uniswap-passes-unification-proposal-383742)、二次情報)。中身は [提案](https://gov.uniswap.org/t/unification-proposal/25881) による:
  - v2 は LP の手数料 0.3% のうち 0.05% をプロトコル側へ。v3 はプールの手数料の階層ごとに LP の手数料の一部を取る。
  - 運営資金から 1 億 UNI を一度に焼く (手数料の仕組みが最初からあった場合の見積もり)。実行は 2025-12-28 ごろ ([Cointelegraph](https://cointelegraph.com/news/uniswap-executes-100m-uni-burn-after-fee-switch-approval)、二次情報)。
  - Uniswap Labs のアプリ・ウォレット・API の手数料はゼロにする。代わりに成長の予算として年 2,000 万 UNI を運営資金から出す (2026-01-01 から四半期ごと)。
- **仕組み。** 手数料はチェーンごとの TokenJar という契約にたまり、誰でも決まった量の UNI を Firepit という契約で焼けば、たまった資産を引き出せる。つまり「UNI を焼く人が手数料を受け取る」形で、買い戻しを Uniswap 自身が市場でするわけではない。[Uniswap Docs: Protocol Fees](https://developers.uniswap.org/contracts/protocol-fee/overview)
- **v4 への広がり。** 提案 100 号 (v4 の一部のプールに手数料、Ethereum・Arbitrum・Base・BNB Chain・Polygon・Optimism・Robinhood Chain) は 2026-07-27 に実行済み。残りの 5 チェーンは後の提案。[Uniswap 投票ページ](https://vote.uniswapfoundation.org/proposals/100)。公式文書の UNI のページは「手数料は v2 と v3 だけ」のままで、更新が追いついていない。
- **規模。** DefiLlama では、保有者への還元 (= burn に回る分) が直近 30 日で約 747 万ドル (年換算で約 9,000 万ドル)、Uniswap 全体の手数料は 30 日で約 5,700 万ドル (二次情報、公開 API)。2026-06 に 1 日で 18.6 万 UNI を焼いた日があった ([The Block](https://theblock.co/news/defi/2026-07-18-uni-burn-poised-to-grow-as-uniswap-governance-votes-on-v4-fees-and-robinhood-chain-expansion-408836)、二次情報)。
- **Unichain との関係。** Unichain は Uniswap Labs の L2 (Optimism の仕組み)。ガス代は UNI ではない。シーケンサー (取引を並べる役) の手数料から L1 のデータ代と Optimism への 15% を引いた残りが、同じ burn の仕組みに入る ([提案](https://gov.uniswap.org/t/unification-proposal/25881))。Unichain の預かり額は約 1,500 万ドルと小さい (DefiLlama、二次情報)。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 先物 UNIUSDT | 約 1,346 万 UNI (約 5,070 万 USDT) | 0.001 USDT (約 2.6bp) | 価格 0.001 / 数量 1 / 最小約定代金 5 USDT |
| OKX 先物 UNI-USDT-SWAP | 約 592 万 UNI (1 枚 = 1 UNI) | 0.001 USDT | 価格 0.001 / 数量 1 枚 |
| Bybit 先物 UNIUSDT | 約 320 万 UNI (約 1,200 万 USDT) | 0.001 USDT | 価格 0.001 / 数量 0.1 / 最小 5 USDT |
| Binance 現物 UNIUSDT | 約 308 万 UNI (約 1,160 万 USDT) | 0.001 USDT (約 2.6bp) | 価格 0.001 / 数量 0.01 / 最小約定代金 5 USDT |
| Hyperliquid UNI perp | 約 103 万 UNI (約 389 万 USD) | 0.0001 USD (約 0.26bp) | 価格は有効数字 5 桁・小数 5 桁まで (今の値段では 0.0001) / 数量 0.1 UNI / 最大レバレッジ 10 倍 |
| OKX 現物 UNI-USDT | 約 103 万 UNI (約 388 万 USDT) | 0.001 USDT | 未取得 |
| Coinbase 現物 UNI-USD | 約 49 万 UNI | 0.0012 USD (約 3bp) | 価格 0.0001 / 数量 0.000001 |

- 取得時の価格は約 3.78 ドル。
- 建玉: Binance 先物 約 1,738 万 UNI (約 6,580 万 USDT)、Bybit 約 2,110 万 USDT、Hyperliquid 約 335 万 UNI (約 1,270 万ドル)。
- Hyperliquid の板は上位 20 段の合計で買い 約 3.5 万 / 売り 約 3.1 万ドル (1 回の取得)。薄い。
- Binance では先物の代金が現物の約 4.4 倍。
- Binance 現物 UNIUSDT の直近 30 日の平均は 1 日あたり約 3,220 万 USDT。直近 90 日では平日が平均 5,710 万、土日が 3,860 万 USDT で、週末は約 3 割薄い。
- 国内: bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade の公開 API に円建ての組は無い (2026-12-12 に確認。販売所だけの扱いは入らない)。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/openInterest`、Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`、OKX `https://www.okx.com/api/v5/market/ticker`・`/public/instruments`、Coinbase Exchange `https://api.exchange.coinbase.com/products/UNI-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`l2Book`)

## 値動きの癖 (実測)

Binance 現物 UNIUSDT の日足終値 (UTC 0 時区切り、2025-12-11〜2026-12-11) から計算。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 111% | 8 日 | 0.77 | 0.97 |
| 直近 90 日 | 約 110% | 28 日 | 0.65 | 1.22 |
| 直近 365 日 | 約 91% | 75 日 (10% 超は 20 日) | 0.65 | 1.22 |

- 直近 30 日は 2026-12 初めの急落 (BTC が 12-03 に -10.3%、12-04 に -13.9%) を含む。UNI は 12-04 に -17.8%。
- 直近 365 日の高値は 10.942 USDT (2026-09-23)、安値は 2.316 USDT (2026-06-06)。期間の始めから終わりで -32.0%、終値での最大の下げは -63.6%。
- 大きく動いた日: 2026-02-25 +21.5% (BTC +6.1%)、2025-12-20 +17.7% (BTC +0.3%)、2026-09-17 +16.1% (BTC +0.3%)、2026-12-04 -17.8% (BTC -13.9%)、2026-02-05 -16.7% (BTC -14.0%)。BTC がほとんど動かない日に 15% 以上上げた日がある (理由は未確認)。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 4.5%、土日 2.9%。

**手数料の還元の出来事の日** (Binance 現物の日足、終値どうしの騰落率):

| 日 (UTC) | 出来事 | UNI | BTC |
|---|---|---|---|
| 2025-11-10 | UNIfication の提案 | +42.2% | +1.2% |
| 2025-11-11 | (翌日) | -11.7% | -2.8% |
| 2025-12-28 | 1 億 UNI の burn の実行 (報道の日付) | +4.4% | +0.1% |
| 2026-07-27 | v4 の手数料の提案が実行 | -4.7% | -2.5% |

- 大きく動いたのは提案の日だけ。可決や実行の日は、すでに知られていたので動きが小さい (4 例だけ。傾向とは言えない)。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (Hyperliquid は 1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (Hyperliquid は 2026-09-13 11:00〜2026-12-12 10:00 UTC の 2,160 回、Binance は 2026-09-13 16:00〜2026-12-12 08:00 UTC の 270 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | 0.00102% | 約 8.9% | 14% |
| | 直近 30 日 | 0.00004% | 約 0.4% | 37% |
| | 直近 7 日 | 0.00031% | 約 2.7% | 29% |
| Binance 先物 (8 時間ごと) | 直近 90 日 | 0.00488% | 約 5.3% | 17% |
| | 直近 30 日 | 0.00309% | 約 3.4% | 20% |
| | 直近 7 日 | 0.00293% | 約 3.2% | 24% |

- Hyperliquid は全体の 65% の時間が、ちょうど 0.00125%/時 (金利分だけ)。90 日の最大は +0.0171%/時、最小は -0.0074%/時。
- Binance の上下限は 1 回あたり ±0.45% (`fundingInfo`)。
- Bybit 先物 (8 時間ごと) は直近 90 日の平均が年率約 3.3%、マイナスの回が 30%。
- 直近 30 日は 12 月初めの急落で買いが減り、どの場もほぼゼロ。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`、Bybit `GET https://api.bybit.com/v5/market/funding/history`

## bot で扱うときの注意

- **BTC と一緒に動く。** 相関 0.65〜0.77、ベータ 1.2 前後。BTC と逆に持てば値動きの多くは消えるが、ガバナンスの提案の日のような固有の動きは消えない。
- **ガバナンスの提案が材料になる。** 手数料の提案の日に +42% 動いた。投票の予定は [Uniswap 投票ページ](https://vote.uniswapfoundation.org/) と [フォーラム](https://gov.uniswap.org/) で公開されている。
- **burn の量は Uniswap の出来高しだい。** 相場が静かになると手数料が減り、焼く量も減る (推測)。
- **Hyperliquid の板は薄い。** 上位 20 段で片側 3 万ドル台。大きな注文は Binance の先物の方が通りやすい。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 5) 桁まで。今の値段 (約 3.8 ドル) では 0.0001 ドル刻み、10 ドルを超えると 0.001 ドル刻み。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance と Bybit は 5 USDT 以上。

## 出典

一次情報 (すべて 2026-12-12 に確認):

- https://developers.uniswap.org/docs/ecosystem/governance/uni
- https://developers.uniswap.org/contracts/protocol-fee/overview
- https://gov.uniswap.org/t/unification-proposal/25881
- https://vote.uniswapfoundation.org/proposals/100
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size

二次情報 (2026-12-12 に確認):

- https://www.theblock.co/news/ecosystems/2025-12-25-uniswap-passes-unification-proposal-383742 (可決)
- https://cointelegraph.com/news/uniswap-executes-100m-uni-burn-after-fee-switch-approval (1 億枚の burn。日付は報道で 2025-12 末と 2026-01 に分かれる)
- https://theblock.co/news/defi/2026-07-18-uni-burn-poised-to-grow-as-uniswap-governance-votes-on-v4-fees-and-robinhood-chain-expansion-408836 (1 日 18.6 万 UNI)
- DefiLlama `https://api.llama.fi/summary/fees/uniswap` (手数料と保有者への還元)、`https://api.llama.fi/v2/chains` (Unichain の預かり額)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (流通量と時価総額)

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages6.py`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (UNIUSDT と BTCUSDT の日足 366 本、出来事の日の日足)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/openInterest`、`/fundingRate`、`/fundingInfo`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Bybit: `https://api.bybit.com/v5/market/tickers`、`/instruments-info`、`/funding/history`
- OKX: `https://www.okx.com/api/v5/market/ticker`、`/public/instruments`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/UNI-USD`、`/stats`、`/ticker`
- Ethereum の公開 RPC `https://ethereum-rpc.publicnode.com` (UNI の `totalSupply` と `0x…dEaD` の残高)
- 国内 5 社の銘柄一覧 (bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade の公開 API)

## 検証

2026-12-15: 別の目で確認。Binance 現物の日足 (2025-12-11〜2026-12-11) から 30/90/365 日のボラ・相関・ベータ・5% 超の日数、365 日の高値 10.942 (2026-09-23)・安値 2.316 (2026-06-06)・期間の騰落率 -32.0%、大きく動いた日と手数料の還元の出来事の日の騰落率を計算し直し、すべて合った。Ethereum の公開 RPC で `totalSupply` がちょうど 10 億 UNI、`0x…dEaD` の残高が約 1.159 億 UNI (2026-12-15) を確認。年 2% までの追加発行の権限 (未行使) と 2025-09 のベスティング終了は [Uniswap Docs](https://developers.uniswap.org/docs/ecosystem/governance/uni) の原文で確認。Binance・Bybit・OKX・Hyperliquid (最大 10 倍) の上場も確認。直したところは無い。UNIfication の提案・可決・burn の日付の報道、v4 の提案 100 号の実行日は開き直していない (未確認のまま)。スクリプトは `scripts/coin_verify_2026_12_15.py`。
