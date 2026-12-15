# NEAR (NEAR Protocol)

確認日: 2026-12-12 (実測値はすべて 2026-12-12 10:09〜10:13 UTC ごろに取得。日本時間では 2026-12-12 19:09〜19:13)

## ひとことで

- NEAR Protocol (チェーン) の通貨。手数料とステーキング (PoS) に使う。発行の上限は無く、年に最大 2.5% 増える (2025-10 に 5% から下げた。さらに 1.6% に下げる案が 2026-11 に投票で通ったが、チェーンの設定はまだ 2.5%)。
- 独自の材料で大きく動く。直近 365 日のボラは年率約 104%、1 日で 5% 超動いた日が 88 日。BTC との相関は 0.43〜0.50 と低め。365 日で +53% と、主な通貨では数少ない上げた銘柄。
- 材料は「チェーン抽象化」(どのチェーンの資産でも 1 か所で交換できる NEAR Intents) と AI。NEAR Intents の出来高は直近 30 日で約 52 億ドル (DefiLlama)。

## 何のための通貨か

- **手数料とステーキング。** NEAR の取引手数料は NEAR で払う。NEAR を預けた検証役 (バリデーター) がブロックを作り、新しく発行された分を報酬として受け取る。
- **インフレ率の経緯:**

| 時期 | 最大インフレ率 (年) | 中身 | 出典 |
|---|---|---|---|
| 2025-10 まで | 5% | | [Near One](https://blog.nearone.org/announcement/2025/10/21/enhancing-near-tokenomics.html) |
| 2025-10 末〜いま | 2.5% | nearcore 2.9.0 (プロトコル 81)。検証役の 80% が新しい版に上げた時点で切り替わる仕組み。事前の投票は賛成が全体の約 45% で、3 分の 2 に届かなかったが、運営側が更新に入れた | [Near One](https://blog.nearone.org/announcement/2025/10/21/enhancing-near-tokenomics.html)、[The Defiant](https://thedefiant.io/news/blockchains/near-protocol-halving-upgrade-community-vote) (二次情報) |
| 2026-11-02 に投票が成立 | 1.6% へ (24 か月かけて) | House of Stake の提案 HSP-029。賛成 99.96% | [The Block 2026-11-03](https://www.theblock.co/news/defi/2026-11-03-near-governance-approves-token-issuance-432378) (二次情報) |

- **いまのチェーンの設定** (NEAR の RPC `EXPERIMENTAL_protocol_config`、2026-12-12 10:13 UTC): プロトコルのバージョン 88、`max_inflation_rate` = 1/40 (= 2.5%)。1.6% への引き下げはまだチェーンに入っていない。2026-12-15 11:00 UTC ごろに同じ RPC で取り直すと、プロトコルのバージョンは 89 に上がっていたが、`max_inflation_rate` は 1/40 のまま (確認日 2026-12-15)。いつ入るかは未確認 (1 件の報道は「承認から約 1 四半期後」としている)。
- 流通は約 13.14 億 NEAR、時価総額は約 33 億ドル (CoinGecko、2026-12-12。二次情報)。
- **NEAR Intents (チェーン抽象化)。** 利用者が「何をしたいか」を出し、解く側 (ソルバー) が別のチェーンをまたいで交換を組む仕組み。DefiLlama では「ブリッジ」に分類され、出来高は 24 時間で約 1.0 億ドル、直近 7 日 14.4 億、直近 30 日 52.4 億、累計 426.8 億ドル (2026-12-12 10:13 UTC)。
  - 2026-10-01 に NEAR Intents の入出金の仕組みの不具合で約 380 万ドルが抜かれ、交換が止まった。運営は全額を返すとした (二次情報。[The Coin Republic](https://www.thecoinrepublic.com/2026/10/01/near-protocol-price-drops-as-3-8m-near-intents-hack-halts-swaps/))。
- **AI 関連。** 2026-02 に AI のエージェント向けの市場を始めた、などの報道がある。中身は戦略の段階で、実際の利用の規模は確かめられていない (二次情報。[Bankless](https://www.bankless.com/read/nears-intents-and-ai-bets-fuel-revival))。
- NEAR のチェーンの DeFi の預かり額は約 1.2 億ドル (DefiLlama `v2/chains`、2026-12-12)。
- 米国の現物 ETF (Bitwise、2026-09-29〜) の話は [[銘柄の特徴の比較]] の表 2 にある (このページでは確かめ直していない)。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 先物 NEARUSDT | 約 7,240 万 NEAR (約 1.86 億 USDT) | 0.001 USDT (約 3.9bp) | 価格 0.001 / 数量 1 / 最小約定代金 5 USDT |
| Bybit 先物 NEARUSDT | 約 2,940 万 NEAR (約 7,540 万 USDT) | 0.001 USDT | 価格 0.001 / 数量 0.1 / 最小約定代金 5 USDT |
| Binance 現物 NEARUSDT | 約 1,230 万 NEAR (約 3,150 万 USDT) | 0.001 USDT (約 3.9bp) | 価格 0.001 / 数量 0.1 / 最小約定代金 5 USDT |
| Hyperliquid NEAR perp | 約 972 万 NEAR (約 2,500 万 USD) | 0.0001 USD (約 0.39bp) | 価格は有効数字 5 桁・小数 5 桁まで (今の値段では 0.0001) / 数量 0.1 NEAR / 最大レバレッジ 10 倍 |
| Coinbase 現物 NEAR-USD | 約 485 万 NEAR (約 1,230 万 USD) | 0.0019 USD (約 7.5bp) | 価格 0.0001 / 数量 0.001 |
| OKX 現物 NEAR-USDT | 約 864 万 USDT | 0.001 USDT | 未取得 |

- 取得時の価格は約 2.54 ドル。
- Binance では先物の代金が現物の約 5.9 倍。
- 建玉: Binance 先物は約 1.21 億ドル ([[銘柄の特徴の比較]])、Bybit 先物は約 7,200 万ドル、Hyperliquid は約 2,800 万 NEAR (約 7,100 万ドル)。Hyperliquid の建玉は Binance の 6 割ほどあり、ほかの銘柄より大きい。板の上位 20 段は買い約 21 万、売り約 11 万ドル (1 回の取得)。
- Binance 現物 NEARUSDT の直近 30 日の平均は 1 日あたり約 8,820 万 USDT。直近 90 日では平日が平均 1.44 億、土日が 1.06 億 USDT で、週末は約 26% 薄い。
- 国内: 調べた 5 社 (bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade) の公開 API に、円建ての板は無い。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`、Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`、OKX `https://www.okx.com/api/v5/market/ticker`、Coinbase Exchange `https://api.exchange.coinbase.com/products/NEAR-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`l2Book`)

## 値動きの癖 (実測)

Binance 現物 NEARUSDT の日足終値 (UTC 0 時区切り、2025-12-11〜2026-12-11 の 366 本) から計算。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 111% | 9 日 | 0.44 | 0.57 |
| 直近 90 日 | 約 133% | 35 日 | 0.43 | 0.99 |
| 直近 365 日 | 約 104% | 88 日 | 0.50 | 1.08 |

- 直近 30 日は 2026-12 初めの急落を含む。BTC が -10.3% の 12-03 に NEAR は **+10.9%**、BTC が -13.9% の 12-04 に NEAR は -15.5% (日中の安値は前日比 -22.6%)。
- 直近 365 日の高値は 6.00 USDT (2026-10-12)、安値は 0.841 USDT (2026-02-06)。安値から高値まで約 7 倍。期間の始めから終わりでは +53.4%、高値からは -57%。
- 大きく動いた日 (Binance 現物の日足、終値どうし):

| 日 (UTC) | NEAR | BTC | 同じ日の出来事 |
|---|---|---|---|
| 2026-02-25 | +21.2% | +6.1% | 未確認 |
| 2026-09-17 | +20.1% | +0.3% | near.com の秘匿の預け入れが 7,000 万ドルを超えた、秘匿の先物取引を始めた、という報道 (二次情報。[Crypto Times](https://www.cryptotimes.io/2026/09/18/why-is-near-up-today-price-surges-30-on-confidential-perps/))。翌 09-18 も +19.6% |
| 2026-06-04 | -21.9% | -0.4% | 同じ日に ZEC が -26.0% ([[ZEC]]、Zcash の不具合の公表)。NEAR が下げた理由は未確認 |
| 2026-10-01 | -10.0% | +1.5% | NEAR Intents から約 380 万ドルが抜かれた (二次情報、上の節) |
| 2025-10-10 | -17.3% (日中の安値は前日比 -46.2%) | -7.3% | 市場全体の急落 |

- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 5.49%、土日 4.52%。
- 90 日ではベータが 0.99 まで上がっているが、相関は 0.43 のまま。BTC と同じ方向に動く日もあるが、BTC と関係のない大きな動きがそれ以上に多い。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (Hyperliquid は 1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (Hyperliquid は 2026-09-13 11:00〜2026-12-12 10:00 UTC の 2,160 回、Binance は 2026-09-13 16:00〜2026-12-12 08:00 UTC の 270 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | 0.00121% | 約 10.6% | 11% |
| | 直近 30 日 | 0.00063% | 約 5.5% | 20% |
| | 直近 7 日 | 0.00050% | 約 4.4% | 23% |
| Binance 先物 (8 時間ごと) | 直近 90 日 | 0.0057% | 約 6.2% | 17% |
| | 直近 30 日 | 0.0038% | 約 4.1% | 30% |
| | 直近 7 日 | 0.0024% | 約 2.6% | 38% |

- 買いが払う側。直近 30 日には 12 月初めの急落が入り、上げの勢いが落ちた 10 月以降は下がってきている。
- Hyperliquid は全体の 69% の時間が、ちょうど 0.00125%/時 (金利分だけ。年率約 11%)。90 日の最大は +0.0158%/時、最小は -0.0049%/時。
- Bybit 先物 (8 時間ごと) は直近 90 日 +3.2%/年 (マイナスの回 32%)、直近 30 日 +2.1%、直近 7 日 -0.1%。
- Binance の上下限は 1 回あたり ±2% (`fundingInfo`)。BTC や ADA (±0.375%) より広い。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`、Bybit `GET https://api.bybit.com/v5/market/funding/history`

## bot で扱うときの注意

- **荒い。** 1 年で 5% 超の日が 88 日 (4 日に 1 日)、20% 前後の日も何度かある。BTC 用の損切り幅をそのまま使わない。
- **BTC で隠せない。** 相関 0.43〜0.50。BTC と逆に持っても半分ほどしか消えない。BTC が大きく下げた日に逆に上げることもある (2026-12-03)。
- **自分のチェーンの出来事が値段に効く。** NEAR Intents の事故、インフレ率の変更、ETF。Intents は ZEC など他のチェーンの資産の交換にも使われるので、他の銘柄の出来事が波及する可能性がある (推測。2026-06-04 は理由を確かめていない)。
- **インフレ率はまだ変わる。** 1.6% への引き下げは投票が通っただけで、チェーンの設定は 2.5% のまま。切り替わる時期は RPC の `max_inflation_rate` で確かめる。
- **Binance の刻みは値段の約 3.9bp。** Hyperliquid は 10 分の 1 (0.0001)。
- **国内に円の板が無い。** 円で持つ・円に戻す作りでは使えない。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 5) 桁まで。今の値段では 0.0001 ドル刻み。10 ドルを超えると 0.001 ドル刻み。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance と Bybit は 5 USDT 以上。

## 出典

一次情報 (すべて 2026-12-12 に確認):

- https://blog.nearone.org/announcement/2025/10/21/enhancing-near-tokenomics.html (5% → 2.5%、プロトコル 81)
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size

二次情報 (2026-12-12 に確認):

- https://thedefiant.io/news/blockchains/near-protocol-halving-upgrade-community-vote (2025 年の投票が基準に届かなかった件)
- https://www.theblock.co/news/defi/2026-11-03-near-governance-approves-token-issuance-432378 (HSP-029、1.6%)
- https://www.thecoinrepublic.com/2026/10/01/near-protocol-price-drops-as-3-8m-near-intents-hack-halts-swaps/ (NEAR Intents の事故)
- https://www.cryptotimes.io/2026/09/18/why-is-near-up-today-price-surges-30-on-confidential-perps/ (2026-09-17 の上げ)
- https://www.bankless.com/read/nears-intents-and-ai-bets-fuel-revival (Intents と AI)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (流通量と時価総額)

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages5.py`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (NEARUSDT と BTCUSDT の日足 366 本、出来事の日の日足)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/fundingRate`、`/fundingInfo`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Bybit: `https://api.bybit.com/v5/market/tickers`、`/instruments-info`、`/funding/history`
- OKX: `https://www.okx.com/api/v5/market/ticker`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/NEAR-USD`、`/stats`、`/ticker`
- NEAR の RPC: `POST https://free.rpc.fastnear.com` (`EXPERIMENTAL_protocol_config`)
- DefiLlama: `https://api.llama.fi/summary/dexs/near-intents`、`https://api.llama.fi/v2/chains`
- 国内: bitFlyer `https://api.bitflyer.com/v1/markets`、bitbank `https://api.bitbank.cc/v1/spot/pairs`、GMO コイン `https://api.coin.z.com/public/v1/symbols`、Coincheck `https://coincheck.com/api/exchange_status`、BitTrade `https://api-cloud.bittrade.co.jp/v1/common/symbols`

## 検証

2026-12-15: 別の目で確認。書いた担当とは別のスクリプト (`scripts/coin_verify_2026_12_15.py`、2026-12-15 10:39 UTC ごろ取得) と公開 API で測り直した。
- 合っていた: 直近 365 日のボラ (約 105%、普通の騰落率で計算)・BTC との相関 0.50・ベータ 1.09、365 日の高値 6.00 (2026-10-12)・安値 0.841 (2026-02-06)・期間の騰落 +53.4% (2025-12-11〜2026-12-11)、表の大きく動いた日の騰落率 (02-25・09-17・09-18・06-04・10-01・2025-10-10・12-03・12-04、日中の値も)、Hyperliquid funding の 90 日 年率約 10.5%・0.00125% ちょうどの時間 69%、Binance 90 日 約 6.3%、Binance の上下限 ±2% (`fundingInfo`)、Binance 先物の刻み 0.001・数量 1・最小 5 USDT、Hyperliquid の szDecimals 1・最大 10 倍、CoinGecko の流通 約 13.14 億、NEAR Intents の 30 日の出来高 (DefiLlama 約 51 億ドル、取得時刻の差の範囲)、国内 5 社に円の組が無いこと、RPC の `max_inflation_rate` = 1/40。
- 直した: RPC のプロトコルのバージョンが 88 → 89 に上がっていたので追記した (インフレ率は変わらず)。
- 確かめていない: インフレ率の経緯 (Near One・The Block の記事)、NEAR Intents の事故、AI の話、ETF。いずれも記事を開き直していない。12-12 の板・出来高の表 (1 回の取得なので取り直しても比べられない)。

