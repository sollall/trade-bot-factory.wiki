# WLD (World、旧 Worldcoin)

確認日: 2026-12-12 (実測値はすべて 2026-12-12 10:10〜10:18 UTC ごろに取得。日本時間では 2026-12-12 19:10〜19:18)

## ひとことで

- World (Tools for Humanity が始めた本人確認の仕組み) の通貨。虹彩を読み取る機械 (Orb) で「人間であること」を確かめた人に配る。
- 総量 100 億のうち流通は約 38%。毎日約 290 万 WLD が解けていき、2038 年ごろまで続く (2026-12-15 検証で補足: 公式のホワイトペーパーでは、チームと投資家の分 (1 日 約 130 万) は 2028-07 末までにほぼ終わる。2038 年まで続くのはコミュニティの分)。虹彩のデータの扱いで、いくつもの国が止めている。
- この 5 銘柄の中でいちばん荒い (直近 1 年で 5% 超の日が 116 日、10% 超が 41 日)。funding は直近 30 日、どの場でもほぼずっとマイナス (売りが払う側)。

## 何のための通貨か

- **本人確認への配布。** Orb で確認した人 (World ID) に配る。配布の分は「コミュニティ」の枠から出る。
- **配分。** コミュニティ 75%、Tools for Humanity の投資家 13.5%、最初の開発チーム 9.8%、Tools for Humanity の予備 1.7% (2023-07 の発表、[CoinDesk](https://www.coindesk.com/business/2023/07/24/worldcoin-release-tokenomics-report-geofenced-for-some-countries/)、二次情報)。
  - **2026-12-15 検証で追記 (一次情報):** 公式のホワイトペーパーでは、いまの配分 (2025-04-28 時点) はコミュニティ 75%、チーム 11.1%、投資家 13.6%、予備 0.3%。発行以来、25% の中 (チーム・投資家・予備) で入れ替えがあった、と書いている。コミュニティの 75 億の解除は、開始時 5 億、最初の 3 年で 35 億、4〜6 年目で 17.5 億 (1 日 約 160 万)、7〜9 年目で 8.75 億、10〜15 年目で 8.75 億 (各期間は毎日同じ量)。チームと投資家の分は 12 か月のロックのあと、約 80% が 48 か月、約 20% が 24 か月で直線的に解け、2028-07 末までにほぼ終わる。100 億を超える追加発行は早くても 2038-07-24 からで、上限は年 1.5% (初期値は 0%)。[World Whitepaper: Tokenomics](https://whitepaper.world.org/tokenomics) (確認日 2026-12-15。版は 2026-03-24)
- **供給と解除。** 2023-07-24 の開始時に 5 億を解除し、残りの 95 億は毎日少しずつ解ける。最後は開始から 15 年後 (2038 年ごろ)。2026-04-10 時点で 49 億 (49%) が解除済み ([The Block 2026-04-10](https://www.theblock.co/news/business/2026-04-10-world-decreasing-wld-token-unlock-rate-by-over-40-starting-in-july-397069)、二次情報)。
  - 2026-07-24 から毎日の解除を合計で 43% 減らした。コミュニティの分は 1 日 160 万、投資家とチームの分は 1 日 130 万 (合わせて約 290 万 WLD/日) (同じ記事)。今の値段 (約 0.20 ドル) で 1 日 約 58 万ドル。
  - 2024-07 に、チームと投資家の分の 80% の解除期間を 3 年から 5 年に延ばしている ([The Block](https://www.theblock.co/amp/post/305632/worldcoin-token-jumps-20-with-unlock-for-early-contributors-starting-next-week-period-extended)、二次情報)。
  - Ethereum 上の `totalSupply` は 100 億 WLD (実測)。CoinGecko の流通は約 38.3 億 (38%)、時価総額 約 7.7 億ドル (二次情報)。「解除済み」と「流通」の差は、財団などが持っていて市場に出ていない分 (推測)。
- **大口。** 米国の上場会社 Eightco が供給の約 8.4% を持つと報じられた (2026-06、[Invezz](https://invezz.com/news/2026/06/15/worldcoin-price-jumps-22-on-eightco-stake-and-openai-ipo/)、二次情報)。2023 年の開始時は、流通の多くが値付け役 (マーケットメイカー) への貸し出しだった ([Decrypt](https://decrypt.co/149865/worldcoin-tokenomics-at-launch-supply-market-maker-loans)、二次情報)。いまの貸し出しの量は未確認。
- **各国の規制 (虹彩のデータ)。** 止められた・消去を命じられた主な例 (すべて報道、二次情報。コロンビアとタイは本文を読んだ。ほかは見出しと検索結果の要約で確認):

| 国 | 時期 | 内容 |
|---|---|---|
| スペイン | 2024-03 | データ保護庁が一時停止を命令。2026-02-16 には再開の計画に警告 ([Digital Policy Alert](https://digitalpolicyalert.org/event/37801-spanish-data-protection-agency-issued-a-warning-to-tools-for-humanity-concerning-the-resumption-of-operations-in-spain-for-the-world-project)) |
| ポルトガル | 2024-03 | 90 日の収集停止 ([TechCrunch](https://techcrunch.com/2024/03/26/worldcoin-portugal-ban)) |
| インドネシア | 2025-05 | 登録を停止。同じ月にケニアでもデータの消去を求める判断 ([Biometric Update](https://www.biometricupdate.com/202505/indonesia-suspends-world-kenya-says-delete-biometric-data)) |
| コロンビア | 2025-10-17 | 監督官庁が活動の即時かつ最終的な停止を命令。World は不服を申し立て ([heise](https://heise.de/-10789212)) |
| フィリピン | 2025-10 | プライバシー委員会がデータの処理の停止を命令 ([Biometric Update](https://www.biometricupdate.com/202510/philippines-privacy-authority-orders-halt-to-world-biometrics-processing)) |
| タイ | 2025-11 | 収集の停止と約 120 万人分のデータの消去を命令 ([Biometric Update](https://www.biometricupdate.com/202511/thailand-shuts-down-world-iris-scanning-operation-orders-deletion-of-biometrics)) |

  - ドイツの監督官庁も 2024-12 にデータの消去を命じている ([Euronews](https://www.euronews.com/next/2024/12/19/german-watchdog-orders-sam-altmans-biometric-id-project-world-to-delete-data))。
  - 2026 年に新しく止められた国は、見つけられなかった (未確認)。
  - 規制の知らせの日の値動きは測っていない (未確認)。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 先物 WLDUSDT | 約 2.15 億 WLD (約 4,320 万 USDT) | 0.0001 USDT (約 5bp) | 価格 0.0001 / 数量 1 / 最小約定代金 5 USDT |
| OKX 先物 WLD-USDT-SWAP | 約 1.17 億 WLD (1 枚 = 1 WLD) | 0.0001 USDT | 価格 0.0001 / 数量 1 枚 |
| Bybit 先物 WLDUSDT | 約 7,320 万 WLD (約 1,470 万 USDT) | 0.0001 USDT | 価格 0.0001 / 数量 0.1 / 最小 5 USDT |
| Binance 現物 WLDUSDT | 約 3,150 万 WLD (約 633 万 USDT) | 0.0001 USDT (約 5bp) | 価格 0.0001 / 数量 0.1 / 最小約定代金 5 USDT |
| Hyperliquid WLD perp | 約 1,830 万 WLD (約 369 万 USD) | 0.00001 USD (約 0.5bp) | 価格は有効数字 5 桁・小数 5 桁まで (今の値段では 0.00001) / 数量 0.1 WLD / 最大レバレッジ 10 倍 |
| OKX 現物 WLD-USDT | 約 1,160 万 WLD (約 234 万 USDT) | 0.0001 USDT | 未取得 |
| Coinbase 現物 WLD-USD | 約 198 万 WLD | 0.0002 USD (約 10bp) | 価格 0.0001 / 数量 0.01 |

- 取得時の価格は約 0.20 ドル。
- 建玉: Binance 先物 約 2.04 億 WLD (約 4,090 万 USDT)、Bybit 約 2,650 万 USDT、Hyperliquid 約 1.01 億 WLD (約 2,030 万ドル)。建玉が 1 日の代金とほぼ同じ大きさで、ほかの銘柄より建玉が重い。
- Hyperliquid の板は上位 20 段の合計で買い 約 9 万 / 売り 約 18 万ドル (1 回の取得)。
- Hyperliquid の現物の `UWLD` は 24h の出来高ゼロ。
- Binance では先物の代金が現物の約 6.8 倍。
- Binance 現物 WLDUSDT の直近 30 日の平均は 1 日あたり約 1,150 万 USDT。直近 90 日では平日が平均 3,100 万、土日が 2,980 万 USDT で、週末もほとんど薄くならない (比 0.96)。90 日の平均は 9〜10 月の多い時期を含む。
- 国内: 調べた 5 社 (bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade) の公開 API に円建ての組は無い (2026-12-12 に確認)。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/openInterest`、Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`、OKX `https://www.okx.com/api/v5/market/ticker`・`/public/instruments`、Coinbase Exchange `https://api.exchange.coinbase.com/products/WLD-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`spotMetaAndAssetCtxs`・`l2Book`)

## 値動きの癖 (実測)

Binance 現物 WLDUSDT の日足終値 (UTC 0 時区切り、2025-12-11〜2026-12-11) から計算。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 106% | 5 日 | 0.75 | 0.90 |
| 直近 90 日 | 約 116% | 31 日 | 0.57 | 1.12 |
| 直近 365 日 | 約 122% | 116 日 (10% 超は 41 日) | 0.47 | 1.21 |

- 直近 30 日は 2026-12 初めの急落 (BTC が 12-03 に -10.3%、12-04 に -13.9%) を含む。WLD は 12-04 に -18.9% で、この日に 365 日の安値 0.1699 USDT を付けた。30 日の相関が高いのはこの急落のせい。
- 直近 365 日の高値は 0.7229 USDT (2026-06-17)。期間の始めから終わりで -66.0%、終値での最大の下げは -71.7%。
- **2026-06 の急騰と急落。** 06-01 +25.0% (BTC -3.1%)、06-03 +41.6% (BTC -3.9%)、06-06 -21.9% (BTC -0.3%)、06-15 +12.2%。著名な投資家の強気の発言、OpenAI の上場の話題、Eightco の保有の公表が重なったと報じられた ([Invezz](https://invezz.com/news/2026/06/15/worldcoin-price-jumps-22-on-eightco-stake-and-openai-ipo/)、二次情報)。BTC と逆向きに 40% 動く日がある。
- 解除を減らした 2026-07-24 は -8.9% (BTC -1.5%)。発表 (04-10) から 3 か月あとなので、この日の動きとの関係は分からない。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 4.7%、土日 4.0%。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (Hyperliquid は 1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (Hyperliquid は 2026-09-13 11:00〜2026-12-12 10:00 UTC の 2,160 回、Binance は 2026-09-13 16:00〜2026-12-12 08:00 UTC の 270 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | -0.00036% | 約 -3.2% | 41% |
| | 直近 30 日 | -0.00290% | 約 -25.4% | 85% |
| | 直近 7 日 | -0.00349% | 約 -30.6% | 95% |
| Binance 先物 (8 時間ごと) | 直近 90 日 | -0.00810% | 約 -8.9% | 54% |
| | 直近 30 日 | -0.02568% | 約 -28.1% | 96% |
| | 直近 7 日 | -0.03426% | 約 -37.5% | 100% |

- **Binance は直近 7 日の 21 回すべてがマイナス**、30 日でも 96%。Bybit 先物も直近 30 日が年率約 -31.7% (マイナス 96%)、7 日は 100%。場をまたいで同じ向き。
- Hyperliquid で金利分ちょうど (0.00125%/時) だった時間は 41% だけで、ほかの銘柄より少ない。
- Binance の上下限は 1 回あたり ±2% (`fundingInfo`)。90 日の最小は -0.081%/回。
- **マイナスが続く理由の手がかり** (どれも推測。確かめていない):
  - 毎日約 290 万 WLD が解ける。受け取る側 (配布を受けた人、投資家、チーム) が値下がりに備えて先物で売っておくと、売りの持ち高が積み上がる。
  - 建玉が 1 日の代金と同じくらい大きい。売りの持ち高が長く置かれている形。
  - 規制の知らせや解除で下げる、と見る売りが多い。
  - 2023 年の開始時は値付け役への貸し出しが多かった (報道)。いまも貸し出しがあり、その分を先物で売って値動きを消している可能性があるが、未確認。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`、Bybit `GET https://api.bybit.com/v5/market/funding/history`

## bot で扱うときの注意

- **売りで持ち続けると費用が大きい。** 直近は年率 -30〜-40% (売りが払う)。買いで持つと受け取る側だが、値下がりの方が大きいことが多い (直近 1 年で -66%)。
- **毎日の解除。** 1 日約 290 万 WLD (約 58 万ドル) が出てくる。決まった日の大きな解除は無い。
- **荒さ。** 1 年で 10% 超の日が 41 日 (約 9 日に 1 日)。BTC と逆向きに 40% 動いた日もある。BTC 用の損切り幅は使えない。
- **規制の知らせ。** 国ごとの停止は予告なしに出る。日付が読めない。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 5) 桁まで。今の値段 (約 0.20 ドル) では 0.00001 ドル刻み (約 0.5bp)。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance と Bybit は 5 USDT 以上。

## 出典

一次情報 (すべて 2026-12-12 に確認):

- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size
- World の公式の配分と解除の文書は取得できなかった (`world.org` の旧ページは 404、ホワイトペーパーの目次ページに数字なし)。下の報道で確認した。

二次情報 (2026-12-12 に確認):

- https://www.theblock.co/news/business/2026-04-10-world-decreasing-wld-token-unlock-rate-by-over-40-starting-in-july-397069 (解除の減速、解除済みの量)
- https://www.theblock.co/amp/post/305632/worldcoin-token-jumps-20-with-unlock-for-early-contributors-starting-next-week-period-extended (2024-07 の解除期間の延長)
- https://www.coindesk.com/business/2023/07/24/worldcoin-release-tokenomics-report-geofenced-for-some-countries/ (配分)
- https://decrypt.co/149865/worldcoin-tokenomics-at-launch-supply-market-maker-loans (開始時の貸し出し)
- https://invezz.com/news/2026/06/15/worldcoin-price-jumps-22-on-eightco-stake-and-openai-ipo/ (2026-06 の急騰、Eightco)
- 規制: 上の表の各リンク、https://www.euronews.com/next/2024/12/19/german-watchdog-orders-sam-altmans-biometric-id-project-world-to-delete-data
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (流通量と時価総額)

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages6.py`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (WLDUSDT と BTCUSDT の日足 366 本、出来事の日の日足)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/openInterest`、`/fundingRate`、`/fundingInfo`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`spotMetaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Bybit: `https://api.bybit.com/v5/market/tickers`、`/instruments-info`、`/funding/history`
- OKX: `https://www.okx.com/api/v5/market/ticker`、`/public/instruments`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/WLD-USD`、`/stats`、`/ticker`
- Ethereum の公開 RPC `https://ethereum-rpc.publicnode.com` (WLD の `totalSupply`)
- 国内 5 社の銘柄一覧 (bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade の公開 API)

## 検証

2026-12-15: 別の目で確認。書いた担当とは別のスクリプト (`scripts/coin_verify_2026_12_15.py`、2026-12-15 10:39 UTC ごろ取得) と公開 API・公式のホワイトペーパーで取り直した。
- 合っていた: 直近 365 日 (〜2026-12-11) の高値 0.7229 (2026-06-17)・安値 0.1699 (2026-12-04)・期間の騰落 −66.0%・5% 超 116 日・10% 超 41 日、06-03 +41.6%・06-06 −21.9%・07-24 −8.9%・12-04 −18.9%。BTC との相関 0.47・ベータ 1.20 (直近 365 日)。Ethereum 上の `totalSupply` 100 億。CoinGecko の流通 約 38.3 億・時価総額 約 7.4 億ドル。Hyperliquid の最大 10 倍。Binance 先物は 8 時間ごと・上下限 ±2%。funding はどの場もマイナス寄り (Hyperliquid の 30 日 年率 −22.8%・マイナス 85%、90 日 −3.5%・42%、Binance の 90 日 −9.2%・54%) で、本文と時点差の範囲で合う。コミュニティの解除が 2026-07-24 から 1 日 約 160 万になるのは、ホワイトペーパーの解除表 (4〜6 年目で 17.5 億) と合う。
- 直した: 配分を、2023 年の報道の値に加えて、ホワイトペーパーのいまの値 (チーム 11.1%・投資家 13.6%・予備 0.3%) と解除表・追加発行の条件で補った。「2038 年ごろまで続く」に、チームと投資家の分は 2028-07 末までと補足。
- 未確認のまま: チームと投資家の 1 日 約 130 万 (報道)、解除済み 49 億 (2026-04 の報道)、Eightco の保有、各国の規制の表 (報道で、取り直していない)、板と 24h の代金 (1 回の取得)。
