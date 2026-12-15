# XRP

確認日: 2026-12-10 (実測値はすべて 2026-12-09 21:51〜21:55 UTC ごろに取得。日本時間では 2026-12-10 06:51〜06:55)。2026-12-15 に追記 (「2026-12-15 追記」と書いた箇所。その実測値は 2026-12-14 22:17〜22:24 UTC ごろ、日本時間 12-15 07:17〜07:24 に取得)

## ひとことで

- XRP Ledger というチェーンの通貨。売買は多く、Binance の先物だけで 1 日約 7 億 USDT (取得時の 24 時間)。ほかの通貨との順位は未確認。
- 値動きは BTC にかなり強く連動する (日足の相関 0.85〜0.87、ベータ 1 前後)。BTC より荒い。直近 1 年で日中の高値 2.42 から直近の終値 0.79 USDT まで約 -67%。
- Hyperliquid の perp の funding は、直近 30 日は売り持ちが払う時間が半分近くあり、平均はほぼ 0。
- **2026-12-15 追記:** 総量は約 999.86 億 XRP で、増えない (手数料の分だけ少しずつ減る)。流通は約 637 億で、残りの多くは Ripple 社のエスクローにあり、毎月 10 億ずつ解ける仕組み。値段は訴訟の節目で 1 日に数十 % 動いてきた (2020-12-23 に −41.6%、2023-07-13 に +73.1%、実測)。取引所への送金は宛先タグが要る。

## 何のための通貨か

- XRP Ledger は「事業向けに作られた分散型の公開ブロックチェーン」と公式サイトは説明している。用途として送金とトークン化を挙げる。[xrpl.org: About](https://xrpl.org/about/)
- XRP はこのチェーンの通貨。[xrpl.org: What is XRP](https://xrpl.org/docs/introduction/what-is-xrp)
- 採掘はしない。バリデーターが合意をとる方式で、3〜5 秒ごとに取引の順番と結果を確定させる。[xrpl.org: About](https://xrpl.org/about/)
- 作られたときに 1,000 億 XRP があり、2012 年に 800 億が Ripple 社に渡された。2017 年に 550 億をエスクロー (時間で解ける預け) に入れた。[xrpl.org: What is XRP](https://xrpl.org/docs/introduction/what-is-xrp) 今の流通量・エスクローの残りは未確認。
- 最小単位 (drop) や、口座を作るのに要る最低残高 (reserve) は、このページでは一次情報で確かめていない (未確認)。

### 供給・エスクロー・口座の決まり (2026-12-15 追記)

取得は 2026-12-14 22:17〜22:24 UTC (日本時間 12-15 07:17〜07:24)。BTC は約 46,300 ドルで、12-03・12-04 の急落の 10 日後。上で未確認としていた項目を埋めた。

- **総量は 99,985,516,549 XRP** (XRP Ledger の公開サーバーの `ledger`、`total_coins`)。最初の 1,000 億から約 1,448 万 XRP 減っている。取引の手数料は誰にも渡らず消える作りで ([xrpl.org: Reserves](https://xrpl.org/docs/concepts/accounts/reserves) に「手数料は送り手の残高から消える」とある)、その累計に当たる。新しく発行する仕組みは無い。
- **流通は約 637.5 億 XRP、時価総額は約 482 億ドル (6 位)** (CoinGecko、二次情報)。総量との差は約 362 億 XRP。この全部がエスクローかどうかは確かめていない (**未確認**)。
- **エスクロー。** Ripple 社は 2017 年に 550 億 XRP を台帳の上のエスクローに入れ、毎月 10 億ずつ解ける形にした ([Ripple の発表](https://ripple.com/insights/ripple-escrows-55-billion-xrp-for-supply-predictability/))。使わなかった分は列の後ろに入れ直すので、当初の 55 か月では終わらず、いまも続いている (報道。入れ直しは月に平均 8 億前後、期限は 2029 年まで延びているとの記事がある。[Cointelegraph](https://cointelegraph.com/magazine/ripple-escrow-reporting-creative-accounting-or-much-ado-about-nothing)、[crypto.news](https://crypto.news/how-ripples-xrp-escrow-works-monthly-unlock-explained/)。検索結果の要約で確認)。
  - 「毎月 10 億が解ける」は「毎月 10 億が売られる」ではない。実際に市場に出る量は月ごとに違い、このページでは測っていない (**未確認**)。エスクローのいまの残高も、台帳から自分では数えていない (**未確認**)。
- **最小単位。** 手数料の基準は 10 drops = 0.00001 XRP (`server_info` の `base_fee_xrp` と `fee` の `base_fee`)。つまり 1 XRP = 100 万 drops。取得時は混んでおらず、最低の 10 drops で通る状態だった。
- **口座の最低残高 (reserve)。** 口座 1 つにつき 1 XRP、持ち物 (注文・トラストラインなど) 1 つにつき 0.2 XRP が動かせなくなる (xrpl.org の上のページ。公開サーバーの `server_info` も同じ値)。額はバリデーターの投票で変わる。口座を消すと一部は戻る。
- **宛先タグ。** 取引所は 1 つのアドレスで多くの客の入金を受けるので、誰の入金かを宛先タグ (destination tag) で見分ける。タグが無いと、誰に付けるか分からず、人手での対応になる ([xrpl.org: Source and Destination Tags](https://xrpl.org/docs/concepts/transactions/source-and-destination-tags))。
- **チェーンが止まった例。** 2025-02-04 に、ブロックの生産が約 64 分止まり、自然に戻った。資産は失われていない (報道。[The Block](https://www.theblock.co/news/ecosystems/2025-02-05-xrp-ledger-halt-338980)、[Cointelegraph](https://cointelegraph.com/news/ripple-xrp-ledger-online-hour-network-halt)。検索結果の要約で確認)。その日の XRP は −6.4% (BTC は −3.5%。Binance 現物、実測)。ほかの停止は探していない。
- Ripple のステーブルコイン RLUSD (XRP Ledger の上に約 7.4 億ドル) は [[ステーブルコインの比較]]。米国の現物 ETF と訴訟の終わり方は [[銘柄の特徴の比較]] の表 2。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 先物 XRPUSDT | 約 8.7 億 XRP (約 7.0 億 USDT) | 0.0001 USDT (約 1.2bp) | 価格 0.0001 / 数量 0.1 / 最小約定代金 5 USDT |
| Binance 現物 XRPUSDT | 約 1.5 億 XRP (約 1.2 億 USDT) | 0.0001 USDT (約 1.2bp) | 価格 0.0001 / 数量 0.1 / 最小約定代金 5 USDT |
| Coinbase 現物 XRP-USD | 約 1.5 億 XRP | 0.0001〜0.0002 USD | 価格 0.0001 / 数量 0.000001 |
| Hyperliquid XRP perp | 約 6,030 万 XRP (約 4,860 万 USD) | 0.00002〜0.0001 USD (約 0.3〜1.2bp、2 回の取得) | 価格は有効数字 5 桁・小数 6 桁まで (今の値段では 0.00001) / 数量 1 XRP / 最大レバレッジ 20 倍 |

- 取得時の価格は約 0.815 ドル。
- Hyperliquid の XRP perp の建玉は約 7,150 万 XRP (約 5,800 万ドル)。板の上位 20 段の合計は片側 9〜23 万ドル (2 回の取得)。
- **Binance の価格の刻みが粗い。** 0.0001 USDT は今の値段の約 1.2bp。最良気配の幅はこれより狭くならない。
- Binance 現物 XRPUSDT の直近 30 日の平均は 1 日あたり約 1.35 億 USDT。直近 90 日では平日が平均 1.85 億、土日が 1.12 億 USDT で、週末は約 4 割薄い。
- 国内の取引所での扱いは未確認。 (2026-12-15 追記: 調べた 5 社すべてにある。下の「ほかの場と国内」)
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`、Coinbase Exchange `https://api.exchange.coinbase.com/products/XRP-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`l2Book`)

### ほかの場と国内 (2026-12-15 追記)

取得は 2026-12-14 22:17〜22:24 UTC。価格は約 0.757 ドル。

| 場 | 24h の代金 | 建玉 | 刻み・最小・そのほか |
|---|---|---|---|
| Binance 先物 XRPUSDT | 約 4.1 億 USDT (約 5.3 億 XRP) | 約 2.45 億 XRP (約 1.85 億ドル) | (上の表) |
| Bybit 先物 XRPUSDT | 約 2.0 億 USDT | 約 1.27 億ドル | 価格 0.0001 / 数量 0.1 XRP / 最小 5 USDT / 最大 100 倍 |
| OKX 先物 XRP-USDT-SWAP | 約 1.98 億 XRP (約 1.5 億ドル) | 約 5,430 万ドル | 価格 0.0001 / 1 枚 = 100 XRP、最小 0.01 枚 (1 XRP) / 最大 100 倍 |
| Binance 現物 XRPUSDT | 約 6,600 万 USDT | — | (上の表) |
| Coinbase XRP-USD | 約 5,280 万 XRP (約 4,000 万ドル) | — | (上の表) |
| Hyperliquid XRP perp | 約 3,180 万ドル | 約 9,190 万 XRP (約 6,960 万ドル) | (上の表) |
| OKX 現物 / Bybit 現物 | 約 1,640 万 / 約 1,420 万 USDT | — | Bybit 現物は価格 0.0001 / 数量 0.01 XRP |
| Kraken XRP/USD | 約 2,160 万 XRP (約 1,630 万ドル) | — | 最良気配 0.75634 / 0.75635 (約 0.1bp) |
| GMO コイン (レバレッジ) XRP_JPY | 約 1,580 万 XRP (約 19 億円、約 1,200 万ドル) | — | 最良気配 122.342 / 122.375 円 |
| bitbank XRP/JPY | 約 352 万 XRP (約 4.3 億円、約 270 万ドル) | — | 最良気配 122.527 / 122.528 円 (約 0.1bp) |
| GMO コイン (現物) XRP | 約 337 万 XRP | — | 最良気配 122.436 / 122.461 円 |
| bitFlyer XRP_JPY | 約 78 万 XRP (約 0.95 億円) | — | 最良気配 122.31 / 122.45 円 (約 11bp) |

- **上で未確認だった国内の扱い:** 調べた 5 社 (bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade) の公開 API すべてに円建ての XRP がある。bitbank は 1 日 約 4.3 億円で、気配の幅は海外の大きな場と同じくらい細かい。bitFlyer は薄く、幅が約 11bp ある。円換算は ECB の参考レート 1 ドル = 161.87 円 (2026-12-14)。
- **Kraken は Binance より刻みが細かい。** Binance・Bybit・OKX の刻み 0.0001 は約 1.3bp。Kraken の最良気配の幅は 0.00001 ドル (約 0.1bp) だった。
- **中値から ±0.1% の中にある指値の合計 (1 回の取得):** Binance 先物は買い 約 65 万 / 売り 約 76 万ドル、Binance 現物は 約 54 万 / 約 78 万ドル、Hyperliquid は 約 7.8 万 / 約 26 万ドル (API が返す片側 20 段の中での値)。
- 出典 (公開 API): Binance 先物 `/fapi/v1/ticker/24hr`・`/openInterest`・`/depth`、Bybit `/v5/market/tickers`・`/instruments-info`、OKX `/api/v5/market/ticker`・`/public/open-interest`・`/public/instruments`、Kraken `/0/public/Ticker`、bitbank `https://public.bitbank.cc/xrp_jpy/ticker`、GMO コイン `/public/v1/ticker`・`/symbols`、bitFlyer `/v1/ticker`・`/v1/markets`、Coincheck `/api/rate/all`、BitTrade `/v1/common/symbols`

## 値動きの癖 (実測)

Binance 現物 XRPUSDT の日足終値 (UTC 0 時区切り、2025-12-08〜2026-12-08) から計算。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 79% | 5 日 | 0.87 | 0.87 |
| 直近 90 日 | 約 68% | 12 日 | 0.85 | 1.03 |
| 直近 365 日 | 約 64% | 32 日 | 0.86 | 1.17 |

- 直近 365 日の高値は 2.4172 USDT (2026-01-06)、安値は 0.6461 USDT (2026-12-04)。期間の始めから終わりで -62%。
- 大きく動いた日: 2026-02-05 に -19.7% (BTC -14.0%)、翌 02-06 に +21.0% (BTC +12.2%)。2026-12-04 に -13.5% (BTC -13.9%)。BTC の大きな日にそのまま、またはそれ以上に動く。
- BTC が小さく動いた日に大きく動くこともある: 2026-08-20・08-21 にそれぞれ +14.7% (BTC +5.3%・+7.3%)、2026-09-15 に -9.8% (BTC -3.3%)。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 2.6%、土日 1.7%。

### 長い目で見た値動きと過去の出来事 (2026-12-15 追記)

Binance 現物 XRPUSDT の日足 (最初の足は 2018-05-04)。騰落率は終値どうし、「日中」は前日の終値から見たその日の安値・高値。かっこ内は同じ日の BTC。

- **高値は 3.6607 USDT (2025-07-18)。いまはそこから −79%。** 年ごとの騰落率は 2019 年 −45%、2020 年 +14%、2021 年 +278%、2022 年 −59%、2023 年 +82%、2024 年 +239%、2025 年 −12%、2026 年は 12-14 まで −59%。

| 日付 (UTC) | 出来事 | XRP | 出典 |
|---|---|---|---|
| 2020-12-22・23 | 米 SEC が Ripple 社と役員 2 人を提訴 (「登録の無い証券の募集で 13 億ドル超を集めた」) | −13.2% (+4.8%)、**−41.6% (−2.4%)**。12-23 の日中の安値 −52.6% | [SEC の発表 2020-338](https://www.sec.gov/newsroom/press-releases/2020-338) (一次) |
| 2021-01 | Coinbase などが XRP の売買を止めた | — | [The Block](https://www.theblock.co/news/business/2023-07-13-coinbase-will-re-enable-trading-for-xrp-after-mixed-court-ruling-239522) (二次。止めた日は記事で食い違い、未確認) |
| 2021-01-30 → 02-01 | 理由は確かめていない | +56.8% (0.0%) のあと 02-01 に −25.0% (+1.3%) | 実測 |
| 2021-05-19 | 暗号資産全体の急落 | −33.5% (−14.4%)。日中の安値 −46.5% | [Decrypt](https://decrypt.co/344676/9-biggest-bitcoin-crashes-history) (二次) |
| 2023-07-13 | 地裁の判断 (取引所を通じた一般向けの販売は証券の募集に当たらない、機関投資家向けは当たる)。Coinbase・Kraken などが売買を再開 | **+73.1% (+3.5%)**。日中の高値 +99.2% | The Block (上)、[Fortune](https://fortune.com/crypto/2023/07/13/coinbase-kraken-bitstamp-gemini-xrp-relisting-ripple-decision/) (二次。検索結果の要約で確認) |
| 2024-11-12・12-02 | 理由は確かめていない | +13.4% (−0.8%)、+18.8% (−1.4%) | 実測 |
| 2025-03-02・03 | 理由は確かめていない | +34.1% (+9.5%)、翌日 −18.8% (−8.5%) | 実測 |
| 2025-10-10 | 市場全体の急落 (約 190 億ドルの清算、[[Hyperliquid]]) | −15.4% (−7.3%)。**日中の安値 −55.2%** | 実測 (下) |
| 2026-12-04 | 市場全体の急落 | −13.5% (−13.9%)。日中の安値 −24.0% | 実測 |

- **訴訟の節目では BTC と関係なく動く。** 提訴の翌日は BTC が −2.4% の日に −41.6%、判断の日は BTC +3.5% の日に +73.1%。直近 1 年の相関 0.86 は、こういう材料が無かった期間の値。訴訟そのものは 2025-08 に終わっている ([[銘柄の特徴の比較]])。
- **2025-10-10 の下ひげ。** Binance 現物の 1 分足で、20:30 UTC の 2.6966 から 21:21 UTC に 1.2543 まで付けた (前日の終値から −55.2%)。Binance 先物の安値は 1.1792 (−57.9%)、Hyperliquid の perp は 1.175 (−58.1%)。BTC の安値は −16〜17%。終値は −15% まで戻った。
- 大きい上げの翌日に大きい下げが来た例が 2 回ある (2021-01-30 → 02-01、2025-03-02 → 03-03)。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (2026-09-10 22:00〜2026-12-09 21:00 UTC。Hyperliquid は 2,160 回、Binance は 270 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | 0.00073% | 約 6.4% | 20% |
| | 直近 30 日 | -0.00005% | 約 -0.4% | 45% |
| | 直近 7 日 | -0.00058% | 約 -5.1% | 62% |
| Binance 先物 (8 時間ごと) | 直近 90 日 | 0.00382% | 約 4.2% | 26% |
| | 直近 30 日 | 0.00194% | 約 2.1% | 36% |
| | 直近 7 日 | -0.00087% | 約 -0.9% | 52% |

- Hyperliquid でちょうど 0.00125%/時 (金利分だけ) だったのは全体の 57%。BTC (63%) より少なく、下げ局面でマイナスに振れる時間が多い。90 日の最大は +0.0093%/時、最小は -0.0038%/時。
- 直近 30 日は最大でも 0.00125%/時で、上に振れた時間がない。直近 7 日は売り持ちが払う側。
- Binance の XRPUSDT は 8 時間ごとの受け払い。上下限は 1 回あたり ±0.375% (`fundingInfo`)。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`

### Bybit を足した比較 (2026-12-15 追記)

実測 (2026-09-15〜2026-12-14 の 90 日、Bybit は 8 時間ごとで 270 回)。年率は「期間の率の合計 ÷ 日数 × 365」。

| 場 | 直近 90 日 (年率 / マイナスの割合) | 直近 30 日 | 直近 7 日 |
|---|---|---|---|
| Bybit 先物 (8 時間ごと) | +2.3% / 35% | −0.1% / 49% | 0.0% / 38% |

- Bybit も直近 30 日は平均がほぼ 0 で、上の Hyperliquid・Binance と同じ形。90 日の最小は 1 回 −0.0246%。
- 上下限は Bybit ±0.5%、OKX ±0.75% (どちらも 8 時間ごとの 1 回あたり)。場どうしの差の比べ方は [[fundingの比較]]。
- 出典: Bybit `/v5/market/funding/history`・`/instruments-info`、OKX `/api/v5/public/funding-rate`

## bot で扱うときの注意

- **ほぼ「荒い BTC」。** 相関 0.85 前後、ベータ 1 前後なので、BTC と同時に持つと同じ向きの賭けが重なる。分散のつもりで足しても分散にならない。
- **Binance は刻みが値段に比べて粗い。** 0.0001 USDT が約 1.2bp。値段がさらに下がると、刻み 1 つの比率はもっと大きくなる。Hyperliquid の perp は 0.00001 ドル刻みで細かい。
- **funding の向きが変わりやすい。** 直近 7 日は両方の場でマイナス。「買い持ちが払う」前提を置かない。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 6) 桁まで。1 ドル未満では有効数字 5 桁が効いて 0.00001 ドル刻み、1 ドル以上 10 ドル未満では 0.0001 ドル刻み。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **数量は整数 (Hyperliquid)。** szDecimals が 0 なので 1 XRP 単位。
- **最大レバレッジは 20 倍** (Hyperliquid、公開 API `meta` の値)。
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance は 5 USDT 以上。
- **送金は速い。** チェーン上は 3〜5 秒で確定する (上の公式の説明)。ただし取引所ごとの入出金の処理時間は未確認。

### 2026-12-15 追記

- **取引所に送るときは宛先タグを付ける。** Bitget と KuCoin の公開 API では、XRP の入出金に「タグが要る」の印が付いている。タグを落とすと自動では入金にならない (上の xrpl.org の説明)。場の間で資金を動かす処理は、アドレスとタグを組で持つ。
- **入金は速いが、場ごとに待つ数が違う。** Bitget は入金 10 承認・出金の手数料 0.2 XRP、KuCoin は 12 承認・手数料 0.3 XRP (公開 API、2026-12-14)。台帳は数秒で確定するので、待ちは 1 分前後の計算になる。Binance・Bybit・OKX の値は鍵が要るので見ていない。
- **自分の口座を台帳に作るなら 1 XRP は動かせない。** 注文やトラストラインを持つと 1 つにつき 0.2 XRP 増える (上の reserve)。
- **ニュースで 1 日に数十 % 動いた履歴がある。** 訴訟の節目の 2 回は、BTC がほとんど動かない日だった。BTC との相関から決めたヘッジは、こういう日には効かない。
- **急落のときの下ひげは BTC の 3 倍以上。** 2025-10-10 は日中に −55% (BTC は −16%)。逆指値の損切りはこういう値で約定しうる。
- **国内の板も使える厚さがある。** bitbank の XRP/JPY は 1 日 約 4.3 億円。ただし円建てなので、海外の場と比べるときは為替が入る ([[BTC]] の「場ごとに建値が違う」)。
- **エスクローの解除は毎月ある。** 解ける量 (10 億 XRP) は決まっているが、市場に出る分は月で違う。解除の日付と、その日の値動きは、このページでは確かめていない (**未確認**)。

## 出典

一次情報 (すべて 2026-12-10 に確認):

- https://xrpl.org/about/
- https://xrpl.org/docs/introduction/what-is-xrp
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages3.py`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (XRPUSDT と BTCUSDT の日足 366 本)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/fundingRate`、`/fundingInfo`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/XRP-USD`、`/stats`、`/ticker`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`)

### 2026-12-15 の追記の出典

一次情報 (2026-12-15 に確認):

- https://xrpl.org/docs/concepts/accounts/reserves (reserve は口座 1 XRP・持ち物 1 つ 0.2 XRP。手数料は消える)
- https://xrpl.org/docs/concepts/transactions/source-and-destination-tags (宛先タグ)
- https://ripple.com/insights/ripple-escrows-55-billion-xrp-for-supply-predictability/ (550 億 XRP のエスクロー、毎月 10 億。検索結果の要約で確認)
- https://www.sec.gov/newsroom/press-releases/2020-338 (2020-12-22 の提訴)
- XRP Ledger の公開サーバー `https://s1.ripple.com:51234/`・`https://xrplcluster.com/` (`server_info`、`ledger`、`fee`)

二次情報 (2026-12-15 に確認。どれも検索結果の要約で確認し、本文は読んでいない):

- https://www.theblock.co/news/ecosystems/2025-02-05-xrp-ledger-halt-338980 、https://cointelegraph.com/news/ripple-xrp-ledger-online-hour-network-halt (2025-02-04 の停止)
- https://www.theblock.co/news/business/2023-07-13-coinbase-will-re-enable-trading-for-xrp-after-mixed-court-ruling-239522 、https://fortune.com/crypto/2023/07/13/coinbase-kraken-bitstamp-gemini-xrp-relisting-ripple-decision/ (2023-07-13 の判断と売買の再開)
- https://cointelegraph.com/magazine/ripple-escrow-reporting-creative-accounting-or-much-ado-about-nothing 、https://crypto.news/how-ripples-xrp-escrow-works-monthly-unlock-explained/ (エスクローの入れ直し)
- https://decrypt.co/344676/9-biggest-bitcoin-crashes-history (2021-05-19 のきっかけ。本文を読んだ)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (流通量・時価総額)

実測に使った公開 API (読み取りだけ、認証なし、2026-12-14 22:17〜22:24 UTC。スクリプトは `scripts/` にまだ置いていない):

- Binance: 現物の日足 (2018-05-04 から全部) と 2025-10-10 の 1 分足、先物の `/fapi/v1/ticker/24hr`・`/openInterest`・`/depth`・`/klines`
- Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`・`/funding/history`、OKX `https://www.okx.com/api/v5/market/ticker`・`/public/open-interest`・`/public/instruments`・`/public/funding-rate`、Kraken `https://api.kraken.com/0/public/Ticker`
- Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`candleSnapshot` の日足)
- 入出金: Bitget `https://api.bitget.com/api/v2/spot/public/coins`、KuCoin `https://api.kucoin.com/api/v3/currencies/XRP`
- 国内: bitbank・GMO コイン・bitFlyer の ticker、Coincheck `https://coincheck.com/api/rate/all`、BitTrade の銘柄一覧。為替 `https://api.frankfurter.app/latest`

## 検証

2026-12-10 (別の担当が数字・日付・記述を出典と公開 API で照合。指摘のあった点は直した)
