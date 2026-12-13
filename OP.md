# OP (Optimism)

確認日: 2026-12-14 (実測値はすべて 2026-12-13 15:41 UTC ごろから数分で取得。日本時間では 2026-12-14 00:41 ごろ。BTC が 12-03 に -10.3%、12-04 に -13.9% と急落した 9 日後)

## ひとことで

- Optimism (Ethereum の上の L2 と、その技術「OP Stack」を使うチェーンの集まり「Superchain」) のガバナンスの通貨。ガス代には使わない (ガス代は ETH)。**持っていても手数料の取り分は無い。**
- 直近 365 日で -80%。いま約 0.062 ドル、時価総額は約 1.4 億ドル。2026-02 に、収入の大半を出していた Base が抜けると発表し、3 日で -31% (BTC は +0.8%)。
- 2026-02 から、Superchain の収入の半分で OP を買い戻している (12 か月の試行)。2026-11 までの報告は 4 回で、合わせて約 1,439 万 OP (流通量の約 0.6%)。買った OP は運営の金庫に入る (焼くとは決まっていない)。Base が抜けたあとの収入は小さく、4 回目は 4 月からの収入をまとめた 1 回だった。
- 投資家の分の解除は終わった。残りは運営側 (助成・提携・貢献者) の分で、公式の見通しでは 2027-04 までにあと約 2 億 OP が流通に出る。
- ボラは年率 89〜116%、BTC との相関は 0.49〜0.62。Binance の現物は 1 刻みが約 16bp と粗い。

## 何のための通貨か

- **ガバナンス。** 持ち主は、プロトコルの更新、トークンの配分、インフレ率の変更、Foundation の理事の解任などに投票できる。公式文書は「ガバナンスの通貨として始めた」と書いている。[Optimism Docs: Capital Allocation](https://docs.optimism.io/governance/capital-allocation.md)
- **Superchain と収益の分け方。** OP Stack で作ったチェーン (OP Chains) は、収入の一部を Optimism の共同の金庫 (Optimism Collective) に入れる (同じ公式文書)。
  - 加盟チェーン: 「純利益 (L2 の手数料 − L1 に払う費用) の 15%」と「手数料の総額の 2.5%」の大きい方。
  - OP Mainnet: 収入の 100%。
  - 金庫は Foundation が預かり、年ごとの予算を持ち主やチェーンが監督する。
- **トークンに手数料の取り分は無い。** 金庫に入るのは ETH で、OP の持ち主に配られない。つながりは下の買い戻しだけ。
- **買い戻し (2026-02 から)。**
  - 中身: Superchain の収入の 50% で、毎月 OP を買う。期間は 12 か月。買った OP は金庫に戻る。「あとで焼くか、ステーキングの報酬に使うことがありうる」とされ、焼くとは決まっていない。[Optimism のブログ 2026-01-08](https://www.optimism.io/blog/op-token-buybacks)
  - 投票: 2026-01-28 に成立 ([提案の掲示板](https://gov.optimism.io/t/proposal-to-align-the-op-token-with-superchain-success/10527) に「可決」の書き込み)。賛成は約 84% ([The Block 2026-01-29](https://www.theblock.co/news/defi/2026-01-29-op-token-holders-approve-buyback-plan-50-optimism-protocol-revenue-otc-swaps-387660)、二次情報)。最初は相対取引 (OTC) で ETH を OP に替え、約 6 か月でチェーン上の実行に移す計画 (提案と、実行を報告する [公式の掲示板](https://gov.optimism.io/t/buyback-communication-thread/10588))。2026-11-12 の報告まで、チェーン上に移したという告知は無い。
  - 止まる条件 (提案の本文): 月の収入が 20 万ドル相当に届かない、相対取引の相手が決めた手数料の幅で受けない、決めた期間に替えられない、のどれかなら、その月は見送って翌月に回す。
  - 規模: 提案の時点で、過去 12 か月の収入は 5,868 ETH (公式ブログ)。この多くは Base の分だった (下)。
  - 実績 (Foundation の報告、[公式の掲示板](https://gov.optimism.io/t/buyback-communication-thread/10588)):

| 元手 | 買った OP | 使った ETH | 報告の日 |
|---|---|---|---|
| 2026-01 の収入 | 1,574,817 | 95.8 | 2026-03-05 |
| 2026-02 の収入 | 6,951,453 | 367.905 | 2026-08-07 |
| 2026-03 の収入 | 925,654 | 50.16 | 2026-08-07 |
| 「2026-04 からの収入」(まとめて 1 回) | 4,937,457 | 241.4 | 2026-11-12 |
| 累計 | 14,389,381 | 約 755 | |

  - 累計は流通量の約 0.63%。4 回目は月ごとではなく、4 月からの分をまとめて替えている。上の「月 20 万ドルに届かなければ翌月に回す」に当たったと見られる (推測。報告に理由は書いていない)。11-12 より後の報告は無い (2026-12-14 時点)。
  - 提案は「12 か月の終わりに見直す」と書いている。
- **Base の離脱 (2026-02-18)。**
  - Base (Coinbase のチェーン。Superchain で一番大きかった) が、OP Stack から自前のソフトに移ると発表した ([The Block 2026-02-18](https://www.theblock.co/amp/post/390380/coinbase-incubated-base-network-to-ditch-optimism-for-unified-solution)、二次情報)。
  - Base がそれまでに金庫に入れたのは 8,387 ETH で、金庫の累計の収入の 41%。2026-01 は 90% が Base だった ([DL News 2026-02-19](https://www.dlnews.com/articles/defi/optimism-token-price-plunges-as-base-leaves-superchain/)、二次情報)。
  - Optimism 側の回答 (ガバナンスの掲示板、2026-02-26 と 03-03): 収益の分配は「続かない」。Base は 2023 年に約束された OP (最大約 1.18 億 OP) のうち、まだ受け取っていない分をもらえない。Base は「OP Enterprise」(Optimism が運用を請け負う有料の契約) の客として残る。その代金は Foundation に入り、買い戻しの対象の外。[gov.optimism.io](https://gov.optimism.io/t/base-the-superchain-and-governance-questions-that-merit-answers/10612)
  - 分配がいつ止まったかの日付は未確認。
- **いまの収入の大きさ (DefiLlama、直近 30 日に利用者が払ったガス代):** OP Mainnet 約 9.8 万ドル、Unichain 約 1.7 万、Ink 約 1.6 万、World Chain 約 1.0 万、Soneium 約 0.3 万。5 つ足して約 14.5 万ドルで、Base 1 つ (約 497 万ドル) の約 34 分の 1。Arbitrum は約 60 万ドル。金庫に入るのはこの一部 (上の式)。ほかの加盟チェーンは数えていない。
- **Unichain の方針変更 (2026-10)。** Uniswap Labs が、Unichain の運用 (シーケンサー・RPC・監視) を OP Enterprise に移すと発表した。テスト網は 10-13、本番は 10-29 ([CoinMarketCap 2026-10-12](https://coinmarketcap.com/academy/article/unichain-op-enterprise-migration-interop)、二次情報)。Base と逆で、Optimism に寄る動き。収益の分配が変わったかは未確認。
- **供給。** 最初の発行量は 4,294,967,296 OP。チェーン上の `totalSupply` は 4,294,963,292 で、追加発行はされていない (約 4,000 少ない理由は未確認)。インフレ率は契約の上で 0% に設定されていて、投票で変えられる (公式の解除の表の注記)。
  - 流通は 2,290,771,093 OP (発行量の 53.3%、[公式の数字](https://static.optimism.io/tokenomics/circulatingSupply.txt)、2026-12-13)。時価総額は約 1.41 億ドル (CoinGecko、二次情報)。
- **アンロックの予定と残り** ([公式の解除の見通しの表](https://docs.google.com/spreadsheets/d/1qVMhLmmch3s6XSbiBe8hgD4ntMkPIOhc1WrhsYsQc7M)、2026-11-25 時点。単位は百万 OP):

| 区分 | 配分 | 流通ずみ | まだ流通していない | 2026-05〜2027-04 の見通し |
|---|---|---|---|---|
| 投資家 | 735.9 (17.1%) | 735.9 | 0 | 15.3 (出終わった) |
| 初期の貢献者 | 810.3 (18.9%) | 686.9 | 123.4 | 47.6 |
| 提携・シード・未割り当て | 841.8 (19.6%) | 424.6 | 417.2 | 200.0 |
| ガバナンス基金 | 231.9 (5.4%) | 103.2 | 128.8 | 10.0 |
| Retro Funding (公共財への報酬) | 859.0 (20.0%) | 76.3 | 782.7 | — |
| エアドロップ | 816.0 (19.0%) | 269.1 | 546.9 | — |
| 合計 | 4,295.0 | 2,295.9 (53.5%) | 1,999.0 | 2027-04 末に 2,504.5 (58.3%) |

  - **投資家の分は全部出た。** 貢献者の分は残り約 1.23 億 OP。うち、すでに渡す約束がある分は約 0.33 億 (表の「Committed」との差)。
  - **残りの大半は運営側が配る分。** 決まった日に自動で解けるものではなく、助成や提携の約束しだいで出る。表も「とても粗い見積もり」と断っている。
  - 見通しどおりなら、2026-11-25 から 2027-04 末までに約 2.09 億 OP が流通に出る (2,504.5 − 2,295.9)。今の値段で約 1,300 万ドル、いまの流通量の約 9%。2026-05 から 11-25 までの約 7 か月では約 0.64 億 OP しか増えていないので、見通しより遅い。
  - 表の流通量 (11-25、2,295.9) と公式の数字 (12-13、2,290.8) は約 520 万ずれる (新しい方が少ない)。理由は未確認。
  - DefiLlama などの集計サイトは日付つきの解除の予定を載せているが、今日は取得を拒まれ、確かめていない (未確認)。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 先物 OPUSDT | 約 1.81 億 OP (約 1,115 万 USDT) | 0.00001 USDT (約 1.6bp) | 価格 0.00001 / 数量 0.1 / 最小約定代金 5 USDT |
| OKX 先物 OP-USDT-SWAP | 約 7,260 万 OP (OKX の `volCcy24h`) | 0.00001 USDT | 未取得 |
| Bybit 先物 OPUSDT | 約 6,360 万 OP (約 392 万 USDT) | 0.00001 USDT | 価格 0.00001 / 数量 0.1 / 最小 5 USDT |
| Binance 現物 OPUSDT | 約 2,080 万 OP (約 128 万 USDT) | 0.0001 USDT (約 16bp) | 価格 0.0001 / 数量 0.01 / 最小約定代金 5 USDT |
| OKX 現物 OP-USDT | 約 1,180 万 OP (約 73 万 USDT) | 0.00004 USDT | 未取得 |
| Hyperliquid OP perp | 約 535 万 OP (約 33 万 USD) | 0.00001 USD (約 1.6bp。数分前の取得では 3.2bp) | 価格は有効数字 5 桁・小数 5 桁まで (今の値段では 0.00001) / 数量 0.1 OP / 最大レバレッジ 5 倍 |
| Bybit 現物 OPUSDT | 約 306 万 OP (約 19 万 USDT) | 0.00003 USDT | 価格 0.00001 / 数量 0.01 / 最小 5 USDT |
| Coinbase 現物 OP-USD | 約 123 万 OP | 0.00005 USD (約 8bp) | 価格 0.00001 / 数量 0.01 |

- 取得時の価格は約 0.0617 ドル。
- 建玉: Binance 先物 約 1.47 億 OP (約 907 万 USDT)、Bybit 約 439 万 USDT、Hyperliquid 約 2,010 万 OP (約 124 万ドル)。
- **Binance の現物は刻みが粗い。** 0.0001 USDT は今の値段の約 16bp。先物は 10 分の 1 の 0.00001。
- Binance では先物の代金が現物の約 8.7 倍。
- Hyperliquid の板は上位 20 段の合計で買い 約 8.7 万 / 売り 約 16 万ドル (1 回の取得)。
- Binance 現物の直近 30 日の平均は 1 日あたり約 312 万 USDT。直近 90 日では平日が平均 581 万、土日が 539 万 USDT で、週末は約 7% 薄い。90 日の平均が高いのは 9〜10 月の急騰の分。
- 国内: bitbank と BitTrade に円建ての組がある。bitFlyer・GMO コイン・Coincheck には無い (公開 API、2026-12-13)。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/openInterest`、Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`、OKX `https://www.okx.com/api/v5/market/ticker`、Coinbase Exchange `https://api.exchange.coinbase.com/products/OP-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`l2Book`)

## 値動きの癖 (実測)

Binance 現物 OPUSDT の日足終値 (UTC 0 時区切り、2025-12-12〜2026-12-12 の 366 本) から計算。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 89% | 4 日 | 0.62 | 0.62 |
| 直近 90 日 | 約 116% | 27 日 | 0.49 | 1.00 |
| 直近 365 日 | 約 93% | 73 日 | 0.56 | 1.08 |

- 直近 365 日の高値は 0.3764 USDT (2026-01-13)、安値は 0.0549 USDT (2026-12-05)。期間の始めから終わりで -80.1%。
- 過去最高値は 4.84 ドル (2024-03、CoinGecko)。いまはそこから約 -99%。過去最安値は 2026-12-05。
- 値動きの数字は [[ARB]] (ボラ 88〜107%、相関 0.51〜0.65) とよく似ている。同じ L2 のガバナンスの通貨で、2026-09-18 は両方が急騰した (OP +19.4%、ARB +24.8%)。

過去の大きな出来事 (Binance 現物の日足、終値どうし。かっこ内は同じ日の BTC):

| 日付 (UTC) | 出来事 | OP | 出典 |
|---|---|---|---|
| 2025-10-10 | 市場全体の急落 | -29.6% (-7.3%)。日中の安値は前日比 **-77.0%** (BTC は -16.2%) | |
| 2026-01-08 | 買い戻しの提案 | -0.9% (-0.3%) | 公式ブログ (上) |
| 2026-01-28 | 買い戻しの投票が成立 | -0.2% (+0.1%) | The Block (上) |
| 2026-02-05 | 市場全体の急落 | -16.9% (-14.0%) | |
| 2026-02-18〜20 | Base が離脱を発表 | -11.4%、-15.6%、-7.9%。02-17 の終値から 3 日で **-31.2%** (BTC は +0.8%) | The Block・DL News (上) |
| 2026-09-18 | 理由は未確認 (ARB も同じ日に急騰) | +19.4% (+5.8%) | |
| 2026-10-09〜13 | Unichain が OP Enterprise に移ると発表 (10-09)、テスト網の移行 (10-13) | 10-09 +11.3%、10-13 +21.1%。10-08 の終値から 10-13 までで +33.2% (BTC は +1.7%)。翌 10-14 は -11.1% | CoinMarketCap (上) |
| 2026-10-29・30 | Unichain の本番の移行 (10-29 の予定) | -10.4% (-4.1%)、+18.8% (-0.8%)。理由は未確認 | |
| 2026-12-03・04 | 市場全体の急落 | +1.8% (-10.3%)、-15.3% (-13.9%)。12-04 の日中の安値は前日比 -21.2% | |

- **良い知らせでは動かず、悪い知らせで大きく下げた。** 買い戻しの提案と成立の日はほぼ動かなかった。Base の離脱は 3 日で -31%。
- **急落のときの下ひげが深い。** 2025-10-10 は終値で -30% だが、日中は一時 -77% まで付けた。
- 解除の日に決まった動きがあるかは測っていない (未確認)。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 4.6%、土日 3.4%。
- OP Mainnet (チェーン) の停止の履歴は [[Uniswap V3]] の「既知の障害・事故」、ブロックの間隔や出金の待ち時間は [[チェーンの比較]] にある。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (Hyperliquid は 1 時間ごと、金利は 8 時間あたり 0.01% 固定)。Binance と Bybit の OPUSDT は 8 時間ごと。

実測 (Hyperliquid は 2026-09-14 16:00〜2026-12-13 15:00 UTC の 2,160 回、Binance と Bybit は 2026-09-14 16:00〜2026-12-13 08:00 UTC の 270 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | 0.00003% | 約 0.2% | 34% |
| | 直近 30 日 | -0.00133% | 約 -11.7% | 68% |
| | 直近 7 日 | -0.00085% | 約 -7.4% | 62% |
| Binance 先物 (8 時間ごと) | 直近 90 日 | -0.00154% | 約 -1.7% | 48% |
| | 直近 30 日 | -0.00889% | 約 -9.7% | 77% |
| | 直近 7 日 | -0.00955% | 約 -10.5% | 81% |
| Bybit 先物 (8 時間ごと) | 直近 90 日 | 0.00236% | 約 2.6% | 31% |
| | 直近 30 日 | -0.00007% | 約 -0.1% | 41% |
| | 直近 7 日 | -0.00129% | 約 -1.4% | 48% |

- **直近 30 日は Hyperliquid と Binance でマイナスに傾いている** (売りが払う側)。Binance は 77% の回がマイナス。Bybit はほぼ 0 で、場によって違う。
- Hyperliquid は全体の 56% の時間が、ちょうど 0.00125%/時 (金利分だけ)。最小は -0.0087%/時。
- 上下限は Binance が 1 回あたり ±2%、Bybit が ±0.33% (`fundingInfo`、`instruments-info`)。90 日の最小は Binance -0.057%/回、Bybit -0.044%/回。
- 年率換算は、期間の率の合計 ÷ 日数 × 365。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`、Bybit `GET https://api.bybit.com/v5/market/funding/history`

## bot で扱うときの注意

- **加盟チェーンの出入りの知らせで大きく動く。** Base の離脱で 3 日 -31%、Unichain の発表で数日 +33%。どちらも BTC はほぼ動いていない。相関は 0.5〜0.6 で、BTC では隠しきれない。
- **Binance の現物は刻みが粗い。** 1 刻みで約 16bp。値段がさらに下がると刻みの割合はもっと大きくなる。先物・Bybit・Coinbase・Hyperliquid は 0.00001。
- **値段が小さく、最安値の近く。** 過去最安値は 2026-12-05 の約 0.055 ドル。Hyperliquid は小数 5 桁までなので、値段が 0.01 ドルを切ると有効数字が 3 桁しか使えなくなる。
- **供給は決まった日ではなく、運営の判断で出る。** 投資家の分は終わった。残りは助成・提携・貢献者の分で、公式の見通しは粗い。
- **買い戻しは 12 か月の試行。** 2026-02 に始まったので、見直しは 2027 年の初めごろになる (推測)。続くか、買った OP を焼くかは決まっていない。月の収入が 20 万ドル相当に届かない月は見送られる決まりで、実行は毎月ではない (報告は 11 月までに 4 回)。
- **場によって funding が違う。** 直近 30 日は Binance と Hyperliquid が年率約 -10〜-12%、Bybit はほぼ 0。場をまたぐときは 1 時間あたりか年率にそろえる。
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance と Bybit は 5 USDT 以上。価格の刻みの決まりは [Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)。

## 出典

一次情報 (すべて 2026-12-14 に確認):

- https://docs.optimism.io/governance/capital-allocation.md (収益の分け方、OP の使い道、最初の発行量)
- https://docs.optimism.io/governance/resources.md (公式の表と数字の置き場)
- https://docs.google.com/spreadsheets/d/1qVMhLmmch3s6XSbiBe8hgD4ntMkPIOhc1WrhsYsQc7M (OP Token Unlock (Estimated)。2026-11-25 時点の流通と 2027-04 までの見通し)
- https://static.optimism.io/tokenomics/circulatingSupply.txt (公式の流通量)
- https://www.optimism.io/blog/op-token-buybacks (買い戻しの提案、2026-01-08)
- https://gov.optimism.io/t/base-the-superchain-and-governance-questions-that-merit-answers/10612 (Base の離脱についての Optimism 側の回答。掲示板の投稿で、回答者の名前は出ていない)
- https://gov.optimism.io/t/proposal-to-align-the-op-token-with-superchain-success/10527 (買い戻しの提案の本文。12 か月、相対取引、止まる条件、2026-01-28 に可決)
- https://gov.optimism.io/t/buyback-communication-thread/10588 (買い戻しの実行の報告。2026-03-05・08-07・11-12)
- OP Mainnet の公開 RPC `https://mainnet.optimism.io` (OP `0x4200…0042` の `totalSupply`)

二次情報 (2026-12-14 に確認):

- https://www.theblock.co/amp/post/390380/coinbase-incubated-base-network-to-ditch-optimism-for-unified-solution (Base の発表、2026-02-18)
- https://www.dlnews.com/articles/defi/optimism-token-price-plunges-as-base-leaves-superchain/ (Base が払った額と割合)
- https://www.theblock.co/news/defi/2026-01-29-op-token-holders-approve-buyback-plan-50-optimism-protocol-revenue-otc-swaps-387660 (買い戻しの投票)
- https://coinmarketcap.com/academy/article/unichain-op-enterprise-migration-interop (Unichain の移行)
- DefiLlama `https://api.llama.fi/summary/fees/{チェーン}` (チェーンごとのガス代)、`https://api.llama.fi/v2/chains`
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (時価総額・過去最高値と最安値)

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages8.py`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (OPUSDT と BTCUSDT の日足 366 本、出来事の日の日足)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/openInterest`、`/fundingRate`、`/fundingInfo`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Bybit: `https://api.bybit.com/v5/market/tickers`、`/instruments-info`、`/funding/history`
- OKX: `https://www.okx.com/api/v5/market/ticker`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/OP-USD`、`/stats`、`/ticker`
- 国内 5 社の銘柄一覧 (bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade の公開 API)

## 検証

2026-12-14 (別の担当が数字・日付・記述を出典と公開 API で照合。約 180 件)

- 計算: `scripts/pages8.py` を読み、ボラ (対数収益率の標準偏差 × √365)・相関とベータ (普通の騰落率)・funding の年率 (合計 ÷ 日数 × 365)・騰落率の出し方が決まりどおりなのを確かめた。別に書いた `scripts/verify_pages8_9.py` で OPUSDT と BTCUSDT の日足、出来事の日、Hyperliquid・Binance・Bybit の funding を取り直し (funding の窓は書いた人の取得時刻に合わせた)、表の値はすべて合った。365 日の騰落率 -80.1% (0.3076 → 0.0611)、Base の発表の 3 日 -31.2% (0.1869 → 0.1286、BTC +0.8%) も合った。
- 記述: 収益の分け方と投票できること (公式文書)、買い戻しの中身 (公式ブログと提案の本文)、Base についての回答 (公式の掲示板)、解除の表 (公式の表を CSV で取り直し。残り約 2.09 億 OP = 2,504.5 − 2,295.9 も一致)、公式の流通量、`totalSupply`、Base の 8,387 ETH・41%・1 月 90% (DL News の本文)、賛成約 84% (The Block の本文)、Unichain の日付 (CoinMarketCap の本文)、DefiLlama のガス代、CoinGecko の過去最高値・最安値を照合して一致。「手数料の取り分は無い」は、公式文書に持ち主への分配の記述が無く、収入は金庫に入ると書かれていることで確かめた。
- 直したもの: 買い戻しの実績を、報道の要約から Foundation の報告 (一次情報) に差し替え、使った ETH と 4 回目 (4 月からの収入、4,937,457 OP、2026-11-12 報告)・累計 14,389,381 OP を足した (「4 月以降は未確認」を埋めた)。買い戻しが止まる条件 (月 20 万ドル) を足した。「毎月買い戻している」を実際の回数に合わせた。ガス代の合計を約 14 万 → 約 14.5 万ドル (Base の約 34 分の 1) に直した。BeInCrypto は取得できず (403)、出典から外した。
- 残った未確認: 買い戻しがチェーン上の実行に移ったか (11-12 までの報告に告知が無い、まで)、Base の分配が止まった日、Unichain の収益の分配、`totalSupply` が約 4,000 少ない理由、表と公式の流通量の約 520 万の差、日付つきの解除の予定、解除の日の値動き、2026-09-18 と 10-29・30 の値動きの理由、OKX の刻み。値動きと funding 以外の相場の値 (出来高・気配・建玉) は書いた人の取得時刻の値で、約 5 時間半後に取り直した値との差は多くが 1 割前後 (Coinbase の 24h 出来高だけ約 2 倍、Hyperliquid の板の量は取得ごとに大きく変わる)。
