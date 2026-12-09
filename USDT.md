# USDT (Tether)

確認日: 2026-12-10 (実測値は 2026-12-09 21:11〜21:20 UTC ごろに取得)

## ひとことで

- Tether 社が出す、1 USDT = 1 米ドルを目指すステーブルコイン。流通は約 1,720 億ドルで一番大きい。Binance の現物・先物の建値 (BTCUSDT など) はこれ。
- 1:1 で直接ドルに換えられるのは、Tether の審査を通った口座だけで、最低 10 万ドル、手数料は「1,000 ドルか 0.1% の大きいほう」。個人は取引所で売るしかない。
- **過去に 2 回大きく外れた。** 2018-10-15 に Kraken で 0.85 ドル (報道)、2022-05-12 に Coinbase で 0.941 ドル (1 時間足の安値、実測)。
- **いまも USDC より少し安い。** Coinbase USDT-USD の直近 90 日の日足終値は 0.99764〜0.99987 (実測)。取得時の 24 時間の安値は 0.991。
- 日本の登録業者では買えない (2026 年時点の報道)。EU では Binance などが 2025-03-31 に EEA の利用者向けの現物ペアを外した。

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

## 過去のペッグ外れ

| 時期 | きっかけ | 深さ | 戻り | 出典 |
|---|---|---|---|---|
| 2018-10-15 | 準備金と銀行への不安。Binance などが一時 USDT の取引を止めたと報じられた | Kraken の USDT/USD で 0.85 ドル (報道。Poloniex で 0.80 という報道もある) | 同じ日のうちに Kraken で 0.9977 まで戻ったと報道 | [The Block](https://www.theblock.co/news/markets/2018-10-15-is-a-tether-bank-run-underway-1759)、[Bitcoin Magazine](https://bitcoinmagazine.com/business/tethers-peg-slips-bitcoin-price-distorted-across-market) |
| 2022-05-11〜13 | UST (Terra) の崩壊の直後 | Coinbase USDT-USD の 1 時間足で安値 **0.941** (2022-05-12 07:00 UTC の足)。日足の終値は 05-11 が 0.996、05-12 が 0.998 (実測) | 05-13 の安値 0.996、05-15 以降は 0.998 以上 (実測) | Coinbase 公開 API (下の「出典」) |
| 2026-12 (取得時) | 不明 (調べていない) | Coinbase USDT-USD の 24 時間の安値 0.991、終値は 0.99975 (2026-12-09 21:11 UTC、実測) | — | 同上 |

- 2022-05 のとき、同じ日の Binance USDCUSDT の日足終値は 1.003〜1.006 で、USDT は USDC に対しても 0.3〜0.6% 安かった (実測)。
- 外れ方は「一瞬深く落ちて、同じ日か数日で戻る」形が 2 回とも。償還が動き続けたかどうか (2022-05 に Tether が大量の償還に応じたという報道はある) はこのページでは **未確認**。

## 流動性と主な取引の場 (実測)

| 場 | ペア | 24h / 平均の出来高 | 刻み・最小 |
|---|---|---|---|
| Binance 現物 | 主要な通貨の建値 (BTCUSDT など) | BTCUSDT は 1 日 数十億 USDT ([[BTC]]) | 銘柄ごと |
| Binance 現物 | USDCUSDT | 24h 約 19.2 億 USDT | 価格 0.00001 / 数量 1 USDC / 最小 5 USDT |
| Binance 先物 | USDⓈ-M の証拠金・建値 | — | 銘柄ごと |
| Coinbase Exchange | USDT-USD | 24h 約 3,540 万 USDT、直近 30 日の平均 1 日 約 4,040 万 USDT | 価格 0.00001 / 数量 0.01 / 成行の最小 1 USD |
| Coinbase Exchange | USDT-USDC | 24h 約 376 万 USDT | 価格 0.0001 / 数量 0.01 |

- 取得時の値: Coinbase USDT-USD 0.99975 (24h 高値 1.00003、安値 0.991)。Coinbase USDT-USDC 0.9998。Binance USDCUSDT 1.00024。どれも「USDT が 0.02〜0.03% 安い」で揃っている。
- 直近 90 日の Coinbase USDT-USD の日足は、終値が 0.99764〜0.99987、安値の最小が 0.99。1 ドルを上回って引けた日は無い。
- 出典 (公開 API): Coinbase `GET /products/USDT-USD`・`/stats`・`/candles`、`/products/USDT-USDC` (`https://api.exchange.coinbase.com`)、Binance `GET /api/v3/ticker/24hr`・`/exchangeInfo`・`/klines` (`https://data-api.binance.vision`)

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
- **USDT の板は場によって薄い。** Coinbase の USDT-USD は 1 日 数千万ドル規模で、Binance の主要ペアよりずっと小さい。
- **日本からの扱い:** 国内の登録済みの暗号資産交換業者・電子決済手段等取引業者で USDT を扱うところは無い (2026-07 時点の報道)。日本の居住者が持つこと自体は違法ではないとも報じられている。2026-05 に金融庁が外国で発行されたステーブルコインの国内での扱いの要件を府令で明確にしたという資料があるが、USDT が対象になるかは **未確認**。[CoinPost](https://coinpost.jp/crypto/stablecoin/usdt/)、[News On Japan](https://newsonjapan.com/article/150889.php) GMO コインと bitbank の公開 API の銘柄一覧 (2026-12-09 取得) に USDT は無い。
- **EU:** Binance は MiCA に合わないステーブルコイン (USDT を含む) の現物ペアを、EEA の利用者向けに 2025-03-31 23:59 UTC で外した。残高は Binance Convert で売れる。先物では引き続き使えると報じられている。[Binance 公式告知](https://www.binance.com/en/support/articles/bcaa1f68d6a6450099056ff694ad6c46)、[Cointelegraph](https://cointelegraph.com/news/binance-halt-spot-usdt-trading-eea-mica-compliance)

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

## 検証

未検証。
