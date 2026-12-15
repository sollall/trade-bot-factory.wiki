# USDT (Tether)

確認日: 2026-12-10 (実測値は 2026-12-09 21:11〜21:20 UTC ごろに取得)。2026-12-15 に追記 (「2026-12-15 追記」と書いた箇所。その実測値は 2026-12-14 22:17〜22:24 UTC ごろ、日本時間 12-15 07:17〜07:24 に取得)

## ひとことで

- Tether 社が出す、1 USDT = 1 米ドルを目指すステーブルコイン。流通は約 1,720 億ドルで一番大きい。Binance の現物・先物の建値 (BTCUSDT など) はこれ。
- 1:1 で直接ドルに換えられるのは、Tether の審査を通った口座だけで、最低 10 万ドル、手数料は「1,000 ドルか 0.1% の大きいほう」。個人は取引所で売るしかない。
- **過去に 2 回大きく外れた。** 2018-10-15 に Kraken で 0.92 ドル前後 (報道)、2022-05-12 に Coinbase で 0.941 ドル (1 時間足の安値、実測)。
- **いまも USDC より少し安い。** Coinbase USDT-USD の直近 90 日の日足終値は 0.99764〜0.99987 (実測)。取得時の 24 時間の安値は 0.991。
- 日本の登録業者では買えない (2026 年時点の報道)。EU では Binance などが 2025-03-31 に EEA の利用者向けの現物ペアを外した。
- **2026-12-15 追記:** 流通は 1 年で約 7% 減った (約 1,862 億 → 約 1,724 億ドル)。米ドル建ての板では、1 分だけ 1〜2% 安く付く約定が 1 年に 20 日ほどある (終値はほぼ動かない)。相場の急落のときは逆に **高く** なる: 2025-10-10 は Coinbase で一時 1.07 ドルまで付いた (実測)。チェーンごとに出金の手数料と待ち時間が大きく違う。

## 何のための通貨か

- **発行体:** Tether。2025-01-13 に、エルサルバドルでデジタル資産サービス事業者 (DASP) の免許を得て本拠を移すと発表した (それまでは英領バージン諸島の登記と報じられている)。移転が済んだかは **未確認**。[The Block](https://www.theblock.co/amp/post/334283/tether-poised-to-relocate-to-el-salvador-after-securing-dasp-license)、[Bloomberg Law](https://news.bloomberglaw.com/crypto/tether-to-relocate-hq-to-el-salvador-following-license-approval)
- **裏付け:** 公式は「Tether の準備金で 100% 裏付け」「発行体の資産は負債を上回る」と書く。流通量は通常毎日公開。[Tether Transparency](https://tether.to/en/transparency/) (金額の欄は自動の取得では読めなかった)
- **開示:** BDO による四半期ごとの保証報告 (attestation。監査ではなく、ある時点の資産と負債の確認)。2026-09-30 時点の報告 (2026-10-30 公表) は、資産約 1,914.5 億ドル、負債約 1,835.0 億ドル、超過分約 79.5 億ドルと報じられている。準備金の中心は米国債で、ほかに貴金属約 191 億ドル、BTC 約 84 億ドルを含む (報道による。原本は **未確認**)。[Forkast](https://forkast.news/tethers-q3-reserve-buffer-rises-to-7-95b-bdo-assurance-covers-september-30-only/)、[Bitcoin.com News](https://news.bitcoin.com/finance/tether-reports-1-5b-q3-profit-total-reserves-reach-191-5b/)
  - 準備金に BTC と金のように値が動くものが入っている点が USDC と違う。超過分 (約 4%) がその値下がりの受け皿になる。
- **償還の仕組み (公式の手数料ページ):** [tether.to/en/fees](https://tether.to/en/fees/)
  - 発行・償還とも最低 10 万ドル。
  - 発行の手数料 0.1%、償還の手数料は 1,000 ドルか 0.1% の大きいほう。
  - 口座の審査に 150 ドル (USDT で払う。返金されないが、償還の一部にできる)。
  - 口座を認めるかは Tether の判断 (報道による)。
- **チェーン:** 流通の内訳 (DefiLlama、2026-12-09 取得): Tron 約 907 億、Ethereum 約 650 億、BSC 約 92 億、Solana 約 21 億、Arbitrum 約 10 億ドル。Tron が一番多い点が USDC (Ethereum が中心) と違う。

### 流通量の動きとコントラクト (2026-12-15 追記)

取得は 2026-12-14 22:17〜22:24 UTC (日本時間 12-15 07:17〜07:24)。

- **流通は減っている。** DefiLlama の日次の値で、2026-12-14 は約 1,724 億ドル。30 日前は約 1,754 億、90 日前は約 1,834 億、1 年前 (2025-12-14) は約 1,862 億、2 年前は約 1,401 億ドル。1 年で約 −7%、直近 90 日で約 −6%。減った理由は調べていない (**未確認**)。同じ 1 年で USDC も約 −11% ([[USDC]])。
- **チェーンごとの内訳 (億ドル、DefiLlama、2026-12-14):** Tron 906.9、Ethereum 649.6、BSC 91.8、Solana 21.4、Arbitrum 10.4、Polygon 7.2、Plasma 5.8、TON 5.0、Aptos 4.8、Mantle 4.2、OP Mainnet 3.5、Avalanche 3.2。Tron と Ethereum で全体の 90%。
- **Ethereum のコントラクト** (`0xdAC17F958D2ee523a2206206994597C13D831ec7`) を公開の RPC で読んだ値:
  - `totalSupply` は約 802.8 億。DefiLlama の Ethereum 分 (約 649.6 億) より約 153 億多い。差は、発行の枠は作ったがまだ外に出していない分と見る (推測)。
  - 全体の停止 (`paused`) は false、別のコントラクトへの切り替え (`deprecated`) も false。
  - **送金に手数料をかける仕組みがコントラクトにあるが、いまは 0** (`basisPointsRate` と `maximumFee` がどちらも 0)。発行者が値を変えれば、送った額より少なく届くことになる。
- **古いチェーンの扱い。** Tether は 2025-07 に、Omni・Bitcoin Cash SLP・Kusama・EOS・Algorand の 5 つで 2025-09-01 に償還をやめて残りを凍結すると発表し、2025-08-30 に凍結は取りやめた。送金は続けられるが、この 5 つでは発行も償還もしない (報道。[Cointelegraph 2025-08-30](https://cointelegraph.com/news/tether-drops-plan-to-end-usdt-on-five-chains)、[The Block 2025-07-11](https://www.theblock.co/news/markets/2025-07-11-tether-to-sunset-usdt-on-five-legacy-blockchains-including-algorand-and-omni-362269))。「USDT」と名の付くものが、どのチェーンでも同じように扱われるわけではない。
- 凍結の権限と実績、米国向けの別のトークン (USAT)、規制の予定は [[ステーブルコインの比較]]。ほかのチェーンに持ち出す USDT0 は [[ラップトークンの比較]]。

## 過去のペッグ外れ

| 時期 | きっかけ | 深さ | 戻り | 出典 |
|---|---|---|---|---|
| 2018-10-15 | 準備金と銀行への不安。Bitfinex が法定通貨の入金を止めた | Kraken で 0.92〜0.925 ドル、Bittrex で 0.90〜0.907 ドル (報道) | 戻るまでの時間は **未確認** | [The Block](https://www.theblock.co/news/markets/2018-10-15-is-a-tether-bank-run-underway-1759)、[Bitcoin Magazine](https://bitcoinmagazine.com/business/tethers-peg-slips-bitcoin-price-distorted-across-market) |
| 2022-05-11〜13 | UST (Terra) の崩壊の直後 | Coinbase USDT-USD の 1 時間足で安値 **0.941** (2022-05-12 07:00 UTC の足)。日足の終値は 05-11 が 0.996、05-12 が 0.998 (実測) | 05-13 の安値 0.996、05-15 以降は 0.998 以上 (実測) | Coinbase 公開 API (下の「出典」) |
| 2026-12 (取得時) | 不明 (調べていない) | Coinbase USDT-USD の 24 時間の安値 0.991、終値は 0.99975 (2026-12-09 21:11 UTC、実測) | — | 同上 |

- 2022-05 のとき、同じ日の Binance USDCUSDT の日足終値は 1.003〜1.006 で、USDT は USDC に対しても 0.3〜0.6% 安かった (実測)。
- 外れ方は「一瞬深く落ちて、同じ日か数日で戻る」形が 2 回とも。償還が動き続けたかどうか (2022-05 に Tether が大量の償還に応じたという報道はある) はこのページでは **未確認**。

### 1 年ぶんの細かい外れと、上に外れた日 (2026-12-15 追記)

Coinbase USDT-USD の日足 366 本 (2025-12-14〜2026-12-14) と、外れた日の 1 時間足・1 分足。

- **終値はほぼ動かない。** 1 年の終値は 0.99764〜1.00048、平均 0.99934。1 ドル以上で引けた日は 366 日のうち 45 日で、直近 90 日は 1 日も無い。
- **下ひげは「1 分だけ」の約定。** 安値が 0.995 を割った日は 1 年で 22 日、0.99 を割った日は 6 日。いちばん深いのは 0.98 (2026-05-26)。中身を 1 分足で見ると、2026-12-09 の 0.991 は 07:06 UTC の 1 分だけ、2026-02-06 の 0.9875 は 05:54 UTC の 1 分だけで、その 1 時間の終値は 0.999 前後に戻っている。上の表の「2026-12 (取得時)」の行はこの種類で、外れが続いたわけではない。
- **上ひげもある。** 高値が 1.005 を超えた日は 1 年で 12 日 (直近では 2026-12-02、12-04、12-12。どれも 1.009 前後)。

| 日付 (UTC) | 何が起きたか | Coinbase USDT-USD | ほかの場 |
|---|---|---|---|
| 2022-05-12 | UST の崩壊 (上の表) | 1 時間足の安値 0.941 | Bitstamp USDT/USD の 1 時間足の安値は **0.91011** (07:00 の足。終値は 0.991)。場で深さが違う |
| 2023-03-11 | USDC が外れた日 ([[USDC]]) | **上に** 外れた。1 時間足の高値 1.02659 (02:00 の足)、終値の最大 1.01497 (終値の最大は 03-12 UTC の足。03-11 の中だけなら 1.01299。2026-12-15 の検証) | — |
| 2025-10-10 | 相場の急落 (約 190 億ドルの清算、[[Hyperliquid]]) | **上に** 外れた。1 分足で 21:33 から 20 分あまり、1.005 を超える約定がほぼ毎分あり、高値は **1.07264** (21:45)。1 分足の終値は 1.00〜1.05 | Binance USDCUSDT は 21:46 に安値 0.985 (USDT が USDC より 1.5% 高い) |
| 2026-02-05・06 | BTC が −14.0% の日とその翌日 | 02-05 に高値 1.00893、02-06 に安値 0.9875 (1 分だけ) | Binance USDCUSDT は 1.0002〜1.0024 |
| 2026-12-03・04 | BTC が −10.3%、−13.9% の日 | 安値 0.99754、高値 1.0087。0.995 を割った分は無い | Binance USDCUSDT は 1.0008〜1.0018 (12-04 23:09 に 1.02125 の約定が 1 つ) |

- **不安が USDT 自身にあるときは下に、相場全体が急落するときは上に外れる。** 2022-05 は下、2023-03 (USDC の不安) と 2025-10 (急落) は上。急落のときは、証拠金を足すための USDT が買われる側になる (推測)。
- **USDT が上に外れているあいだ、USDT 建ての値段はドルで見るより安く出る。** 2025-10-10 の 21:35〜21:46 は、1 分足の終値で 1 USDT が 1.00〜1.05 ドルだった。この数分の「Binance の BTCUSDT」と「Coinbase の BTC-USD」の差には、この分が入っている。

## 流動性と主な取引の場 (実測)

| 場 | ペア | 24h / 平均の出来高 | 刻み・最小 |
|---|---|---|---|
| Binance 現物 | 主要な通貨の建値 (BTCUSDT など) | BTCUSDT は 1 日 数十億 USDT ([[BTC]]) | 銘柄ごと |
| Binance 現物 | USDCUSDT | 24h 約 19.2 億 USDT | 価格 0.00001 / 数量 1 USDC / 最小 5 USDT |
| Binance 先物 | USDⓈ-M の証拠金・建値 | — | 銘柄ごと |
| Coinbase Exchange | USDT-USD | 24h 約 3,540 万 USDT、直近 30 日の平均 1 日 約 4,040 万 USDT | 価格 0.00001 / 数量 0.01 / 成行の最小 1 USD |
| Coinbase Exchange | USDT-USDC | 24h 約 376 万 USDT | 価格 0.0001 / 数量 0.01 |

- 取得時の値: Coinbase USDT-USD 0.99975 (24h 高値 1.00003、安値 0.991)。Coinbase USDT-USDC 0.9998。Binance USDCUSDT 1.00024。どれも「USDT が 0.02〜0.03% 安い」で揃っている。
- 直近 90 日の Coinbase USDT-USD の日足は、終値が 0.99764〜0.99987、安値の最小が 0.989 (0.98905、2026-11-02。2026-12-15 の検証で直した。前は「0.99」)。1 ドルを上回って引けた日は無い。
- 出典 (公開 API): Coinbase `GET /products/USDT-USD`・`/stats`・`/candles`、`/products/USDT-USDC` (`https://api.exchange.coinbase.com`)、Binance `GET /api/v3/ticker/24hr`・`/exchangeInfo`・`/klines` (`https://data-api.binance.vision`)

### ほかの場と、取得時の値 (2026-12-15 追記)

取得は 2026-12-14 22:17〜22:24 UTC。

| 場 | ペア | 24h の代金 | 最良気配 |
|---|---|---|---|
| Kraken | USDT/USD | 約 1.71 億 USDT | 0.99905 / 0.99906 |
| Coinbase Exchange | USDT-USD | 約 3,630 万 USDT (直近 30 日の平均は 1 日 約 3,720 万) | 0.99909 / 0.9991 |
| Coinbase Exchange | USDT-USDC | 約 863 万 USDT | — |
| Binance 現物 | USDCUSDT | 約 16.8 億 USDT | 1.00073 / 1.00074 |
| Bybit 現物 | USDCUSDT | 約 1.70 億 USDT | 1.0007 / 1.0008 |
| OKX 現物 | USDC-USDT | 約 1.40 億 USDT | 1.00073 / 1.00074 |
| Kraken | USDC/USDT | 約 2,430 万 USDC | 1.0007 / 1.0008 |

- **米ドル建ての板は Kraken のほうが大きい。** 取得時の 24h は Coinbase の約 4.7 倍。米ドルとの差を見るなら、Coinbase だけでなく Kraken も読める。
- **どの場でも同じ向き。** USDT は米ドルに対して約 −0.09% (Coinbase 0.9991、Kraken 0.99905)、USDC に対して約 −0.07% (4 つの場で 1.0007〜1.0008)。場による違いは 0.01% ほど。
- 出典 (公開 API): Kraken `/0/public/Ticker`、Coinbase `/products/USDT-USD/stats`・`/ticker`・`/candles`、Binance `/api/v3/ticker/24hr`・`/ticker/bookTicker`、Bybit `/v5/market/tickers`、OKX `/api/v5/market/ticker`

## 値動きの癖

- ドルに連動するように作られているので、BTC との連動やボラティリティは該当しない。見るのは「1 ドルからどれだけ外れるか」と「USDC との差」。
- 平常時の外れは 0.1〜0.3% 程度で、直近 90 日は一貫して 1 ドルを少し下回っている (Coinbase の米ドル建て)。

## 先物の資金調達率 (funding)

- USDT そのものの無期限先物は主な場には無い (USDT は証拠金・建値の側)。該当しない。
- Binance USDⓈ-M の funding の受け払いは USDT。[[Binance]]

## bot で扱うときの注意

- **「USDT 建て = ドル建て」ではない。** Binance の BTCUSDT と Coinbase の BTC-USD の差には、USDT のドルからの外れ (いまは 0.02〜0.2%) が入っている。[[Coinbase]] の「建値は約 −5〜−10 bps ずれる」もこの分を含む。場をまたぐ裁定や価格の合成では、USDT-USD を別に読んで直す。
- **Hyperliquid のオラクル価格は USDT 建ての現物から作られ、証拠金は USDC。** USDT と USDC がずれると、オラクルと自分の証拠金の単位がずれる。[[BTC]]
- **外れるときは一瞬で深い。** 2022-05 は 1 時間足で 6% 近く落ちた。USDT 建ての損切りや証拠金の計算は、USDT 自体の値を前提にしない作りにする。
- **USDT の板は場によって薄い。** Coinbase の USDT-USD は 1 日 数千万ドル規模で、Binance の主要ペアよりずっと小さい。 (2026-12-15 追記: Kraken の USDT/USD は取得時の 24h で約 1.71 億 USDT あり、Coinbase より大きい)
- **日本からの扱い:** 国内の登録済みの暗号資産交換業者・電子決済手段等取引業者で USDT を扱うところは無い (2026-07 時点の報道)。日本の居住者が持つこと自体は違法ではないとも報じられている。2026-05 に金融庁が外国で発行されたステーブルコインの国内での扱いの要件を府令で明確にしたという資料があるが、USDT が対象になるかは **未確認**。[CoinPost](https://coinpost.jp/crypto/stablecoin/usdt/)、[News On Japan](https://newsonjapan.com/article/150889.php) GMO コインと bitbank の公開 API の銘柄一覧 (2026-12-09 取得) に USDT は無い。
- **EU:** Binance は MiCA に合わないステーブルコイン (USDT を含む) の現物ペアを、EEA の利用者向けに 2025-03-31 23:59 UTC で外した。残高は Binance Convert で売れる。先物では引き続き使えると報じられている。[Binance 公式告知](https://www.binance.com/en/support/articles/bcaa1f68d6a6450099056ff694ad6c46)、[Cointelegraph](https://cointelegraph.com/news/binance-halt-spot-usdt-trading-eea-mica-compliance)

### 入出金のチェーン (2026-12-15 追記)

Bitget と KuCoin の公開 API (鍵なしで読める) から、USDT の出金の手数料と入金に要る承認の数 (2026-12-14 22:19 UTC)。Binance・Bybit・OKX の値は鍵が要るので見ていない。値は場ごと・日ごとに変わる。

| チェーン | Bitget: 出金の手数料 / 入金の承認 | KuCoin: 出金の手数料 / 入金の承認 |
|---|---|---|
| Tron (TRC-20) | 1.5 USDT / 3 | 1.99 USDT / 3 |
| Ethereum (ERC-20) | 1 USDT / 12 | 5.5 USDT / 64 (12 で先に反映) |
| BSC (BEP-20) | 0.01 USDT / 15 | 1 USDT / 60 (15 で先に反映) |
| Arbitrum | 0.1 USDT / 12 | 1 USDT / 1,900 (120 で先に反映) |
| Solana | 0.5 USDT / 5 | 1.5 USDT / 200 |
| Polygon | 0.07 USDT / 60 | 0.8 USDT / 300 (200 で先に反映) |
| Avalanche C-Chain | 0.04 USDT / 60 | 1 USDT / 32 |
| TON | 0.15 USDT / 10 | 0.5 USDT / 1 (メモが要る口と要らない口がある) |
| Aptos | 0.03 USDT / 10 | 0.5 USDT / 1 |
| Plasma | 0.012 USDT / 10 | 0.02 USDT / 20 |

- **同じ「USDT」でも、チェーンを間違えると届かない。** 送る側と受ける側で同じチェーンを選ぶ。取引所ごとに対応するチェーンが違う (Bitget は 12、KuCoin は 18 のチェーンを返した。止まっているチェーンもある)。
- **手数料は場で 100 倍違うことがある。** BSC は Bitget 0.01 USDT、KuCoin 1 USDT。最小の出金額もある (Bitget は 5 USDT、KuCoin は ERC-20 で 30 USDT)。
- **流通がいちばん多い Tron は、承認 3 つで速いが、手数料は 1.5〜2 USDT と安くはない。** 小さい額を何度も動かすと手数料の割合が大きくなる。
- **米ドルとの差を見る場は 2 つ読む。** Coinbase と Kraken の USDT/USD。1 分だけの下ひげ (上の節) は片方の場だけのことがあるので、1 つの場の安値で「外れた」と判定しない。
- **急落の数分は USDT が高くなる。** 2025-10-10 は最大 +7%。この間、USDT 建ての場と USD・USDC 建ての場の値段の差は、裁定の機会ではなく USDT の値段の分であることがある。
- **日本の取引所には無い。** 調べた 5 社 (bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade) の公開 API の銘柄一覧に USDT の組は無い (2026-12-14)。

## 出典

一次情報 (2026-12-10 に確認):

- https://tether.to/en/fees/ (最低額、発行・償還の手数料、審査の手数料)
- https://tether.to/en/transparency/ (裏付けの文言。金額の欄は読めず)
- https://www.binance.com/en/support/articles/bcaa1f68d6a6450099056ff694ad6c46 (EEA 向けの取り下げの告知。告知の題名と日付は検索結果で確認、本文は読んでいない)

二次情報 (報道):

- https://www.theblock.co/amp/post/334283/tether-poised-to-relocate-to-el-salvador-after-securing-dasp-license
- https://news.bloomberglaw.com/crypto/tether-to-relocate-hq-to-el-salvador-following-license-approval
- https://forkast.news/tethers-q3-reserve-buffer-rises-to-7-95b-bdo-assurance-covers-september-30-only/
- https://news.bitcoin.com/finance/tether-reports-1-5b-q3-profit-total-reserves-reach-191-5b/
- https://www.theblock.co/news/markets/2018-10-15-is-a-tether-bank-run-underway-1759
- https://bitcoinmagazine.com/business/tethers-peg-slips-bitcoin-price-distorted-across-market
- https://coinpost.jp/crypto/stablecoin/usdt/
- https://newsonjapan.com/article/150889.php
- https://cointelegraph.com/news/binance-halt-spot-usdt-trading-eea-mica-compliance

実測に使った公開 API (読み取りだけ、認証なし、2026-12-09 21:11〜21:20 UTC):

- Coinbase Exchange: `https://api.exchange.coinbase.com/products/USDT-USD/candles` (1 時間足 2022-05-11〜13、日足 300 本)、`/products/USDT-USD`、`/stats`、`/products/USDT-USDC`
- Binance: `https://data-api.binance.vision/api/v3/klines` (USDCUSDT)、`/ticker/24hr`、`/exchangeInfo`
- DefiLlama: `https://stablecoins.llama.fi/stablecoins?includePrices=true`
- GMO コイン `https://api.coin.z.com/public/v1/symbols`、bitbank `https://api.bitbank.cc/v1/spot/pairs`
- スクリプト: `scripts/pages.py` (`stable_history`)

### 2026-12-15 の追記の出典

二次情報 (2026-12-15 に確認):

- https://cointelegraph.com/news/tether-drops-plan-to-end-usdt-on-five-chains (2025-08-30。5 つのチェーンの凍結の取りやめ。本文を読んだ)
- https://www.theblock.co/news/markets/2025-07-11-tether-to-sunset-usdt-on-five-legacy-blockchains-including-algorand-and-omni-362269 (2025-07 の最初の発表。検索結果の要約で確認)
- DefiLlama `https://stablecoins.llama.fi/stablecoins?includePrices=true` (チェーンごとの内訳)、`https://stablecoins.llama.fi/stablecoincharts/all?stablecoin=1` (流通量の日次)

実測に使った公開 API (読み取りだけ、認証なし、2026-12-14 22:17〜22:24 UTC。スクリプトは `scripts/` にまだ置いていない):

- Coinbase Exchange `https://api.exchange.coinbase.com/products/USDT-USD/candles` (日足 366 本、2023-03・2025-10-10・2026-02・2026-12 の 1 時間足と 1 分足)、`/stats`、`/ticker`、`/products/USDT-USDC/stats`
- Bitstamp `https://www.bitstamp.net/api/v2/ohlc/usdtusd/` (2022-05-11〜13 の 1 時間足)
- Binance `https://data-api.binance.vision/api/v3/klines` (USDCUSDT の 1 分足)、`/ticker/24hr`、`/ticker/bookTicker`
- Kraken `https://api.kraken.com/0/public/Ticker`、Bybit `https://api.bybit.com/v5/market/tickers`、OKX `https://www.okx.com/api/v5/market/ticker`
- Ethereum の公開 RPC `https://ethereum-rpc.publicnode.com` (USDT のコントラクトの `totalSupply`・`paused`・`deprecated`・`basisPointsRate`・`maximumFee`)
- 入出金: Bitget `https://api.bitget.com/api/v2/spot/public/coins`、KuCoin `https://api.kucoin.com/api/v3/currencies/USDT`
- 国内 5 社 (bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade) の銘柄一覧

## 検証

2026-12-15: 別の目で確認。DefiLlama の流通量 (1,722.6 億ドル) とチェーンの内訳、1 年前・2 年前の値 (`stablecoincharts/all?stablecoin=1`)、Tether の手数料のページ (最低 10 万ドル、償還 1,000 ドルか 0.1% の大きいほう、発行 0.1%、審査 150 ドル)、Ethereum のコントラクトの `totalSupply` (約 802.8 億)・`paused`・`deprecated`・`basisPointsRate`・`maximumFee` (どれも 0)、Coinbase USDT-USD の 2022-05-12 の 1 時間足の安値 0.941、Bitstamp の 0.91011、2023-03 の高値 1.02659、2025-10-10 の 1 分足の高値 1.07264 (21:45)、1 年の日足 (終値 0.99764〜1.00048、安値 0.995 割れ 22 日・0.99 割れ 6 日・最安 0.98 は 2026-05-26、高値 1.005 超え 12 日) を公開 API で取り直し、合っていた。直したのは 2 点: 90 日の安値の最小「0.99」→「0.989 (2026-11-02)」、2023-03 の「終値の最大 1.01497」は 03-12 UTC の足だと注記。取得は 2026-12-15 10:45〜11:00 UTC ごろ。BDO の報告の金額 (原本)、エルサルバドルへの移転の完了、凍結額の累計、日本・EU の扱いの報道、入出金の手数料の表は確かめていない (**未確認** のまま)。
