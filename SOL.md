# SOL (ソラナ)

確認日: 2026-12-06 (実測値はすべて 2026-12-06 13:53 UTC ごろに取得)。2026-12-15 に追記 (「2026-12-15 追記」と書いた箇所。その実測値は 2026-12-15 02:52〜02:56 UTC ごろ、日本時間 11:52〜11:56 に取得)

## ひとことで

- Solana というチェーンの手数料とステーキングに使う通貨。このリポジトリでは Hyperliquid の無期限先物 (perp) の銘柄として出てくる。
- BTC とほぼ一緒に動き、振れ幅は BTC より大きい。直近 1 年の日足で、BTC との相関は 0.87、ベータは約 1.2、ボラティリティは BTC の約 1.3 倍 (実測)。
- 売買の中心は Binance の先物。Hyperliquid の SOL perp の出来高は、その 7 分の 1 ほど (実測、1 回の取得)。
- Hyperliquid の funding は、直近 90 日では平均で年率 5% ほどの買い持ち払い。BTC より低く、マイナスの時間も多い (実測)。
- SOL だけの悪い知らせで BTC の 2 倍から 3 倍下げたことがある (FTX 破綻の 2022-11-09 に 1 日で -42%)。チェーン全体の停止も 2020 年から 2024 年に 7 回あった。
- **2026-12-15 追記:** 総量は約 6.39 億 SOL で、年 約 3.5% ずつ増えている (1 日 約 6.2 万 SOL)。手数料で焼かれる分はその 1% にも満たない。預けられている (ステーキング) のは約 4.15 億 SOL (総量の 65%)。CEX の気配の幅は刻み (0.01 ドル = 約 1.8bp) で決まっていて、Hyperliquid のほうが細かい。高値 295.83 USDT (2025-01-19) からいまは −81% (実測)。

## 何のための通貨か

- **手数料の支払い。** Solana というチェーンでは、取引の手数料を SOL で払う。基本の手数料は署名 1 つにつき 5,000 lamports (1 SOL = 10 億 lamports なので 0.000005 SOL)。取引が失敗しても取られる。[Solana Docs: Fee structure](https://solana.com/docs/core/fees/fee-structure)
- **基本の手数料は半分が焼かれる (消える)。** 残りの半分はブロックを作ったバリデータに行く。順番を早めるための上乗せ (優先手数料 = 計算量の単価 × 計算量の上限) は、全額がバリデータに行き、焼かれない。出典は同じ。
- **ステーキング。** 持っている SOL をバリデータに預ける (委任する) と報酬がもらえる。預かった量が多いバリデータほどブロックを作る番が多く回ってくる。バリデータは報酬から手数料 (commission) を取る。不正をしたバリデータの預かり分を没収する仕組み (slashing) は、いまは実装されていない。[Solana Docs: Staking](https://solana.com/docs/references/staking)
- **発行に上限は無い。** 報酬のために毎年新しく発行される。設定は「最初は年 8%、毎年 15% ずつ率を下げ、年 1.5% で止める」。いまの率は年 約 3.53% (エポック 1106)。メインネットの公開 RPC `getInflationGovernor`・`getInflationRate` の値 (2026-12-06 13:55 UTC に取得)。
- **いまの枚数。** 総量は約 6.39 億 SOL、うち流通は約 5.93 億 SOL (公開 RPC `getSupply`、同時刻)。
- 1 エポックは 432,000 スロット (公開 RPC `getEpochInfo`)。スロットが約 200ms になったいまは約 1 日 (2026-10-21〜12-12 に 48 エポックを実測、[[ラップトークンの比較]])。ステーキングを解くのに何日かかるかは未確認。 (2026-12-15 追記: エポックの切り替わりごとに少しずつ効き、何エポックかかかる。下の「供給とチェーンのいま」)
- 上の Solana Docs の 2 ページは、公式サイトが自動取得を拒んだ (HTTP 429) ため、公式リポジトリにある同じページの原稿 (`solana-foundation/solana-com` の `apps/docs/content/docs/en/`) で読んだ。

### 供給とチェーンのいま (2026-12-15 追記)

取得は 2026-12-15 02:54 UTC ごろ (日本時間 11:54)。SOL は約 55.4 ドルで、24 時間で約 −4.2% (BTC は約 −5.2%)。12-03・12-04 の急落から 11 日後で、また下げている日の数字。

**枚数と発行** (メインネットの公開 RPC)

- **総量は約 6 億 3,925 万 SOL、うち流通は約 5 億 9,439 万 SOL** (流通していない分は約 4,487 万)。`getSupply`。CoinGecko の値とも合う。
- **いまの発行の率は年 3.513%** (エポック 1114)。12-06 (エポック 1106) は 3.53%。決まり (年 8% から毎年 15% ずつ下げ、1.5% で止まる) どおり、少しずつ下がっている。
- **発行は 1 日 約 6.15 万 SOL** (3.513% × 総量 ÷ 365 の計算値)。取得時の値段で 1 日 約 340 万ドル。全部がステーキングの報酬として出る (`getInflationRate` の foundation は 0)。
- DefiLlama の予定表 (`emissions/solana`、二次情報) では、2026-12 からの報酬は週 約 39.3 万 SOL (1 日 約 5.6 万) で、上の計算より 1 割ほど少ない。どちらが実際の量に近いかは確かめていない (**未確認**)。

**手数料と burn** (DefiLlama の集計。二次情報)

- チェーンの手数料は直近 30 日で約 1,075 万ドル (1 日 約 36 万ドル、取得時の値段で 1 日 約 6,500 SOL)。
- **焼かれた分は直近 30 日で約 80 万ドル (1 日 約 480 SOL)。** 発行 (1 日 約 6.15 万 SOL) の 1% にも満たない。総量は発行の分だけ増え続けている。
- 焼かれるのは基本の手数料の半分だけ。優先手数料は、2025-02-12 (スロット 320,112,000、SIMD-0096) から全額がバリデータに行く (DefiLlama の数え方の説明による。12-06 に書いた「優先手数料は焼かれない」と合う)。

**ステーキング** (公開 RPC `getVoteAccounts`)

- **預けられているのは約 4 億 1,459 万 SOL。総量の 64.9%、流通の 69.8%。**
- 動いているバリデータは 634、止まっている (遅れている) ものが 48 (預かり 約 102 万 SOL)。**上位 18 のバリデータで全体の 3 分の 1 を超える。** 手数料 (commission) の中央値は 5%。
- **報酬の目安は年 約 5.4%** (発行の率 3.513% ÷ 預けられている割合 0.649 の計算値。バリデータの手数料を引く前で、手数料の取り分や MEV は入れていない)。
- **ステーキングを解くのにかかる日数 (12-06 に未確認だった点)。** 解除はエポックの切り替わりごとに少しずつ効き、何エポックかかかる。ネットワーク全体で 1 エポックに解ける量に上限があるので、正確な日数は前もって分からない、と公式文書は書いている。[Solana Docs: Stake accounts](https://solana.com/docs/references/staking/stake-accounts) (公式リポジトリの原稿で読んだ)。1 エポックはいま約 1.08 日 (下)。少なくとも 1〜2 日はかかる (推測)。
- 流動性ステーキング (DefiLlama の TVL を取得時の値段で割った概算): Sanctum の各トークンの合計 約 1,290 万 SOL、Jito 約 1,010 万、Marinade 約 220 万。合わせて預け入れの約 6%。

**チェーンの速さと止まっていないか**

- **スロットは平均 約 217ms** (直近 30 分、`getRecentPerformanceSamples`)。1 エポック (432,000 スロット) は約 26 時間。エポック 1106 (12-06) から 1114 (12-15) まで約 9 日で 8 つ進んだのと合う。
- 取引は 1 秒に約 1,660 件。この API の「投票以外の取引」と「全部の取引」の数が同じだったので、投票の取引が数に入っているかどうかは **未確認**。
- 公式の障害ページ (`status.solana.com/api/v2/incidents.json`) には、2024-02-06 より新しい停止は載っていない (2026-12-15 に確認。12-06 と同じ)。取得時の表示は「All Systems Operational」。

**チェーンの上のお金** (DefiLlama。二次情報)

- DeFi に預けられている額 (TVL) は約 39.4 億ドルで、チェーンの中で 2 位 (1 位の Ethereum は約 310 億)。
- チェーンの上のステーブルコインは約 127 億ドルで 4 位 (Ethereum、Tron、BSC の次)。

## 流動性と主な取引の場 (実測)

2026-12-06 13:53 UTC (日本時間 22:53) ごろの 1 回の取得。

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 現物 SOLUSDT | 約 698 万 SOL (約 4.0 億 USDT) | 0.01 USDT (約 1.6bp) | 価格 0.01 / 数量 0.001 SOL / 最小約定代金 5 USDT |
| Binance 先物 SOLUSDT (USDT 建て無期限) | 約 3,859 万 SOL (約 22.3 億 USDT) | 0.01 USDT (約 1.6bp) | 価格 0.01 / 数量 0.01 SOL / 最小約定代金 5 USDT |
| Hyperliquid SOL perp | 約 520 万 SOL (約 3.0 億 USD) | 0.003 USD (約 0.5bp) | 価格は 60 ドル台で 0.001 USD / 数量 0.01 SOL / 最大レバレッジ 20 倍 |

- 取得時の価格は約 60.7 ドル。24h の安値が約 53.8 ドル、高値が約 62.1 ドルで、急落 (12-04 に 1 日で -16.2%) から戻している途中の数字。出来高は普段より多い可能性が高い。
- Binance の直近 30 日の平均は、現物が 1 日あたり約 2.3 億 USDT、先物が約 17.2 億 USDT。先物が現物の 7 倍ほど。
- Binance 現物の直近 90 日では、平日が平均 2.6 億、土日が 1.8 億 USDT。週末は約 3 割薄い。
- 建玉は、Binance 先物が約 1,024 万 SOL (約 6.2 億ドル)、Hyperliquid が約 438 万 SOL (約 2.7 億ドル)。
- Hyperliquid の板の上位 20 段の合計は、買い約 26 万ドル、売り約 30 万ドル (1 回の取得での値。常に動く)。BTC のページで測った値 (数百万ドル) よりひと桁薄い。
- Coinbase など USD 建ての現物、国内の現物、Solana 上の DEX の出来高は未確認 (測っていない)。 (2026-12-15 追記: Coinbase・Kraken・国内は下の「ほかの場を足した表」。Solana 上の DEX はまだ測っていない)
- 出典 (公開 API): Binance 現物 `GET /api/v3/ticker/24hr`・`/api/v3/exchangeInfo`・`/api/v3/klines` (`https://api.binance.com`)、Binance 先物 `GET /fapi/v1/ticker/24hr`・`/fapi/v1/ticker/bookTicker`・`/fapi/v1/openInterest`・`/fapi/v1/exchangeInfo`・`/fapi/v1/klines` (`https://fapi.binance.com`)、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`l2Book`)

### ほかの場を足した表 (2026-12-15 追記)

取得は 2026-12-15 02:52〜02:53 UTC。価格は約 55.4 ドル、24 時間で約 −4.2%。12-06 に「未確認」だった Coinbase・国内・ほかの先物を足した。

| 場 | 24h の代金 | 建玉 | 刻み・最小・そのほか |
|---|---|---|---|
| Binance 先物 SOLUSDT | 約 12.7 億 USDT (約 2,239 万 SOL) | 約 938 万 SOL (約 5.2 億ドル) | (上の表) |
| OKX 先物 SOL-USDT-SWAP | 約 1,054 万 SOL (約 5.8 億ドル) | 約 1.5 億ドル | 価格 0.01 / 1 枚 = 1 SOL、最小 0.01 枚 / 最大 100 倍 |
| Bybit 先物 SOLUSDT | 約 3.8 億 USDT | 約 2.9 億ドル | 価格 0.01 / 数量 0.1 SOL / 最小 5 USDT / 最大 100 倍 |
| Hyperliquid SOL perp | 約 1.7 億ドル | 約 442 万 SOL (約 2.5 億ドル) | (上の表)。24h の代金は 235 銘柄中 5 位 |
| Binance 現物 SOLUSDT | 約 1.8 億 USDT (約 313 万 SOL) | — | (上の表) |
| Coinbase SOL-USD | 約 138 万 SOL (約 7,700 万ドル) | — | 価格 0.01 / 数量 0.00000001 SOL / 最小 1 USD |
| OKX 現物 SOL-USDT | 約 4,600 万 USDT | — | 最良気配の幅 0.01 USDT |
| Bybit 現物 SOLUSDT | 約 3,100 万 USDT | — | 最良気配の幅 0.01 USDT |
| Kraken SOL/USD | 約 38.6 万 SOL (約 2,200 万ドル) | — | 最良気配の幅 0.01 USD |
| GMO コイン (レバレッジ) SOL_JPY | 約 3.56 万 SOL | — | 最良気配 8,957 / 8,963 円 (約 6.7bp) |
| bitbank SOL/JPY | 約 2.62 万 SOL (約 2.3 億円) | — | 最良気配 8,975.1 / 8,975.2 円 (幅 0.1 円) |
| GMO コイン (現物) SOL | 約 2.08 万 SOL | — | 最良気配 8,970 / 8,971 円 (約 1.1bp) |

- **先物が現物の約 7 倍** (Binance、12-06 と同じ)。4 つの先物の建玉の合計は約 12.0 億ドルで、Binance が 4 割強。
- **Binance 先物の建玉は 12-06 の約 1,024 万 SOL から約 938 万 SOL に減った。** Hyperliquid は約 438 万から約 442 万で、ほぼ同じ。
- **気配の幅は刻みで決まっている。** Binance・OKX・Bybit・Coinbase・Kraken はどこも最良気配の幅が 0.01 ドルで、55 ドルでは約 1.8bp。これより細かくできない。Hyperliquid は 0.001 ドル刻みで、幅は約 0.2bp だった。
- **中値から ±0.1% の中にある指値の合計 (1 回の取得):** Binance 先物 買い 約 107 万 / 売り 約 95 万ドル、Binance 現物 約 51 万 / 約 63 万、Bybit 先物 約 45 万 / 約 46 万、OKX 先物 約 29 万 / 約 80 万、Coinbase 約 24 万 / 約 27 万ドル。Hyperliquid は API が返す片側 20 段が中値から 4〜5bp までしか届かず、その中で約 27 万 / 約 22 万ドル (±0.1% 全体はもっと多いはずで、**下限の値**)。
- 12-06 に書いた「Hyperliquid の上位 20 段で片側 30 万ドル前後」は、今回もほぼ同じ (約 22〜27 万)。
- 国内: bitbank は幅 0.1 円 (約 0.1bp)、GMO コインの現物は 1 円 (約 1.1bp)。1 日の売買は 2〜4 万 SOL で、Binance 現物の 100 分の 1 前後。円建てをドルに直すと bitbank は約 55.45 ドル (1 ドル = 161.87 円) で、Binance との差は 0.1% 未満。
- 出典 (公開 API): Binance 先物 `/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/openInterest`・`/depth`、Binance 現物 `/api/v3/ticker/24hr`・`/depth`、OKX `/api/v5/market/ticker`・`/market/books`・`/public/open-interest`・`/public/instruments`、Bybit `/v5/market/tickers`・`/orderbook`・`/instruments-info`、Hyperliquid `metaAndAssetCtxs`・`l2Book`、Coinbase `/products/SOL-USD`・`/stats`・`/ticker`・`/book?level=2`、Kraken `/0/public/Ticker`、bitbank `https://public.bitbank.cc/sol_jpy/ticker`、GMO コイン `/public/v1/ticker`、為替 `https://api.frankfurter.app/latest`

## 値動きの癖 (実測)

Binance 現物 SOLUSDT と BTCUSDT の日足終値 (UTC 0 時区切り、2026-12-05 まで) から計算。ボラティリティは対数収益率の標準偏差を 365 日換算。相関・ベータ・日数は終値どうしの騰落率 (終値 ÷ 前の終値 − 1) で計算した。ベータは「BTC が 1% 動いた日に SOL が平均で何 % 動いたか」。

| 期間 | SOL のボラティリティ (年率) | BTC (同じ期間) | BTC との相関 | ベータ | 5% 超動いた日 | 10% 超動いた日 | 期間の騰落率 (SOL / BTC) |
|---|---|---|---|---|---|---|---|
| 直近 30 日 | 約 82% | 約 71% | 0.83 | 0.95 | 4 日 | 2 日 | -36.6% / -43.4% |
| 直近 90 日 | 約 66% | 約 53% | 0.84 | 1.05 | 11 日 | 3 日 | -46.9% / -46.4% |
| 直近 365 日 | 約 63% | 約 47% | 0.87 | 1.16 | 38 日 | 8 日 | -57.5% / -51.8% |

- **相場の状況**: この 1 年は下げ相場。SOL の高値は 148.74 USDT (2026-01-13)、安値は 52.00 USDT (2026-12-04)。高値から約 3 分の 1 になっている。上げ相場での癖はこの数字からは分からない。
- 日々の動きの大半は BTC と同じ向き。相関は 0.83 から 0.87。
- 振れ幅は BTC より大きい。5% 超動いた日は、直近 365 日で SOL が 38 日、BTC が 19 日 ([[BTC]] のページの値)。
- ベータは 1 年で 1.16 だが、直近 30 日は 0.95。12 月初めの急落では BTC の下げも同じくらい大きく、SOL だけが余計に下げたわけではない。ベータは期間で変わるので、固定の数字として使わない。
- BTC が下げた日 (190 日) だけで測ったベータは 1.06、上げた日 (175 日) だけでは 1.04。この 1 年では、下げのときだけ余計に動く傾向ははっきりしない。
- 大きく動いた日 (終値どうし、かっこ内は同じ日の BTC): 2026-12-04 に -16.2% (-13.9%)、02-05 に -14.9% (-14.0%)、02-06 に +11.6% (+12.2%)、02-25 に +11.5% (+6.1%)、09-18 に +10.9% (+5.8%)、08-19 に +10.8% (+7.1%)、01-31 に -10.2% (-6.6%)、11-14 に -10.1% (-6.1%)。BTC が 6% 前後動く日に SOL は 10% を超えることがある。
- この 1 年のそれぞれの日の原因 (ニュース) は調べていない。未確認。もっと前の大きな値動きは下の「過去の大きな値動きと原因」に書いた。
- 時間帯ごとの癖は未確認 (計算していない)。 (2026-12-15 追記: 下で測った)

### 12-15 の取り直しと時間帯の癖 (2026-12-15 追記)

Binance 現物の日足 (UTC 0 時区切り、2026-12-14 まで)。上の表 (12-05 まで) と同じ計算。ETH との相関・ベータも足した。

| 期間 | SOL のボラ (年率) | BTC との相関 / ベータ | ETH との相関 / ベータ | 5% 超 / 10% 超動いた日 | 期間の騰落率 (SOL / BTC / ETH) |
|---|---|---|---|---|---|
| 直近 30 日 | 約 85% | 0.84 / 0.84 | 0.87 / 0.96 | 5 日 / 1 日 | −20.5% / −28.7% / −21.7% |
| 直近 90 日 | 約 69% | 0.84 / 0.98 | 0.88 / 1.00 | 12 日 / 3 日 | −42.3% / −39.5% / −42.3% |
| 直近 365 日 | 約 64% | 0.87 / 1.13 | 0.88 / 0.91 | 40 日 / 8 日 | −56.8% / −48.1% / −54.8% |

- **BTC より ETH に少し近い。** 相関は ETH と 0.87〜0.88、BTC と 0.84〜0.87。90 日では ETH に対するベータがちょうど 1.00 で、騰落率も同じ −42.3%。
- 12-06 からの 9 日: 12-06 +8.1%、12-09 +4.5%、12-10 −7.0%、12-14 −2.8% (BTC は +7.8%、+6.6%、−7.0%、−3.9%)。この 9 日は BTC とほぼ同じ幅で、SOL だけが大きく動いた日は無かった。
- **高値からの下げ。** 最高値 295.83 USDT (2025-01-19) に対し、12-14 の終値 55.88 は −81%。直近 365 日の高値は 146.69 (終値)。
- **年ごとの騰落率** (年の最初の始値から最後の終値): 2021 年 約 +11,200% (約 112 倍)、2022 年 −94%、2023 年 +920%、2024 年 +86%、2025 年 −34%、2026 年は 12-14 まで −55%。上場の 2020 年 (08-11 から) は省いた。
- **下げた日の上位 10** (2020-08-11 からの 2,317 本、終値どうし。かっこ内は前日終値から見た日中の安値):

| 順 | 日付 (UTC) | 騰落率 | 日中の安値 | きっかけ |
|---|---|---|---|---|
| 1 | 2022-11-09 | −42.2% | −49.3% | FTX の破綻 (上の「過去の大きな値動きと原因」) |
| 2 | 2021-05-19 | −37.5% | −52.7% | 中国の取り締まりの報道 ([[BTC]]、[[ETH]]) |
| 3 | 2020-09-05 | −26.2% | −40.7% | 確かめていない |
| 4 | 2021-06-21 | −24.6% | −26.5% | 確かめていない |
| 5 | 2022-05-11 | −23.9% | −35.5% | UST (Terra) の崩壊の時期 ([[USDT]])。SOL が大きく下げた理由は確かめていない |
| 6 | 2021-05-23 | −21.4% | −38.8% | 確かめていない |
| 7 | 2025-03-03 | −20.5% | −22.1% | 前日の暗号資産準備の発表の巻き戻し (上) |
| 8 | 2021-05-22 | −19.8% | −20.0% | 確かめていない |
| 9 | 2020-12-23 | −19.6% | −30.9% | 確かめていない |
| 10 | 2021-01-21 | −19.6% | −20.0% | 確かめていない |

- 上位 10 のうち 8 つは 2020〜2022 年。2023 年以降で入っているのは 2025-03-03 だけ。12-04 の −16.2% は 10 位の外。
- 上げた日の上位: 2020-09-09 +45.9%、2021-01-08 +36.3%、2020-11-06 +35.6%、2023-01-14 +32.5%、2021-02-22 +30.2%。
- **時間帯の癖 (新しく測った)。** Binance 現物 SOLUSDT の 1 時間足 (直近 90 日、2,160 本) で、1 時間の騰落率の絶対値の平均は **UTC 14 時台・15 時台が約 0.73〜0.74%** で、いちばん静かな UTC 6 時台 (約 0.36%) の 2 倍。出来高も 14・15 時台がそれぞれ全体の約 7.1〜7.6% (平均は 4.2%)。米国の株式市場が開く時刻に重なる (理由は確かめていない)。ETH・LINK も同じ形。
- **週末は約 3 割薄い。** 直近 90 日の Binance 現物は平日 1 日 約 2.55 億、土日 約 1.87 億 USDT (12-06 とほぼ同じ)。

## 先物の資金調達率 (funding)

仕組みは取引所のページにある ([[Hyperliquid]]、[[Binance]])。Hyperliquid は 1 時間ごと、Binance の SOLUSDT は 8 時間ごとの受け払い。

Hyperliquid SOL perp (実測。`fundingHistory`、2026-09-07 14:00 から 2026-12-06 13:00 UTC の 2,160 時間分):

| 期間 | 平均 (1 時間あたり) | 年率換算 | マイナスだった時間の割合 | ちょうど 0.00125%/時だった割合 |
|---|---|---|---|---|
| 直近 90 日 | 0.00060% | 約 5.3% | 21% | 46% |
| 直近 30 日 | 0.00015% | 約 1.3% | 38% | 27% |
| 直近 7 日 | 0.00062% | 約 5.5% | 23% | 58% |

Binance 先物 SOLUSDT (実測。`/fapi/v1/fundingRate`、2026-09-07 から 2026-12-06 08:00 UTC の 270 回分、すべて 8 時間間隔):

| 期間 | 平均 (8 時間あたり) | 年率換算 | マイナスだった回の割合 | ちょうど 0.01% だった割合 |
|---|---|---|---|---|
| 直近 90 日 | 0.00313% | 約 3.4% | 27% | 22% |
| 直近 30 日 | 0.00125% | 約 1.4% | 38% | 10% |
| 直近 7 日 | 0.00309% | 約 3.4% | 38% | 33% |

- 平常時は Hyperliquid で 0.00125%/時 (金利分だけ。年率で約 11%) に張り付くが、その時間は 90 日で 46% にとどまる。BTC は 63% ([[BTC]] のページの値) で、SOL のほうが下に外れやすい。
- 90 日の範囲は、Hyperliquid が +0.00334%/時 から -0.00458%/時、Binance が +0.01% から -0.02021% (8 時間あたり)。どちらも上限には遠い。
- 直近 30 日は下げ局面で、マイナス (売り持ちが払う) の時間が 4 割近くまで増えた。売り持ちでも funding を受け取れるとは限らない。
- Binance の SOLUSDT の上限と下限は ±0.375% (BTCUSDT は ±0.3%)。公開 API `/fapi/v1/fundingInfo` の値。
- どちらもこの 90 日 (下げ相場) だけの数字。上げ相場ではもっと高い率が続くことがあると言われるが、このページでは測っていない (未確認)。
- 年率換算は単純に回数を掛けただけ (Hyperliquid は 24 × 365、Binance は 3 × 365)。将来の率を約束するものではない。

### 4 つの場の比較 (2026-12-15 追記)

実測 (2026-09-16〜2026-12-15 の 90 日。Hyperliquid は 1 時間ごとで 2,160 回、Binance・Bybit・OKX は 8 時間ごとで 270 回)。年率は「期間の率の合計 ÷ 日数 × 365」。かっこ内はマイナスだった回の割合。

| 場 | 直近 90 日 | 直近 30 日 | 直近 7 日 | 1 回あたりの上下限 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | +5.3% (21%) | +1.9% (36%) | +2.8% (33%) | (上の注) |
| Binance 先物 (8 時間ごと) | +3.5% (26%) | +1.0% (40%) | +2.0% (33%) | ±0.375% |
| OKX 先物 (8 時間ごと) | +3.0% (30%) | +0.3% (44%) | +1.4% (48%) | ±0.75% |
| Bybit 先物 (8 時間ごと) | +1.9% (41%) | **−0.8%** (54%) | **−1.0%** (62%) | ±0.5% |

- **Bybit では直近 30 日・7 日の合計がマイナス。** 売り持ちが買い持ちに払っていた。同じ期間でも Hyperliquid はプラスで、**場によって向きまで違う**。
- Hyperliquid がちょうど金利分 (0.00125%/時) だった時間は、この 90 日で 46% (12-06 と同じ)。BTC (63%)・ETH (54%)・LINK (60%) より低い。
- 取得時の率は Hyperliquid が −0.0015%/時、OKX が −0.0027%/8 時間で、どちらもマイナス。
- 90 日の実績は Binance が −0.0202〜+0.01%、OKX が −0.0254〜+0.01% (8 時間あたり) で、どこも上下限から遠い。
- 上下限は Binance が `/fapi/v1/fundingInfo`、Bybit が `/v5/market/instruments-info` の `upperFundingRate`、OKX が `/api/v5/public/funding-rate` の `maxFundingRate`。
- 場どうしの差が続くか、差を取りに行けるかは [[fundingの比較]]。
- 出典: Hyperliquid `fundingHistory`・`metaAndAssetCtxs`、Binance `/fapi/v1/fundingRate`・`/fundingInfo`、Bybit `/v5/market/funding/history`・`/instruments-info`、OKX `/api/v5/public/funding-rate-history`・`/funding-rate`

## ネットワークの停止の歴史

Solana はチェーン全体が止まったことが何度もある。公式の障害ページに残っている最後の停止は 2024-02-06 で、それより新しい障害は載っていない (2026-12-06 に確認。直近 30 件を返す API なので、2022-03 より前は載っていない)。

| 日付 (UTC) | 止まった長さ | 原因 (Helius の解説による) | その日の SOL の騰落率 (かっこ内は BTC) |
|---|---|---|---|
| 2020-12-04 | 約 6 時間 | ブロックを配る仕組み (Turbine) の不具合 | 未確認 |
| 2021-09-14 | 17 時間 | ある販売 (Grape Protocol の IDO) に bot の取引が殺到してメモリがあふれた | -6.3% (+4.8%) |
| 2022-04-30 から 05-01 | 8 時間 | NFT の発行 (Candy Machine) に bot の取引が殺到 | -9.9% (-2.5%) |
| 2022-06-01 | 4 時間半 | durable nonce という機能の不具合で合意が壊れた | 未確認 |
| 2022-09-30 から 10-01 | 8 時間半 | 分岐の選び方の不具合で合意が壊れた | 未確認 |
| 2023-02-25 から 02-26 | 約 19 時間 | 大きすぎるブロックで配信の仕組みが詰まった | -3.0% (-0.1%) |
| 2024-02-06 | 約 5 時間 | プログラムの読み込み (JIT キャッシュ) が無限ループになった | +1.3% (+0.9%) |

- 2022-04-30 以降の 5 件は、公式の障害ページの記録と日付が合う (2022-04-30 21:17 から 05-01 15:20、06-01 16:55 から 21:06、09-30 23:00 から 10-01 07:06、2023-02-25 06:00 から 02-26 02:09、2024-02-06 10:22 から 15:09。どれも障害の記録を開いた時刻と閉じた時刻で、止まっていた時間そのものではない)。[Solana Status](https://status.solana.com/history)
- 止まった長さと原因は、Solana の RPC 業者 Helius の解説 (二次情報) による。同じページは月までしか書いていない件があり、日付は公式の障害ページと報道で補った。[Helius: Solana outages](https://www.helius.dev/blog/solana-outages-complete-history)
- 2020-12-04 と 2021-09-14 は公式の障害ページ (API) の範囲外。2020-12-04 は Solana Foundation の報告があるが、公式サイトが取得を拒んだため検索結果の抜粋でしか読めていない (原文と照合できていない)。
- 2024-02-06 は、09:52 UTC ごろに取引が止まり、15:00 UTC ごろに戻った。止まっている間に SOL は約 96 ドルから 94 ドルを割るところまで下げ、ほぼ戻した (報道)。[CoinDesk 2024-02-06](https://www.coindesk.com/markets/2024/02/06/solana-network-suffers-brief-outage-sol-steady)
- 2022 年はこのほかに「性能の低下」が何十件も障害ページに載っている (止まってはいないが取引が通りにくい状態)。
- 騰落率は Binance 現物 SOLUSDT の日足 (UTC 0 時区切り、終値どうし)。停止の日に必ず大きく下げるわけではない。日足なので、停止がその日の値動きの原因だとは言えない。

## 過去の大きな値動きと原因

値は Binance 現物 SOLUSDT の日足 (2026-12-06 に取得)。原因は報道による。

- **FTX の破綻 (2022-11)。** 11-05 の終値 36.90 から 11-09 の終値 14.08 まで、4 日で -61.8% (同じ 4 日で BTC は約 -25%)。11-09 だけで -42.2% (BTC は -14.1%)。翌 11-10 は +25.4%。FTX と関連会社の Alameda Research が SOL を大量に持っていて、投げ売りされると心配されたため、と報じられた (持っていた量は報道によって食い違う)。その後 2022-12-29 に 8.00 まで下げた。[Cointelegraph](https://cointelegraph.com/news/not-just-ftx-token-solana-price-nukes-40-along-with-other-sam-coins)、[Axios 2022-11-09](https://www.axios.com/2022/11/09/ftx-contagion-is-spreading-to-the-solana-ecosystem)
- **FTX の管財人が売ったロック付き SOL の解禁 (2025-03-01)。** 約 1,120 万 SOL がこの日に動かせるようになった、と報じられた (枚数は報道の値。チェーン上では確かめていない)。当日の騰落率は -3.1% で、解禁そのものでは大きく動いていない。[Blockworks](https://blockworks.co/news/sol-investors-shrug-off-unlocks)
- **米国の暗号資産準備の発表 (2025-03-02)。** 大統領が準備に入れる通貨として SOL を名指しし、03-02 に +24.4% (BTC は +9.5%)。翌 03-03 に -20.5% (BTC は -8.5%) で、上げをほぼ 1 日で消した。[Fortune 2025-03-03](https://fortune.com/crypto/2025/03/03/xrp-solana-soar-falter-trump-announces-multi-asset-crypto-reserve/)
- **2025-10-10 の市場全体の急落。** SOL は -14.7% (BTC は -7.3%)。Hyperliquid で初めてクロス証拠金の ADL が出た日 ([[Hyperliquid]])。
- **高値。** Binance 現物での最高値は 295.83 USDT (2025-01-19)。その前の山は 259.90 USDT (2021-11-06)。2025-01 の上げの原因は未確認 (出典を確かめていない)。
- 共通する形: SOL だけに悪い (または良い) 知らせが出ると、BTC の 2 倍から 3 倍動く。ふだんのベータ (1 前後) は、そういう日には当てにならない。
- 今後のロック解除の予定は未確認。 (2026-12-15 追記: DefiLlama の予定表 `emissions/solana` の 2025-06 以降の記録は、ステーキングの報酬の発行だけで、まとまった解禁は載っていない。二次情報)

## bot で扱うときの注意

- **Hyperliquid での仕様 (公開 API `meta`、2026-12-06 13:53 UTC)。** `szDecimals` は 2 で、数量は 0.01 SOL 刻み。最大レバレッジは 20 倍 (建玉が 7,000 万ドル以上の部分は 10 倍)。維持証拠金は「最大レバレッジでの必要証拠金の半分」なので、20 倍の段で 2.5% (計算値)。
- **価格の刻みは価格の水準で変わる。** 有効数字 5 桁まで、かつ小数は「6 − szDecimals」= 4 桁まで。いまの 60 ドル台では 0.001 ドル刻み (板でも確認)。100 ドルを超えると 0.01 ドル刻み、10 ドルを割ると 0.0001 ドル刻みになる (決まりからの計算値)。SOL は 1 年で 148 ドルから 52 ドルまで動いたので、刻みを固定の数字で持たない。決まりの詳細は [[Hyperliquid]]。
- **最小注文は 10 ドル。** 60 ドルなら 0.17 SOL 以上。値下がりすると必要な枚数が増える。
- **BTC の動きでほぼ説明できるが、ずれる日がある。** 相関は 0.85 前後。BTC が 6% 動く日に SOL が 10% 超動くことがあり、SOL だけの知らせでは BTC の 2 倍から 3 倍動く。BTC を基準にした値付けやヘッジは、その分の余裕を見る。
- **損切りの幅と大きさ。** 1 日で 10% 超動いた日が直近 1 年で 8 日、最大は -16.2%。過去には 1 日で -42% がある (2022-11-09)。20 倍のレバレッジでは 1 日の動きで清算に届く。
- **板は BTC よりひと桁薄い。** Hyperliquid の上位 20 段で片側 30 万ドル前後 (1 回の取得)。大きな成行は滑る。週末は Binance 現物の出来高が約 3 割落ちる。
- **funding は BTC より読みにくい。** 金利分 (0.00125%/時) に張り付く時間が半分以下で、マイナスになる時間も 2 割から 4 割ある。持ち越しの費用は、固定の率ではなく実際の履歴で計算する。
- **Hyperliquid と Binance で funding の間隔が違う。** Hyperliquid は 1 時間ごと、Binance の SOLUSDT は 8 時間ごと。率を比べるときは同じ長さにそろえる。
- **チェーンが止まることがある。** 止まると SOL の入出金と Solana 上の DEX が使えなくなる。Hyperliquid の SOL perp は Solana のチェーンの上で動いているわけではないので売買は続くはずだが、現物を動かせない間は現物と先物の値がずれやすい (推測。Hyperliquid の SOL perp が過去の停止の間にどう動いたかは未確認)。
- **建値。** Binance は USDT 建て、Hyperliquid は証拠金が USDC。場をまたいで比べるときは、その差を混ぜない ([[BTC]] のページと同じ)。
- **日足の区切り。** ここでの日足は UTC 0 時区切り。

### 2026-12-15 追記

- **CEX の気配の幅は刻みで決まる。** 55 ドルで 0.01 ドル刻みは約 1.8bp。これより狭くならないので、幅の中を取る形の売買は刻みに縛られる。値段が下がるほど 1 刻みの bp は大きくなる (50 ドルで 2bp)。Hyperliquid は 0.001 ドル刻みで細かい。
- **funding は場で向きまで違う。** 直近 30 日、Bybit は年率 −0.8% (売り持ちが払う)、Hyperliquid は +1.9% (買い持ちが払う)。ほかの場の率で代用しない。
- **時間帯で荒さが倍違う。** UTC 14〜15 時台 (日本時間 23〜25 時) の 1 時間の動きは、静かな時間の約 2 倍 (直近 90 日)。
- **総量は年 3.5% 増える。** 発行のほとんどはステーキングの報酬として預けている人に行く。預けずに持つと、全体の中での持ち分は年に 3% ほど薄まる (計算。値段への影響は別の話で、確かめていない)。
- **ステーキングを解くには日数がかかる。** エポック (約 1 日) の切り替わりを待ち、量が多いと何エポックかかかる。すぐに売れる前提で預けない。
- **ETH との組み合わせ。** 90 日では ETH に対するベータが 1.00。ETH と SOL を両方持っても、分散にはあまりならない。

## 出典

一次情報 (すべて 2026-12-06 に確認):

- https://solana.com/docs/core/fees/fee-structure (公式サイトは自動取得を拒んだので、原稿を https://github.com/solana-foundation/solana-com の `apps/docs/content/docs/en/core/fees/fee-structure.mdx` で読んだ)
- https://solana.com/docs/references/staking (同じく `apps/docs/content/docs/en/references/staking/index.mdx`)
- https://status.solana.com/history (公式の障害ページ。数字は `https://status.solana.com/api/v2/incidents.json` から)
- Solana メインネットの公開 RPC `https://api.mainnet-beta.solana.com` (`getInflationGovernor`、`getInflationRate`、`getSupply`、`getEpochInfo`)
- Hyperliquid の刻み・最小注文・維持証拠金の決まりは [[Hyperliquid]] のページの出典による (このページでは公式文書を開き直していない)

二次情報 (報道・解説。要約ツール経由で読んだもので、原文と一字ずつは照合していない):

- https://www.helius.dev/blog/solana-outages-complete-history (停止の長さと原因)
- https://protos.com/chart-its-been-262-days-since-solanas-last-major-outage (停止の日付)
- https://www.coindesk.com/markets/2024/02/06/solana-network-suffers-brief-outage-sol-steady (2024-02-06 の停止)
- https://cointelegraph.com/news/not-just-ftx-token-solana-price-nukes-40-along-with-other-sam-coins 、https://www.axios.com/2022/11/09/ftx-contagion-is-spreading-to-the-solana-ecosystem (FTX 破綻時。検索結果の抜粋で読んだ)
- https://blockworks.co/news/sol-investors-shrug-off-unlocks (2025-03-01 の解禁。検索結果の抜粋で読んだ)
- https://fortune.com/crypto/2025/03/03/xrp-solana-soar-falter-trump-announces-multi-asset-crypto-reserve/ (2025-03-02 の発表。検索結果の抜粋で読んだ)

実測に使った公開 API (読み取りだけ、認証なし):

- Binance 現物: `https://api.binance.com/api/v3/klines` (SOLUSDT と BTCUSDT、日足 420 本。過去の出来事の日は `startTime` を指定して取得)、`/ticker/24hr`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/openInterest`、`/exchangeInfo`、`/klines`、`/fundingRate`、`/fundingInfo`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`fundingHistory`、`l2Book`)

### 2026-12-15 の追記の出典

一次情報 (2026-12-15 に確認):

- https://solana.com/docs/references/staking/stake-accounts (解除にかかる時間。公式サイトではなく、公式リポジトリ `solana-foundation/solana-com` の `apps/docs/content/docs/en/references/staking/stake-accounts.mdx` で読んだ)
- Solana メインネットの公開 RPC `https://api.mainnet-beta.solana.com` (`getSupply`、`getInflationRate`、`getInflationGovernor`、`getEpochInfo`、`getVoteAccounts`、`getRecentPerformanceSamples`)
- https://status.solana.com/api/v2/incidents.json 、`/api/v2/status.json` (障害の記録)

二次情報 (2026-12-15 に確認):

- DefiLlama `https://api.llama.fi/summary/fees/solana` (`dataType=dailyFees` と `dailyRevenue`。手数料と burn、数え方の説明)、`https://defillama-datasets.llama.fi/emissions/solana` (発行の予定表)、`https://api.llama.fi/v2/chains`、`https://stablecoins.llama.fi/stablecoinchains`、`https://api.llama.fi/protocols` (流動性ステーキング)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (枚数の照合)

実測に使った公開 API (読み取りだけ、認証なし、2026-12-15 02:52〜02:56 UTC)。スクリプトは `scripts/coin_refresh_2026_12_15.py` (場・funding・値動き) と `scripts/chain_eth_sol_link.py` (チェーン):

- Binance: 現物の日足 (2020-08-11 から全部) と 1 時間足 (直近 90 日)、`/api/v3/ticker/24hr`・`/depth`。先物の `/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/openInterest`・`/depth`・`/fundingRate`・`/fundingInfo`
- OKX `https://www.okx.com/api/v5/market/ticker`・`/market/books`・`/public/open-interest`・`/public/instruments`・`/public/funding-rate`・`/public/funding-rate-history`
- Bybit `https://api.bybit.com/v5/market/tickers`・`/orderbook`・`/instruments-info`・`/funding/history`
- Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Coinbase `https://api.exchange.coinbase.com/products/SOL-USD`・`/stats`・`/ticker`・`/book?level=2`、Kraken `https://api.kraken.com/0/public/Ticker?pair=SOLUSD`
- 国内: bitbank `https://public.bitbank.cc/sol_jpy/ticker`、GMO コイン `https://api.coin.z.com/public/v1/ticker`。為替 `https://api.frankfurter.app/latest`

## 検証

- 2026-12-15: 別の目で確認。書いた担当とは別のスクリプト (`scripts/coin_verify_2026_12_15.py`、2026-12-15 10:39 UTC ごろ取得) と公開 API で取り直した。
  - 合っていた: 最高値 295.83 USDT (2025-01-19) と −81%、2022-11-09 の −42.2% (日中 −49.3%、BTC −14.1%)、2025-03-02 の +24.4% (BTC +9.5%)・03-03 の −20.5% (BTC −8.5%)、2025-10-10 の −14.7% (BTC −7.3%)、2026-12-04 の −16.2%、2021-11-06 の高値 259.90、2026-01-13 の高値 148.74、停止の日の騰落率 (2021-09-14・2022-05-01・2023-02-25・2024-02-06)。どれも Binance 現物の日足と一致。
  - 合っていた (時点差の範囲): 365 日の相関 0.865・ベータ 1.13・ボラは BTC の 1.31 倍 (ページは 0.87・約 1.2・約 1.3 倍)。Hyperliquid funding の 90 日 年率 +5.3%・マイナス 21%・0.00125% ちょうど 46%、Binance 90 日 +3.5%。Binance SOLUSDT の上下限 ±0.375%、Bybit ±0.5% (`fundingInfo`・`instruments-info`)。
  - 合っていた (公開 RPC): 総量 約 6.393 億 SOL (`getSupply`)、発行率 3.511% (エポック 1115、`getInflationRate`)、設定 8%・15%・1.5% (`getInflationGovernor`)、預け入れ 約 4.149 億 SOL・上位 18 で 3 分の 1 超 (`getVoteAccounts`)。流通は 5.955 億 SOL で、ページの 5.944 億とは取得時刻の差。
  - 直したところは無い。DefiLlama の burn の額・LST の量・停止の長さと原因 (二次情報) は取り直していない (未確認のまま)。
