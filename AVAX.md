# AVAX (Avalanche)

確認日: 2026-12-10 (実測値は 2026-12-09 21:11〜21:20 UTC ごろに取得)。2026-12-15 に追記 (「2026-12-15 追記」と書いた箇所。その実測値は 2026-12-14 22:17〜22:24 UTC ごろ、日本時間 12-15 07:17〜07:24 に取得)

## ひとことで

- Avalanche というチェーンの手数料とステーキングに使う通貨。BTC と比べるとずっと薄い (Binance 現物の 1 日の代金は直近 30 日の平均で約 1,570 万 USDT、実測)。
- 荒い。直近 1 年の実現ボラティリティは年率約 72% (BTC は約 47%)。1 年で高値 14.95 → 安値 5.00 USDT と、3 分の 1 になった (実測)。
- BTC との日次の相関は約 0.70、ベータは約 1.06 (直近 365 日、実測)。ただし BTC と関係なく 1 日 +23% 動いた日もある。
- Hyperliquid の無期限先物 (perp) の funding は BTC と違い、**直近 30 日は 7 割の時間がマイナス** (売り持ちが払う側)。
- **2026-12-15 追記:** 発行済みは約 4.77 億 AVAX (上限の 66%)、その 47% がステーキングに入っている (P-Chain の公開 API)。売買の中心は Binance の先物 (24h 約 4,800 万 USDT) で、現物の約 8 倍。2025-10-10 の急落では、終値は −27% だが日中は一時 −70% まで付けた (Binance 現物、実測)。

## 何のための通貨か

- Avalanche の主なネットワーク (Primary Network) の 3 つのチェーン (X / P / C) の共通の通貨。取引の手数料は AVAX で払う。[Avalanche Builder Hub: AVAX token](https://build.avax.network/docs/quick-start/avax-token)
  - C-Chain: Ethereum と同じ形 (EVM) のスマートコントラクトのチェーン。Chain ID は 43114。DEX やトークンはたいていここ。
  - P-Chain: バリデーターとステーキング、L1 (独自のチェーン) の作成。
  - X-Chain: Avalanche ネイティブのトークンの作成と送金。
- ステーキング: バリデーターは 2,000 AVAX 以上、委任は 25 AVAX 以上。期間はバリデーターが 48 時間〜1 年、委任が 2 週間〜1 年。報酬は稼働率 90% 以上が条件。[Builder Hub: How to stake](https://build.avax.network/docs/primary-network/validate/how-to-stake)
- 発行の上限は 7.2 億 AVAX。最初に 3.6 億を発行し、残りはステーキングの報酬として少しずつ出る。手数料は burn され (X / P / C と AVAX をガスに使う L1 の分)、burn した分は上限から戻らない。[Avalanche Tokenomics FAQ](https://support.avax.network/en/articles/6912428-tokenomics-faq) (いまの総量と burn の累計は **未確認**)

### 供給と手数料のいま (2026-12-15 追記)

取得は 2026-12-14 22:17〜22:24 UTC (日本時間 12-15 07:17〜07:24)。BTC は約 46,300 ドルで、12-03・12-04 の急落の 10 日後。

- **発行済みは約 4.772 億 AVAX** (P-Chain `platform.getCurrentSupply`、高さ 26,113,634)。上限 7.2 億の 66.3%。残りはステーキングの報酬としてだけ出る (上の Tokenomics FAQ)。
- **ステーキングは約 2.248 億 AVAX で、発行済みの 47.1%** (`platform.getTotalStake`)。バリデーターは 609、委任している人は約 5.1 万 (Avalanche の Data API `v1/networks/mainnet`。バリデーター自身の分が約 1.84 億、委任が約 0.41 億)。期間を決めて預ける方式なので、この分はすぐには売りに出てこない。
- CoinGecko (二次情報) は総量 約 4.720 億、流通 約 4.470 億、時価総額 約 25.1 億ドル (31 位)。P-Chain の値との差 約 520 万 AVAX は、burn された手数料の分と見る (推測。burn の累計そのものは確かめていない)。
- **C-Chain の手数料は安い。** 下限の base fee は 25 nAVAX から 1 nAVAX に下げられた ([ACP-125](https://build.avax.network/docs/acps/125-basefee-reduction)、状態は Activated)。取得時の base fee は約 7.5 nAVAX (`eth_baseFee`) で、ただの送金 (21,000 gas) なら約 0.00016 AVAX (約 0.001 ドル)。ほかのチェーンとの比較は [[チェーンの比較]]。
- **burn は発行済みに対して小さい。** C-Chain で払われた手数料は、2026-10-21〜11-19 の 30 日で合計 約 4.4 万 AVAX、1 日 約 1,460 AVAX (Avalanche の Metrics API `feesPaid`。取得時に返ってきた最新の日が 11-19 だった。単位は AVAX と読んだ)。
- **L1 (独自チェーン) のバリデーターは、2,000 AVAX を預ける代わりに継続の手数料を払う。** 下限は 1 秒 512 nAVAX で、月に約 1.33 AVAX ([ACP-77](https://build.avax.network/docs/acps/77-reinventing-subnets))。取得時もこの下限のまま (`platform.getValidatorFeeState` の price が 512)。この手数料も AVAX の需要と burn になるが、額は小さい。
- 最初に配った分 (チーム・財団・投資家など) のロック解除の予定は、今回は公式文書で確かめていない (**未確認**)。
- 米国の現物 ETF、国内の扱いなどは [[銘柄の特徴の比較]] の表 2。

## 流動性と主な取引の場 (実測)

| 場 | 24h の代金 | 最良気配 | 刻み・最小 |
|---|---|---|---|
| Binance 現物 AVAXUSDT | 約 945 万 USDT (直近 30 日の平均は 1 日 約 1,570 万 USDT) | 5.776 / 5.777 (約 1.7bp) | 価格 0.001 / 数量 0.01 AVAX / 最小 5 USDT |
| Binance 先物 AVAXUSDT (無期限) | 未取得 | 未取得 | 価格 0.001 / 数量 1 AVAX / 最小 5 USDT |
| Coinbase AVAX-USD | 約 74.6 万 AVAX (約 430 万 USD) | 未取得 | 価格 0.001 / 数量 0.00000001 / 成行の最小 1 USD |
| Hyperliquid AVAX perp | 約 346 万 USD | 5.7768 / 5.7769 | 数量 0.01 AVAX、価格は有効数字 5 桁かつ小数 4 桁まで (5 ドル台なら 0.0001)、最小の注文代金 10 USD、最大レバレッジ 10 倍 |
| bitbank AVAX/JPY (国内) | 未取得 | 未取得 | 価格の小数 3 桁 / 最小数量 0.0001 AVAX、手数料 maker −0.02% / taker 0.12% |

- 取得時の価格は約 5.77 ドル。
- Hyperliquid AVAX perp の建玉は約 148 万 AVAX (約 850 万ドル)。板の上位 20 段は買い約 6.9 万ドル、売り約 8.8 万ドル (1 回の取得)。BTC (上位 20 段で数百万ドル) とは桁が違う。
- GMO コインの公開 API の銘柄一覧 (2026-12-09 取得) に AVAX は無い。国内では bitbank にある。
- 出典 (公開 API): Binance `GET /api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、`/fapi/v1/exchangeInfo`・`/fapi/v1/fundingInfo`、Coinbase `GET /products/AVAX-USD`・`/stats`、Hyperliquid `POST /info` (`metaAndAssetCtxs`・`l2Book`・`fundingHistory`)、bitbank `GET /v1/spot/pairs`

### ほかの場を足した表 (2026-12-15 追記)

取得は 2026-12-14 22:17〜22:24 UTC。価格は約 5.61 ドル。上の表で「未取得」だった欄もここで埋めた。

| 場 | 24h の代金 | 建玉 | 刻み・最小・そのほか |
|---|---|---|---|
| Binance 先物 AVAXUSDT | 約 4,800 万 USDT (約 842 万 AVAX) | 約 724 万 AVAX (約 4,060 万ドル) | 最良気配 5.608 / 5.609 (約 1.8bp) |
| Bybit 先物 AVAXUSDT | 約 1,215 万 USDT | 約 2,930 万ドル | 価格 0.001 / 数量 0.1 AVAX / 最小 5 USDT / 最大 75 倍 |
| OKX 先物 AVAX-USDT-SWAP | 約 190 万 AVAX (約 1,070 万ドル) | 約 755 万ドル | 価格 0.001 / 最小 0.1 AVAX / 最大 50 倍 |
| Binance 現物 AVAXUSDT | 約 587 万 USDT | — | (上の表) |
| Coinbase AVAX-USD | 約 48.9 万 AVAX (約 274 万ドル) | — | (上の表) |
| Bybit 現物 AVAXUSDT | 約 175 万 USDT | — | 価格 0.001 / 数量 0.001 AVAX / 最小 5 USDT |
| Hyperliquid AVAX perp | 約 171 万ドル | 約 138 万 AVAX (約 777 万ドル) | (上の表) |
| OKX 現物 AVAX-USDT | 約 74 万 USDT | — | 最良気配 5.612 / 5.614 |
| Kraken AVAX/USD | 約 13.2 万 AVAX (約 74 万ドル) | — | 最良気配 5.606 / 5.609 |
| bitbank AVAX/JPY | 約 1.4 万 AVAX (約 1,270 万円、約 7.8 万ドル) | — | 最良気配 908.110 / 908.885 円 (約 8.5bp) |

- **先物が中心。** Binance の先物は現物の約 8 倍。建玉は Binance (約 4,060 万ドル)、Bybit (約 2,930 万ドル)、Hyperliquid (約 777 万ドル)、OKX (約 755 万ドル) の順。
- **中値から ±0.1% の中にある指値の合計 (1 回の取得):** Binance 先物は買い 約 8.9 万 / 売り 約 8.0 万ドル、Binance 現物は 約 4.4 万 / 約 4.2 万ドル、Hyperliquid は 約 16.4 万 / 約 1.6 万ドル (API が返す片側 20 段の中での値)。どの場でも、10 万ドルの成行は 0.1% より大きく値を動かす計算になる。
- **国内は bitbank と Coincheck。** bitbank の円建ての板は 1 日 約 1,270 万円と小さく、気配の幅も約 8.5bp ある。Coincheck は公開 API のレート一覧に `avax` がある (板の厚さは取っていない)。bitFlyer・GMO コイン・BitTrade の公開 API の銘柄一覧には無い。円換算は ECB の参考レート 1 ドル = 161.87 円 (2026-12-14)。
- 出典 (公開 API): Binance 先物 `/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/openInterest`・`/depth`、Bybit `/v5/market/tickers`・`/instruments-info`、OKX `/api/v5/market/ticker`・`/public/open-interest`・`/public/instruments`、Kraken `/0/public/Ticker`、bitbank `https://public.bitbank.cc/avax_jpy/ticker`、Coincheck `https://coincheck.com/api/rate/all`、bitFlyer `/v1/markets`、GMO コイン `/public/v1/symbols`、BitTrade `/v1/common/symbols`、為替 `https://api.frankfurter.app/latest`

## 値動きの癖 (実測)

Binance AVAXUSDT と BTCUSDT の日足終値 (UTC 0 時区切り、2025-12-09〜2026-12-08) から計算。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは普通の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 89% | 5 日 | 0.73 | 0.83 |
| 直近 90 日 | 約 91% | 16 日 | 0.57 | 0.95 |
| 直近 365 日 | 約 72% | 46 日 | 0.70 | 1.06 |

- 直近 365 日の高値は 14.95 USDT (2026-01-14)、安値は 5.00 USDT (2026-12-04)。
- 大きく動いた日 (終値どうしの騰落率): 2026-02-05 に −14.4% (BTC −14.0%)、2026-11-14 に −13.7% (BTC −6.1%)、2026-12-04 に −12.8% (BTC −13.9%)。上げは 2026-09-19 に +23.0%、翌 09-20 に +12.1% で、どちらも BTC はほぼ動いていない。理由は調べていない (**未確認**)。
- BTC が大きく下げた日は一緒に下げるが、AVAX だけが大きく動く日もある。ヘッジの比率を BTC からの回帰だけで決めると外れる。

### 長い目で見た値動きと過去の出来事 (2026-12-15 追記)

Binance 現物 AVAXUSDT の日足 (最初の足は 2020-09-22、始値 0.85 USDT)。騰落率は終値どうし、「日中」は前日の終値から見たその日の安値・高値。かっこ内は同じ日の BTC。

- **高値は 147.0 USDT (2021-11-21)。いまはそこから −96%。** 年ごとの騰落率は 2021 年 +3,335%、2022 年 −90%、2023 年 +254%、2024 年 −7%、2025 年 −65%、2026 年は 12-14 まで −54%。

| 日付 (UTC) | 出来事 | AVAX | 出典 |
|---|---|---|---|
| 2021-05-19 | 暗号資産全体の急落 (中国の取り締まりの報道) | −37.5% (−14.4%)。日中の安値 −51.8% | [Decrypt](https://decrypt.co/344676/9-biggest-bitcoin-crashes-history) (二次) |
| 2022-05-11 | UST (Terra) の崩壊の時期 ([[USDT]]) | −30.1% (−6.2%)。日中の安値 −41.4% | 値動きは実測。AVAX が BTC より大きく下げた理由は確かめていない |
| 2022-11-09 | FTX の破綻 | −19.4% (−14.1%) | Decrypt (上) |
| 2024-02-23 | C-Chain でブロックの確定が数時間止まった ([[チェーンの比較]]) | −2.3% (−1.1%) | 値動きは実測 |
| 2025-10-10 | 市場全体の急落 (約 190 億ドルの清算、[[Hyperliquid]]) | **−27.1% (−7.3%)。日中の安値 −70.0%** | 実測 (下) |
| 2026-09-19・20 | Paxos が AVAX を取り扱いに加えた (09-17)、NYSE とのトークン化の話、09-22 の更新 (Helicon) が材料と報じられた | +23.0% (+0.5%)、+12.1% (−0.1%) | [Crypto Times](https://www.cryptotimes.io/2026/09/20/avax-rises-nearly-20-after-nyse-tokenization-ties/) ほか (二次。検索結果の要約で確認) |
| 2026-12-04 | 市場全体の急落 | −12.8% (−13.9%)。日中の安値 −19.9% | 実測 |

- **2025-10-10 の下ひげは BTC の 4 倍以上深い。** Binance 現物の 1 分足で、20:30 UTC の 26.68 から 21:21 UTC に 8.52 まで付けた (前日の終値 28.38 から −70.0%)。同じ日の安値は Binance 先物で 8.433 (−70.3%)、Hyperliquid の perp で 7.6432 (−73.1%)。BTC の安値は −16〜17% だった。その日の終値は 20 ドル台まで戻っている。
- 止まった日 (2024-02-23) の値段はほとんど動いていない。止まっている間は入出金ができないので、場どうしの値段の差は埋まりにくくなる。
- 上の「値動きの癖」で理由が未確認だった 2026-09-19 の +23.0% は、上の表のとおり報道で材料が挙がっている (どれが効いたかは分からない)。

## 先物の資金調達率 (funding)

仕組みは [[Hyperliquid]] と [[BTC]] のページと同じ (1 時間ごと、金利分は 1 時間 0.00125%、上限 1 時間 0.5%)。Binance の AVAXUSDT は 8 時間ごとで、上限と下限は ±0.375% (`/fapi/v1/fundingInfo`、2026-12-09)。

Hyperliquid の AVAX perp の傾向 (実測。`fundingHistory`、2026-09-10 22:00 〜 2026-12-09 21:00 UTC の 2,160 時間分):

| 期間 | 平均 (1 時間あたり) | 年率換算 | マイナスだった時間の割合 | 金利分ちょうどの割合 |
|---|---|---|---|---|
| 直近 90 日 | +0.00015% | 約 +1.3% | 40% | 37% |
| 直近 30 日 | −0.00081% | 約 −7.1% | 70% | 8% |
| 直近 7 日 | −0.00083% | 約 −7.3% | 75% | 7% |

- 90 日の最大は +0.0102%/時、最小は −0.0056%/時。上限には遠い。
- 直近 30 日は最大でも金利分 (+0.00125%) で、上に振れた時間が無い。下げ相場で売り持ちが増え、売り持ちが買い持ちに払う時間が多い。
- [[Hyperliquid]] のページの 180 日 (2026-06〜12) では平均 +0.00029%/時、マイナス 34%。BTC・ETH (マイナス 1 割前後) よりマイナスに寄りやすい。
- 年率換算は単純に 24 × 365 を掛けただけ。将来の率を約束するものではない。

### Binance・Bybit との比較 (2026-12-15 追記)

実測 (2026-09-15〜2026-12-14 の 90 日。Hyperliquid は 2,160 回、Binance と Bybit は 8 時間ごとで 270 回)。年率は「期間の率の合計 ÷ 日数 × 365」。

| 場 | 直近 90 日 (年率 / マイナスの割合) | 直近 30 日 | 直近 7 日 | 90 日の最小 (1 回) |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | +1.3% / 40% | −6.2% / 69% | −9.0% / 78% | −0.0056% |
| Binance 先物 (8 時間ごと) | +1.1% / 40% | −5.3% / 76% | −6.2% / 81% | −0.0213% |
| Bybit 先物 (8 時間ごと) | −0.4% / 48% | −7.1% / 79% | −5.2% / 67% | −0.0307% |

- **3 つの場で同じ向き。** 直近 30 日はどこも年率 −5〜−7% で、売り持ちが払う側。Hyperliquid だけの癖ではない。
- 上下限は Binance ±0.375%、Bybit ±0.66%、OKX ±1% (どれも 8 時間ごとの 1 回あたり。`fundingInfo`、`instruments-info`、`funding-rate`)。90 日の実績は上限から遠い。
- 場どうしの差の比べ方は [[fundingの比較]]。
- 出典: Hyperliquid `fundingHistory`、Binance `/fapi/v1/fundingRate`、Bybit `/v5/market/funding/history`、OKX `/api/v5/public/funding-rate`

## bot で扱うときの注意

- **板が薄い。** Hyperliquid の上位 20 段の合計が 10 万ドルに届かない時間がある。数万ドルの成行で値が動く前提で、注文の大きさと滑りを見積もる。
- **最大レバレッジは Hyperliquid で 10 倍** (BTC は 40 倍)。維持証拠金は 5% (最大レバレッジの必要証拠金の半分)。建玉が大きくなると段階で下がる ([[Hyperliquid]] の清算の節)。
- **funding の向きが BTC と逆になりやすい。** 長く持つ戦略では、BTC と同じ「買い持ちが払う」前提で見積もらない。
- **場ごとに最小注文が違う。** Binance 先物は数量 1 AVAX 刻み・最小 5 USDT、Hyperliquid は 0.01 AVAX 刻み・最小 10 USD。
- **国内は bitbank だけ (調べた 2 社の中で)。** 手数料は taker 0.12% と海外より高い。GMO コインには無い。 (2026-12-15 追記: Coincheck の公開 API にも AVAX がある。調べたのは 5 社で、bitFlyer・GMO コイン・BitTrade には無い)
- **入出金に使うチェーンを間違えない。** C-Chain と X-Chain はアドレスの形が違う。取引所がどちらに対応しているかは場ごとに確かめる (各取引所の対応は **未確認**)。

### 2026-12-15 追記

- **急落のときの下ひげを前提にする。** 2025-10-10 は 1 時間足らずで −70% まで付けて、その日のうちに大半を戻した。逆指値の損切りはこういう値で約定する。板が薄い銘柄では、BTC の値幅から決めた損切り幅は意味を持たない。
- **入出金のチェーンは 2 つあり、承認の数が大きく違う。** Bitget の公開 API では、X-Chain は入金 3 承認・出金の手数料 0.008 AVAX、C-Chain は入金 60 承認・出金の手数料 0.0064 AVAX。KuCoin は C-Chain が 32 承認・手数料 0.06 AVAX で、X-Chain は入金だけ (出金は止まっている)。対応と手数料は場ごと・日ごとに変わるので、送る前に読む (Binance・Bybit・OKX の値は鍵が要るので見ていない)。
- **C-Chain の上には USDT と USDC がある。** どちらも約 3.2 億ドル (DefiLlama、2026-12-14)。取引所からステーブルコインを C-Chain で出し入れできる場がある (Bitget の出金手数料は USDT 0.04、USDC 0.056)。
- **funding のマイナスは場をまたいでも消えない。** 直近 30 日は Hyperliquid・Binance・Bybit の 3 つとも売り持ちが払う側 (上の表)。
- **建玉のわりに板が薄い。** Binance 先物の建玉 約 4,060 万ドルに対し、±0.1% の板は片側 8〜9 万ドル。清算が連なると値が飛びやすい (推測)。

## 出典

一次情報 (2026-12-10 に確認):

- https://build.avax.network/docs/quick-start/avax-token
- https://build.avax.network/docs/primary-network/validate/how-to-stake
- https://support.avax.network/en/articles/6912428-tokenomics-faq (上限 7.2 億、最初の 3.6 億、burn。2026-12-10 の検証で本文を確認)
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding

実測に使った公開 API (読み取りだけ、認証なし、2026-12-09 21:11〜21:20 UTC):

- Binance: `https://data-api.binance.vision/api/v3/klines` (AVAXUSDT と BTCUSDT の日足 366 本)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`https://fapi.binance.com/fapi/v1/exchangeInfo`、`/fapi/v1/fundingInfo`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/AVAX-USD`、`/stats`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`fundingHistory`、`l2Book`)
- bitbank: `https://api.bitbank.cc/v1/spot/pairs`、GMO コイン: `https://api.coin.z.com/public/v1/symbols`
- スクリプト: `scripts/pages.py` (`avax`)

### 2026-12-15 の追記の出典

一次情報 (2026-12-15 に確認):

- https://build.avax.network/docs/acps/125-basefee-reduction (C-Chain の下限の base fee 25 → 1 nAVAX)
- https://build.avax.network/docs/acps/77-reinventing-subnets (L1 のバリデーターの継続手数料。下限 512 nAVAX/秒 = 月 約 1.33 AVAX)
- Avalanche の公開 API: P-Chain `https://api.avax.network/ext/bc/P` (`platform.getCurrentSupply`・`getTotalStake`・`getValidatorFeeState`)、C-Chain `https://api.avax.network/ext/bc/C/rpc` (`eth_baseFee`)、Data API `https://data-api.avax.network/v1/networks/mainnet`、Metrics API `https://metrics.avax.network/v2/chains/43114/metrics/feesPaid`

二次情報 (2026-12-15 に確認):

- https://decrypt.co/344676/9-biggest-bitcoin-crashes-history (2021-05-19、2022-11 のきっかけ)
- https://www.cryptotimes.io/2026/09/20/avax-rises-nearly-20-after-nyse-tokenization-ties/ ほか (2026-09-19・20 の材料。検索結果の要約で確認、本文は読んでいない)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (総量・流通量・時価総額)、DefiLlama `https://stablecoins.llama.fi/stablecoins` (Avalanche 上の USDT・USDC)

実測に使った公開 API (読み取りだけ、認証なし、2026-12-14 22:17〜22:24 UTC。スクリプトは `scripts/` にまだ置いていない):

- Binance: 現物の日足 (2020-09-22 から全部) と 2025-10-10 の 1 分足、先物の `/fapi/v1/ticker/24hr`・`/openInterest`・`/depth`・`/fundingRate`・`/klines`
- Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`・`/funding/history`、OKX `https://www.okx.com/api/v5/market/ticker`・`/public/open-interest`・`/public/instruments`・`/public/funding-rate`、Kraken `https://api.kraken.com/0/public/Ticker`
- Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`、`candleSnapshot` の日足)
- 入出金: Bitget `https://api.bitget.com/api/v2/spot/public/coins`、KuCoin `https://api.kucoin.com/api/v3/currencies/AVAX`
- 国内: bitbank `https://public.bitbank.cc/avax_jpy/ticker`、Coincheck `https://coincheck.com/api/rate/all`、bitFlyer・GMO コイン・BitTrade の銘柄一覧

## 検証

2026-12-10 (別の担当が数字・日付・記述を出典と公開 API で照合。指摘のあった点は直した)
