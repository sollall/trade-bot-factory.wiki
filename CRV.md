# CRV (Curve DAO Token)

確認日: 2026-12-14 (実測値はすべて 2026-12-13 15:36〜15:50 UTC ごろに取得。日本時間では 2026-12-14 00:36〜00:50)

## ひとことで

- Curve (ステーブルコインどうしなど、値段の近い資産の交換に強い DEX) のガバナンス用の通貨。ロックして veCRV にすると、投票権と手数料の分け前がもらえる。発行済みの約 34% がロックされている。
- BTC より大きく動く (直近 365 日のベータ 1.12、年率ボラティリティ約 85%)。1 日に 5% 超動いた日が 1 年で 65 日あった。いまは約 0.126 ドルで、2026-12-04 に上場来の安値 (0.1135 USDT) をつけたばかり。
- **創業者の借入が値段を動かしてきた。** 創業者は 2023〜2024 年に CRV を担保に約 1 億ドルを借りていた。2023-07 の Vyper の事故では 3 日で安値 -35%、2024-06-13 の清算では 1 日で安値 -39% (終値 -20.5%) まで下げた。どちらも BTC はほぼ動いていない。

## 何のための通貨か

- **ガバナンスと報酬用。** 使い道は、(1) 流動性を出した人への報酬、(2) ロックして veCRV にし、投票・手数料の分け前・報酬の上乗せ (boost) を得ること。[Curve Docs: CRV](https://docs.curve.finance/user/curve-tokens/crv)
- 2020-08 に Ethereum で始まった。上限は約 30.3 億枚。配分は、流動性を出した人への発行 57% (約 18.79 億枚)、中心のチーム 26.4%、初期の利用者 5%、コミュニティの準備 5%、投資家 3.6%、従業員 3% (同じ公式文書)。
  - 公式文書の中で割合と枚数が合っていない。上限 30.3 億枚の 57% は約 17.27 億枚で、18.79 億枚は 62% (= 57% + 初期の利用者 5%) に当たる。同じ文書の別の箇所は「最初の 13 億枚のほかの約 17 億枚を流動性を出した人に配る」と書いていて、57% = 約 17.3 億枚の方と合う (計算)。
- **チームや投資家のアンロックは終わっている。** 最後 (チームの分) が 2024-08 に終わった。これから増えるのは、流動性を出した人への発行だけ (同じ公式文書)。
- 発行済みは約 24.42 億枚 (上限の 80.6%。コントラクトの `totalSupply()`)。Curve の API と CoinGecko の「流通」は約 15.94 億枚で、時価総額は約 2.0 億ドル (CoinGecko、二次情報)。「流通」は発行済みからロック分 (約 8.42 億枚) などを引いた数に近い (24.42 − 8.42 = 16.00。引き方は推測)。
- Curve の DEX の預かり額は約 8.8 億ドル (DefiLlama、2026-12-13 取得。二次情報)。

### veCRV のロックと発行の減り方

- **ロック。** CRV を 1 週間〜4 年ロックすると veCRV になる。1 CRV を 4 年で 1 veCRV、1 年なら 0.25 veCRV。veCRV は人に渡せず、残りの期間が減るにつれて減っていく。期限が来たら元の CRV を引き出せる。[Curve Docs: veCRV](https://docs.curve.finance/user/vecrv/what-is-vecrv)
- **いまのロック (実測)。** ロックされている CRV は約 8.42 億枚で、発行済みの 34.5%。veCRV の合計は約 7.71 億で、ならすと残りのロックは約 3.67 年 (veCRV ÷ ロックされた CRV × 4 の単純計算)。ロックの多くは Convex などの「代わりにロックする仕組み」経由と見られるが、内訳は調べていない (未確認)。
- **発行は毎年 8 月に約 16% 減る。** コントラクトの発行の速さ (`rate()`) は 1 秒あたり約 3.081 枚で、1 日 約 26.6 万枚、1 年 約 9,716 万枚。いまの年は 2026-08-12 22:17 UTC に始まり、次に減るのは 2027-08-12 ごろ。次の年は約 8,170 万枚になる (2 の 4 乗根で割る = 15.9% 減。実測と計算)。
- いまの 1 年の発行は、発行済みの約 4.0%、「流通」約 15.94 億枚の約 6.1% に当たる (計算)。公式文書の FAQ にある「いまのインフレ率 4.96%」は日付の無い記述で、どの時点の何に対する率かは未確認。
- **発行先は投票で決まる。** 毎週木曜 00:00 UTC に、veCRV の投票の割合でプールごとの配分が決まる。[Curve Docs: Gauge Weights](https://docs.curve.finance/user/dao/gauge-weights)

### 手数料の配り方

- **元手は 2 つ。** DEX の取引手数料の一部と、crvUSD を借りた人が払う利息の一部。[Curve Docs: veCRV の収益](https://docs.curve.finance/user/vecrv/revenue)
- **crvUSD に換えて、週 1 回 veCRV の保有者に配る。** 木曜 00:00 UTC から 24 時間以内に、前の週の分が受け取れるようになる。取り分は、その週の veCRV の持ち分に比例。2024-06-20 より前は 3CRV (3pool の預かり証) で配っていた (同じ公式文書)。
- 「取引手数料のうち何割が veCRV に回るか」は、読んだ公式文書に数字が無かった (未確認)。
- **配った額 (Curve の公開 API `getWeeklyFees`、実測)。** 直近 4 週 (進行中の週を除く) の合計は約 58.7 万ドル、13 週で約 175 万ドル、52 週で約 652 万ドル。週ごとのぶれが大きく、2026-11-12 からの週は約 3.6 万ドル、2026-12-03 からの週は約 24.0 万ドル。
  - 52 週の合計をロックされた CRV で割ると、1 枚あたり年 約 0.0077 ドル。いまの値段 (約 0.126 ドル) の約 6% に当たる (単純計算。ロックの長さで取り分が変わるし、将来を約束する数字でもない)。
  - DefiLlama は Curve 全体の「保有者に渡った収益」を直近 30 日で約 147 万ドルとしていて、Curve の API の 4 週の値より大きい。数え方の違いは未確認。
- **集めた手数料を crvUSD に換える仕組み** は、2026-11-10 の事故で止まり、値下がり式の競売に替わった。11-12 からの週の配分が小さいのは、この止まっていた時期に当たる (関係は推測)。経緯と競売の実測は [[実測結果]] の 15。
- veCRV の報酬を代わりに受け取って配る仕組み (Convex など) の呼び出し報酬は [[プロトコル固有の取りこぼし]] の 1 と [[実測結果]] の 13。

### crvUSD との関係

- crvUSD は Curve が出す、暗号資産を担保に借りて発行するドル連動のトークン。凍結の仕組みは無いと公式は書く。[Curve Docs: crvUSD](https://docs.curve.finance/user/curve-tokens/crvusd)
- **CRV とのつながりは収益。** crvUSD を借りた人の利息のうち、最大 50% が scrvUSD (crvUSD の預け入れ) に、残りが Curve の DAO の側に回る。[Curve Docs: scrvUSD](https://docs.curve.finance/user/yield/scrvusd) veCRV への配分も crvUSD 建て。crvUSD が多く借りられるほど veCRV の取り分が増える、という関係 (公式文書の仕組みからの読み。推測)。
- **crvUSD の発行量は減っている。** Curve の API では約 1.26 億 (CoinGecko も同じ)。DefiLlama では約 1.86 億ドルで、最大は 2025-12-14 の約 3.76 億ドル。ほかのステーブルコインとの比較は [[ステーブルコインの比較]]。
  - **2 つの数字の差は、数える範囲の違い** (両方の公開されているコードを読み、部品をコントラクトから読んで確かめた。2026-12-13 21:20 UTC)。担保を入れて借りた分が約 2,087 万、YieldBasis 向け (DefiLlama のコードが「YB AMM」と呼ぶ 11 のコントラクトの借入。YieldBasis の仕組みはこのページでは調べていない) が約 1.052 億、PegKeeper (値段を保つ仕組み) の分は 0。この 3 つの合計 約 1.261 億が Curve の API の値。DefiLlama はこれに、LlamaLend の市場 (sreUSD) に貸し手として出すために発行された 6,000 万を足していて、合計 約 1.861 億になる。
  - つまり、**人が担保を入れて借りている crvUSD は約 2,100 万だけ** で、残りは Curve の周りの仕組みに向けて発行された分。
  - コントラクトの `totalSupply()` は約 21.3 億で、まだ誰も借りていない分 (各市場にあらかじめ置いてある分) を含む。出回っている量としては使えない。
- **CRV は Curve の貸し借り (LlamaLend) の担保にもなる。** 2024-06 の創業者の清算では、約 1,000 万ドルの不良債権が出た (下の節。清算されたのは LlamaLend の持ち高だと Cryptonomist は書く)。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 先物 CRVUSDT | 約 5,580 万 CRV (約 705 万 USDT) | 0.0001 USDT (約 8bp) | 価格 0.0001 / 数量 0.1 / 最小約定代金 5 USDT |
| OKX 先物 CRV-USDT-SWAP | 約 1,760 万 CRV (約 220 万 USDT。API の `volCcy24h` の値) | 0.0001 USDT | 未取得 |
| Bybit 先物 CRVUSDT | 約 1,090 万 CRV (約 138 万 USDT) | 0.0001 USDT | 価格 0.0001 / 数量 0.1 / 最小約定代金 5 USDT |
| Hyperliquid CRV perp | 約 1,060 万 CRV (約 134 万 USD) | 0.00001〜0.00003 USD (約 0.8〜2.4bp、2 回の取得) | 価格は有効数字 5 桁・小数 5 桁まで (今の値段では 0.00001) / 数量 0.1 CRV / 最大レバレッジ 10 倍 |
| Binance 現物 CRVUSDT | 約 572 万 CRV (約 72 万 USDT) | 0.0001 USDT (約 8bp) | 価格 0.0001 / 数量 0.1 / 最小約定代金 5 USDT |
| Bybit 現物 CRVUSDT | 約 281 万 CRV (約 36 万 USDT) | 0.0001 USDT | 価格 0.0001 / 数量 0.1 / 最小約定代金 5 USDT |
| Coinbase 現物 CRV-USD | 約 212 万 CRV (約 27 万 USD) | 0.0003 USD (約 24bp) | 価格 0.0001 / 数量 0.01 |
| OKX 現物 CRV-USDT | 約 187 万 CRV (約 24 万 USDT) | 0.0001 USDT | 未取得 |

- 取得時の価格は約 0.126 ドル。取得は日曜 (UTC) で、出来高は平日より少ない日に当たる。
- **全体に薄い。** Binance 現物の 24h は約 72 万 USDT。直近 30 日の平均でも 1 日あたり約 197 万 USDT で、[[AAVE]] (約 1,180 万) や [[UNI]] より 1 桁小さい。直近 90 日では平日が平均 398 万、土日が 244 万 USDT で、週末は約 39% 薄い。
- **Binance と Bybit は刻みが粗い。** 0.126 ドルに対して 0.0001 刻みで、1 刻みが約 8bp。最良気配の幅は 8bp より狭くならない。Hyperliquid は 0.00001 刻み (約 0.8bp)。
- 出来高は先物が中心。Binance では先物の代金が現物の約 10 倍。建玉は Binance 先物が約 8,836 万 CRV (約 1,110 万 USDT)、Bybit 先物が約 4,530 万 CRV (約 570 万 USDT)、Hyperliquid が約 2,300 万 CRV (約 290 万ドル)。
- Hyperliquid の perp の代金は Binance 先物の約 19%。板の上位 20 段の合計は買い約 4.1 万〜6.7 万ドル、売り約 7.9 万〜8.4 万ドル (2 回の取得)。
- 国内では、調べた 5 社 (bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade) の公開 API に円建ての組が無かった (2026-12-13 取得)。販売所だけの扱いは見ていない。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/openInterest`、Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`、OKX `https://www.okx.com/api/v5/market/ticker`、Coinbase Exchange `https://api.exchange.coinbase.com/products/CRV-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`l2Book`)

## 値動きの癖 (実測)

Binance 現物 CRVUSDT の日足終値 (UTC 0 時区切り、2025-12-12〜2026-12-12) から計算。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 97% | 4 日 | 0.76 | 0.81 |
| 直近 90 日 | 約 92% | 22 日 | 0.63 | 0.97 |
| 直近 365 日 | 約 85% | 65 日 | 0.64 | 1.12 |

- 直近 30 日は 2026-12 初めの急落 (BTC が 12-03 に -10.3%、12-04 に -13.9%) を含む。CRV は 12-03 に -4.6%、12-04 に -20.3% (日中の安値は前日の終値から -30.1%)。
- 直近 365 日の高値は 0.4578 USDT (2026-01-17)、安値は 0.1135 USDT (2026-12-04)。期間の始めから終わりで -68.0%。
- 大きく下げた日: 2026-12-04 に -20.3% (BTC -13.9%)、2026-02-05 に -16.2% (BTC -14.0%)、2026-10-08 に -12.0% (BTC -1.9%)。10-08 の理由は未確認。
- 大きく上げた日: 2026-06-11 に +21.3% (BTC +3.4%)、2026-08-21 に +20.4% (BTC +7.3%)、2026-08-31 に +14.4% (BTC +1.2%)。06-11 は、貸し借りの新しい版 LlamaLend v2 (Optimism から順に始める) の発表 (2026-06-10、Curve の月報の本文) の翌日に当たる (関係は推測)。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 3.85%、土日 2.22%。

### 年ごと (同じ測り方、Binance 現物の日足)

| 年 | 年率ボラティリティ | 5% 超の日 | BTC との相関 | ベータ | 年の騰落率 (BTC) |
|---|---|---|---|---|---|
| 2021 | 約 182% | 189 日 | 0.49 | 1.12 | +748.3% (+59.8%) |
| 2022 | 約 134% | 145 日 | 0.72 | 1.50 | -90.1% (-64.2%) |
| 2023 | 約 83% | 72 日 | 0.60 | 1.13 | +15.5% (+155.6%) |
| 2024 | 約 112% | 109 日 | 0.53 | 1.14 | +47.7% (+121.3%) |
| 2025 | 約 114% | 114 日 | 0.68 | 1.83 | -59.8% (-6.3%) |
| 2026 (12-12 まで) | 約 85% | 61 日 | 0.65 | 1.12 | -64.9% (-45.7%) |

- 上場 (2020-08-15) からの高値は初日の 23.255 USDT、安値は 2026-12-04 の 0.1135 USDT。
- 2022 年から 2026 年まで、上げた年も下げた年も、5 年続けて BTC より成績が悪い (2021 年だけ上回った)。発行が続く通貨であることと合う (因果は推測)。

### 過去の大きな出来事: 創業者の借入と清算

創業者の Michael Egorov は、自分の CRV を担保に、複数の貸し借りの仕組みからステーブルコインを借りていた。CRV が下がると担保が清算されて市場で売られる、という心配が値段に出る。金額は報道ごとに幅がある (すべて二次情報)。

| 時期 | 出来事 | CRV の値動き (Binance 現物の日足、実測) |
|---|---|---|
| 2023-07-30 | **Vyper の事故。** Curve のプールを書いている言語 Vyper の特定の版 (0.2.15・0.2.16・0.3.0) に、再入を防ぐ仕組みの不具合があり、いくつかのプール (alETH・pETH・msETH・CRV/ETH) から資金が抜かれた。被害の額は報道で幅がある: 当初 4,700 万ドル → 6,100 万ドル超 (Cointelegraph)、5,200 万ドル (Decrypt)。7,000 万ドルとする報道もあるが本文は取得できなかった (未確認)。プールごとでは alETH 1,360 万ドル、pETH 1,140 万ドル、msETH 160 万ドル、Curve のプールから 3,200 万 CRV (2,200 万ドル超) (Cointelegraph)。一部はあとで返された | 07-30 に -14.2% (BTC -0.2%)、07-31 に -10.3% (BTC -0.2%)。08-01 の安値は 0.482 USDT で、事故の前日の終値 0.737 から -34.6%。その日の終値は +8.5% |
| 2023-08 | 創業者は当時 約 1 億ドルを借りていた (Cointelegraph。Decrypt は約 1.1 億ドル)。担保は CRV の流通量の 47% (Cointelegraph)。借入先は Aave と Frax (Fraxlend) など。枚数 (約 4.6 億 CRV) と、ほかの借入先 (Abracadabra・Inverse) は検索結果の要約だけで、本文は未確認。清算を避けるため、1 枚 約 0.40 ドルの相対取引で CRV を売って返済に充てた。売った量は時点で違う: 08-04 までに 3,925 万 CRV・1,580 万ドル (Cointelegraph)、1.06 億 CRV・約 4,240 万ドル (Decrypt が引いた集計。The Block は 4,600 万ドルと書く)、08-06 までに 30 の相手に 1.4265 億 CRV・5,706 万ドル (Binance Square の記事)。08-06 の時点で担保は 2.698 億 CRV、借入は約 4,870 万ドルに減っていた (同じ記事) | 事故の前日から 08-31 の終値まで -38.6% (BTC -11.6%)。08 月の安値は 0.440 USDT (08-25) |
| 2024-06-13 | **清算。** 前日の時点で、約 1.41 億ドル分の CRV を担保に約 9,570 万ドルを借りていた (Arkham の集計を引いた Decrypt)。借入先は Inverse・UwU Lend・Fraxlend・LlamaLend (The Block。Arkham は「5 つの仕組み」と書く)。この日に大半が清算され、残りは担保 1.1187 億 CRV (約 3,387 万ドル)・借入 約 2,060 万ドルになった (Lookonchain の集計を引いた Cryptonomist)。約 1,000 万ドルの不良債権が出て、創業者は「93% を返した。残りも返す」と投稿した (同じ記事。不良債権が出た場所は記事の本文では確かめられなかった) | 06-13 に -20.5% (BTC -2.2%)。日中の安値は 0.219 USDT で、前日の終値 0.3605 から -39.3%。月末まで戻らず、06-30 の終値は 0.2856 |
| 2024-12-19 | 「創業者が再び清算された」という報道の題がある (CoinDesk。本文は読めず、量は未確認) | 12-18 に -13.7% (BTC -5.6%)、12-19 に -11.7% (BTC -2.7%) |
| 2025-10-10 | 相場全体の急落 (創業者の件ではない) | 終値 -31.6% (BTC -7.3%)。日中の安値は前日の終値から **-75.3%** (BTC -16.2%) |

- 2 回とも、BTC がほぼ動かない日に CRV だけが 2〜4 割下げた。2023 年のきっかけは外の事故 (Vyper) で、下げを大きくしたのは担保の清算の心配。2024 年のきっかけは、読んだ記事では確かめられなかった (「UwU Lend のハッキングのあとの売り」という創業者の側の説明があるとされるが、出典は未確認)。
- 創業者のいまの持ち高と借入は調べていない (未確認)。2024-06 の清算のあと、持ち高は約 3,400 万ドル分に減ったと報じられている (The Defiant の記事の冒頭。二次情報)。
- 2025-12-15 に、創業者が 2026 年の開発費として 1,745 万 CRV (約 660 万ドル) を開発会社 (Swiss Stake AG) に交付する案を出した (Cointelegraph の本文)。**この案は投票で否決された** (The Defiant の本文。反対 54.46%・賛成 45.54%、日付は 2025-12-24 ごろ、という数字は検索結果の要約だけで確認)。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (Hyperliquid は 1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (Hyperliquid は 2026-09-14 16:00〜2026-12-13 15:00 UTC の 2,160 回、Binance は 2026-09-14 16:00〜2026-12-13 08:00 UTC の 270 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | 0.00075% | 約 6.6% | 16% |
| | 直近 30 日 | -0.00049% | 約 -4.3% | 40% |
| | 直近 7 日 | -0.00192% | 約 -16.8% | 76% |
| Binance 先物 (8 時間ごと) | 直近 90 日 | 0.00329% | 約 3.6% | 28% |
| | 直近 30 日 | -0.00081% | 約 -0.9% | 48% |
| | 直近 7 日 | -0.00003% | 約 -0.0% | 29% |

- **直近 30 日は売り持ちが払う側に寄っている。** Hyperliquid では直近 7 日の 76% の時間がマイナスで、平均は年率 約 -17%。Binance は直近 7 日でほぼ 0。場によって深さが違う。
- Hyperliquid は全体の 73% の時間が、ちょうど 0.00125%/時 (金利分だけ。年率約 11%)。90 日の最大は +0.0149%/時、最小は -0.0131%/時。直近 30 日は最大でも 0.00125%/時。
- Binance の CRVUSDT は 8 時間ごと。上下限は 1 回あたり ±2% (`fundingInfo`)。90 日の最大は 0.01%/回、最小は -0.0218%/回。
- Bybit 先物 (8 時間ごと、上下限 ±0.63%) は直近 90 日の平均が 0.00453%/回 (年率約 5.0%)、マイナスの回が 24%。直近 7 日も年率 約 4.1% でプラス。
- 年率換算は、期間の率の合計を日数で割って 365 を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`、Bybit `GET https://api.bybit.com/v5/market/funding/history`

## bot で扱うときの注意

- **薄い。** Binance 現物は 1 日 約 70 万〜400 万 USDT、Hyperliquid の板は上位 20 段で片側 約 4 万〜8 万ドル。BTC や ETH 用の注文の大きさをそのまま使うと、自分の注文で値段が動く。
- **刻みが粗い場がある。** Binance と Bybit は 1 刻みが約 8bp。指値で幅を取る・詰めるつもりなら、1 刻みの重みが大きい。Hyperliquid は約 0.8bp。値段がさらに下がると、同じ刻みの重みはもっと大きくなる。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 5) 桁まで。0.1 ドル以上 1 ドル未満では 0.00001 ドル刻み。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **大口の担保の清算で、BTC と無関係に落ちる。** 2023-07 と 2024-06 は、BTC がほぼ動かない中で安値 -35〜-39%。貸し借りの仕組みに積まれた CRV の担保の量は公開情報 (チェーン上) だが、このページでは追っていない。
- **急落時は板が抜ける。** 2025-10-10 の Binance 現物の安値は前日の終値から -75%、2026-12-04 は -30%。損切りの指値が飛ぶ前提で考える。
- **BTC で隠せるのは 6〜7 割。** 相関 0.63〜0.76、ベータ 0.81〜1.12 (年によっては 1.5〜1.8)。独自の上げ下げが残る。
- **荒れ方。** 1 年で 5% 超の日が 65 日 (約 6 日に 1 日)。
- **発行が続く。** 1 日 約 26.6 万枚 (いまの値段で約 3.4 万ドル分) が流動性を出した人に配られる。Binance 現物の 1 日の代金 (約 70 万〜400 万 USDT) に対して小さくない (計算)。毎年 8 月に約 16% 減る。
- **funding の向きが変わる。** 90 日で見るとプラス、直近 30 日は Hyperliquid と Binance でマイナス。Bybit はプラスのまま。
- **場ごとに funding の間隔が違う。** Hyperliquid は 1 時間、Binance と Bybit は 8 時間。比べるときは 1 時間あたりか年率にそろえる。
- **最大レバレッジは 10 倍** (Hyperliquid、公開 API `meta` の値)。数量は 0.1 CRV 刻み。
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance と Bybit は 5 USDT 以上。
- **Curve の仕組みの事故が値段に出る。** 2023-07 の Vyper、2026-11 の手数料を換える仕組みの事故 ([[実測結果]] の 15。この日の CRV は -4.4%、BTC -2.1%)。Curve のプールに資産を置きながら CRV も持つと、偏りが重なる。

## 出典

一次情報 (すべて 2026-12-14 に確認):

- https://docs.curve.finance/user/curve-tokens/crv (上限、配分、アンロックの終了、毎年 8 月に 16% 減)
- https://docs.curve.finance/user/vecrv/what-is-vecrv (ロックの期間、veCRV の式)
- https://docs.curve.finance/user/vecrv/revenue 、 https://docs.curve.finance/user/yield/revenue (手数料の元手、crvUSD での配分、木曜、2024-06-20 に 3CRV から変更)
- https://docs.curve.finance/user/dao/gauge-weights (発行先の投票)
- https://docs.curve.finance/user/curve-tokens/crvusd 、 https://docs.curve.finance/user/yield/scrvusd (crvUSD と scrvUSD、利息の分け方)
- https://docs.curve.finance/developer/fees/overview (手数料を集めて換える流れ)
- CRV のコントラクト `0xD533a949740bb3306d119CC777fa900bA034cd52` (`rate()`・`start_epoch_time()`・`totalSupply()`)、veCRV のコントラクト `0x5f3b5DfEb7B28CDbD7FAba78963EE202a494e2A2` (`supply()`・`totalSupply()`)。公開の Ethereum のゲートウェイ `https://gateway.tenderly.co/public/mainnet` で `eth_call`
- Curve の公開 API `https://api.curve.finance/v1/getWeeklyFees`・`/getCrvCircSupply`・`/getCrvusdTotalSupply`
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size

二次情報 (2026-12-14 に確認):

- https://cointelegraph.com/news/curve-vyper-exploit-whole-story-so-far (2023-08-04。Vyper の版、プールごとの額、被害 6,100 万ドル超、3,200 万 CRV、借入 約 1 億ドルと流通量の 47%、0.40 ドルの相対取引。本文を確認)
- https://decrypt.co/151336/curve-finance-chaos-is-110-million-gut-check-defi (2023-08-05。被害 5,200 万ドル、借入 約 1.1 億ドル、売却 1.06 億 CRV・4,240 万ドル。本文を確認)
- https://www.binance.com/en/square/post/923169 (2023-08-06 までの売却 1.4265 億 CRV・5,706 万ドル、残りの担保と借入。本文を確認)
- https://blockworks.co/news/curve-suffers-exploit (2023-07 の被害額。取得できず (403)、本文は未確認)
- https://www.theblock.co/post/299864/curve-founder-loan-positions-liquidation-risk (2024-06-13 の清算。1.4 億ドル分の CRV、借入先の 4 つ、2023-08 の 1.06 億 CRV の売却。本文を確認)
- https://decrypt.co/235149/curve-founder-liquidation-crv-token (2024-06-13。1.41 億ドル分の CRV と 9,570 万ドルの借入、5 つの仕組み。本文を確認)
- https://en.cryptonomist.ch/2024/06/14/crypto-defi-the-founder-of-curve-is-liquidated-after-borrowing-100-million-in-stablecoin-and-decides-to-repay-the-bad-debt/ (清算のあとの残り、不良債権 約 1,000 万ドルと 93% の返済。本文を確認)
- https://thedefiant.io/curve-finance-founder-michael-egorov-suffers-massive-liquidations (2024-06。持ち高 約 3,400 万ドル。冒頭だけ確認)
- CoinDesk「Founder of DeFi Giant Curve Gets Liquidated Again as CRV Slumps」(2024-12-19。題だけ確認。本文は取得できず)
- https://cointelegraph.com/news/curve-founder-proposes-17m-crv-grant (2025-12-15。1,745 万 CRV の交付の提案。本文を確認)
- https://thedefiant.io/curve-dao-rejects-usd6-2-million-swiss-stake-funding-proposal (交付の案の否決。本文を確認。票の割合は載っていない)
- https://news.curve.finance/curve-monthly-recap-may-june-2026/ (Curve の月報、2026-07-08。LlamaLend v2 の発表は 06-10。本文を確認)
- crvUSD の数え方: https://github.com/curvefi/curve-api (`routes/v1/getCrvusdTotalSupplyNumber.js`)、https://github.com/DefiLlama/peggedassets-server (`src/adapters/peggedAssets/crvusd/index.ts`)
- DefiLlama `https://api.llama.fi/tvl/curve-dex`・`/summary/fees/curve-finance`・`https://stablecoins.llama.fi/stablecoin/110` (預かり額、収益、crvUSD の発行量)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (流通量と時価総額)

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages9.py`。`python3 -I scripts/pages9.py CRV`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (CRVUSDT と BTCUSDT の日足。直近 366 本、2020-08 からの全部、出来事の日)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/fundingRate`、`/fundingInfo`、`/openInterest`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Bybit: `https://api.bybit.com/v5/market/tickers`、`/instruments-info`、`/funding/history`
- OKX: `https://www.okx.com/api/v5/market/ticker`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/CRV-USD`、`/stats`、`/ticker`
- 国内: bitFlyer `/v1/markets`、bitbank `/v1/spot/pairs`、GMO コイン `/public/v1/symbols`、Coincheck `/api/exchange_status`、BitTrade `/v1/common/symbols`

## 検証

2026-12-14 (別の担当が数字・日付・記述を出典・コントラクト・公開 API で照合。約 180 件)

- 計算: `scripts/pages9.py` を読み、ボラ (対数収益率の標準偏差 × √365)・相関とベータ (普通の騰落率)・funding の年率 (合計 ÷ 日数 × 365)・騰落率・年ごとの切り方が決まりどおりなのを確かめた。`python3 -I scripts/pages9.py CRV` の出力と本文を突き合わせ、書きかけや食い違いは無かった。別に書いた `scripts/verify_pages8_9.py` で CRVUSDT と BTCUSDT の日足 (直近 366 本と 2020-08 からの全部)、出来事の日、Hyperliquid・Binance・Bybit の funding を取り直し (funding の窓は書いた人の取得時刻に合わせた)、表の値はすべて合った。
- コントラクト: 別のゲートウェイ (`ethereum-rpc.publicnode.com`) で読み直した。`rate()` 3.080983 枚/秒 (1 日 266,197 枚、1 年 97,161,875 枚)、発行の年の開始 2026-08-12 22:17 UTC、次に減る日 2027-08-12 ごろ、`totalSupply()` 約 24.42 億、veCRV のロック 841,872,540 CRV (34.5%)、veCRV の合計 約 7.71 億が一致。関数のセレクタは公開の署名データベースで確かめた。
- 記述: 公式文書 6 ページ (上限、配分、アンロックの終了、8 月に 16% 減、veCRV の式、手数料の元手と crvUSD での配分、木曜 00:00 UTC、2024-06-20 に 3CRV から変更、scrvUSD に最大 50%、凍結できないという記述、FAQ の 4.96%) を照合して一致。`getWeeklyFees` の合計、DefiLlama、CoinGecko も一致。
- 直したもの:
  - crvUSD の発行量の差 (未確認 → 埋めた)。Curve の API は「借りた分 + YieldBasis 向け + PegKeeper」、DefiLlama はそれに LlamaLend の貸し手役への発行 6,000 万を足している。部品をコントラクトから読んで両方の値を再現した。
  - 開発費の交付の提案は「2026 年」ではなく 2025-12-15。投票で否決された (未確認 → 埋めた)。
  - Vyper の事故の被害額を、本文を読めた記事の数字に直した (5,200 万〜7,000 万 → 当初 4,700 万、のち 6,100 万ドル超。5,200 万ドルとする記事もある。7,000 万は未確認)。プールごとの額を足した。
  - 2023-08 の担保 (4.275 億〜4.6 億 CRV) と借入先は本文で確かめられた範囲 (流通量の 47%、Aave と Frax) に直し、売却の量を時点ごとに書き分けた。
  - 2024-06 の清算: 不良債権を「数日で返した」→「93% を返し、残りも返すと投稿した」。清算のあとの残りの担保と借入を足した。「UwU Lend のハッキングのあとの売り」という説明は出典を確かめられず、未確認とした。
  - 公式文書の配分の割合と枚数が合っていないこと (57% と 18.79 億枚) を注記した。ひとことでの「借りていて」を過去の話に直した。06-11 の上げに LlamaLend v2 の発表日 (06-10) を足した。
- 残った未確認: 取引手数料のうち veCRV に回る割合、FAQ の「4.96%」の時点、Curve の API と DefiLlama の収益の差、ロックの内訳 (Convex など)、創業者のいまの持ち高と借入、2024-12-19 の清算の量、2024-06 の下げのきっかけ、2023-08 の担保の枚数、10-08 の下げの理由、OKX の刻み。相場の値 (出来高・気配・建玉) は書いた人の取得時刻の値で、約 5 時間半後の取り直しとの差は 1〜3 割 (日曜の出来高の減り方で説明できる範囲)。
