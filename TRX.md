# TRX (Tron)

確認日: 2026-12-12 (実測値はすべて 2026-12-12 10:09〜10:13 UTC ごろに取得。日本時間では 2026-12-12 19:09〜19:13)

## ひとことで

- Tron (チェーン) の通貨。Tron は USDT の送金に多く使われていて、USDT の半分強 (約 908 億ドル、52.6%) が Tron 上にある。TRX は Tron で送金するときの手数料 (エネルギーと帯域) の元になる。
- 値動きは主な通貨の中でいちばんおとなしく、BTC との連動も弱い (直近 365 日でボラ年率約 27%、相関 0.40、ベータ 0.21)。1 日で 10% 超動いた日は 1 年で 0 日。
- 先物の funding は「売りが払う側」が多い (直近 90 日の年率で Binance -12.9%、Hyperliquid -12.1%)。売り持ちを続けると費用がかかる。

## 何のための通貨か

- **手数料の元。** Tron の取引には「帯域」(取引のバイト数) と「エネルギー」(スマートコントラクトの計算量) が要る。TRX を預けて (stake) 手に入れるか、足りない分は TRX を燃やして払う。USDT の送金はコントラクトの呼び出しなのでエネルギーを使う。[TRON Developer Hub: Resource Model](https://developers.tron.network/docs/resource-model)
- **いまの設定値** (TronGrid `getchainparameters`、2026-12-12 10:13 UTC):
  - 燃やすときの値段: エネルギー 1 = 100 sun、帯域 1 バイト = 1,000 sun (1 TRX = 100 万 sun)。
  - 無料の帯域: 1 アカウントあたり 600 (24 時間かけて回復)。エネルギーの無料分は無い。
  - 預けた TRX を引き出すまでの待ち: 14 日 (`getUnfreezeDelayDays`)。
  - 混んでいるコントラクトはエネルギーの必要量が増える (動的エネルギー。上限の倍率の設定値は 34,000 = 3.4 倍と読めるが、式は未確認)。
- 実際にかかる手数料の実測は [[チェーンの比較]] (USDT の送金で、エネルギーを持たずに TRX を燃やすと 1.8〜3.6 ドル)。
- **発行とバーン。** 発行の上限は無い。新しいブロックの報酬で増え、手数料で燃やされた分だけ減る。
  - 2026 年 1〜3 月: 発行 約 3.52 億 TRX、バーン 約 2.82 億 TRX で、差し引き 約 0.7 億の純増。流通は約 947.7 億 TRX。預けて手数料を浮かせる人が増え、燃やす割合は前の四半期より 11% 減った。[TRON DAO: Q1 2026 Quarterly Report](https://trondao.org/research/tron-q1-2026-quarterly-report)
  - 2026 年 7〜9 月: 発行 3.60 億、バーン 2.35 億で 1.26 億の純増 (二次情報。公式の報告書は見つけられなかった。[cryptonews.net](https://cryptonews.net/news/altcoins/33582892/))。
  - 流通は約 950.8 億 TRX、時価総額は約 257 億ドル (CoinGecko、2026-12-12。二次情報)。
- **Tron 上の USDT** (DefiLlama、2026-12-12 10:13 UTC): USDT 全体 1,724 億ドルのうち Tron 907.7 億ドル (52.6%)、Ethereum 649.8 億、BSC 91.9 億。[[USDT]] も参照。
- Tron の DeFi の預かり額は約 38.7 億ドル (DefiLlama)。ステーブルコインの量に比べて小さい。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 現物 TRXUSDT | 約 1.21 億 TRX (約 3,260 万 USDT) | 0.0001 USDT (約 3.7bp) | 価格 0.0001 / 数量 0.1 / 最小約定代金 5 USDT |
| Binance 先物 TRXUSDT | 約 9,100 万 TRX (約 2,450 万 USDT) | 0.00001 USDT (約 0.37bp) | 価格 0.00001 / 数量 1 / 最小約定代金 5 USDT |
| Bybit 先物 TRXUSDT | 約 1,800 万 TRX (約 480 万 USDT) | 0.0001 USDT | 価格 0.0001 / 数量 1 / 最小約定代金 5 USDT |
| OKX 現物 TRX-USDT | 約 450 万 USDT | 0.00001 USDT | 未取得 |
| Hyperliquid TRX perp | 約 364 万 TRX (約 98 万 USD) | 0.00001 USD (約 0.37bp) | 価格は有効数字 5 桁・小数 6 桁まで (今の値段では 0.00001) / 数量 1 TRX / 最大レバレッジ 10 倍 |
| Coinbase | 無し (TRX-USD は 404) | | |

- 取得時の価格は約 0.270 ドル。
- **TRX だけ、Binance で現物の方が先物より多い** (先物は現物の約 0.75 倍)。ほかの銘柄は先物が現物の数倍ある ([[銘柄の特徴の比較]])。
- 建玉: Binance 先物は約 5,500 万ドル ([[銘柄の特徴の比較]])、Bybit 先物は約 5,000 万ドル、Hyperliquid は約 2,590 万 TRX (約 700 万ドル)。Hyperliquid の板の上位 20 段は買い約 14 万、売り約 20 万ドル (1 回の取得)。
- Binance 現物 TRXUSDT の直近 30 日の平均は 1 日あたり約 2,770 万 USDT。直近 90 日では平日が平均 3,180 万、土日が 2,570 万 USDT で、週末は約 19% 薄い。
- 国内: 円建ての板 (取引所形式) があるのは bitbank・Coincheck・BitTrade (各社の公開 API。bitFlyer・GMO コインには無い)。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`、Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`、OKX `https://www.okx.com/api/v5/market/ticker`、Coinbase Exchange `https://api.exchange.coinbase.com/products/TRX-USD`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`l2Book`)

## 値動きの癖 (実測)

Binance 現物 TRXUSDT の日足終値 (UTC 0 時区切り、2025-12-11〜2026-12-11 の 366 本) から計算。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 35% | 1 日 | 0.81 | 0.33 |
| 直近 90 日 | 約 34% | 4 日 | 0.39 | 0.23 |
| 直近 365 日 | 約 27% | 4 日 | 0.40 | 0.21 |

- 直近 30 日は 2026-12 初めの急落 (BTC が 12-03 に -10.3%、12-04 に -13.9%) を含む。この 2 日に TRX も下げたので 30 日の相関が 0.81 と高く出ているが、下げ幅は -2.9%・-6.0% と BTC よりずっと小さく、ベータは 0.33。
- 直近 365 日の高値は 0.3775 USDT (2026-05-26)、安値は 0.2539 USDT (2026-12-05)。期間の始めから終わりで -4.5% (同じ期間に BTC は大きく下げた。[[BTC]])。
- 大きく動いた日: 2026-10-29 に +6.9% (BTC -4.1%)、その翌日から 10-30 に -7.2%、10-31 に -7.2%。10-29 の上げは、先物の売りの強制決済が重なったという報道がある (二次情報。[CoinDCX](https://coindcx.com/blog/news/tron-trx-crypto-surges-8-as-daily-trading-volume-tops-2-billion))。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 0.97%、土日 1.13%。**土日の方が動く**。28 銘柄でこうなるのは TRX・AVAX・STRK など少数 ([[銘柄の特徴の比較]])。
- **BTC と連動が弱い理由の手がかり** (どれも推測。確かめていない):
  - 使われ方が「USDT の送金の手数料」で、相場の上げ下げで需要があまり変わらない。
  - funding が長くマイナス (下の節) で、TRX を持ったまま先物を売って値動きを消す人が多い可能性がある。
  - BTC の動きを引いた残りも、ほかの銘柄とほぼ相関しない (平均 -0.07、[[銘柄の特徴の比較]])。

**規制の経緯と値動き** (Binance 現物の日足、終値どうしの騰落率):

| 日 (UTC) | 出来事 | TRX | BTC |
|---|---|---|---|
| 2023-03-22 | 米国の証券取引委員会 (SEC) が創業者の Justin Sun と Tron Foundation などを提訴 (未登録の販売と、相場をつくる売買) | -10.8% | -3.0% |
| 2026-03-05 | SEC が Justin Sun・Tron Foundation・BitTorrent Foundation への訴えをすべて取り下げ (再提訴できない形)。関連会社の Rainberry が 1,000 万ドルの制裁金で和解 | -0.7% | -2.4% |

- 出典: [SEC LR-26496](https://www.sec.gov/enforcement-litigation/litigation-releases/lr-26496) (提訴は 2023-03、2024-04 に修正。取り下げは 2026-03-05)。
- 取り下げには議員から「政治の影響」という批判が出た (二次情報。[The Block](https://www.theblock.co/news/regulation/2026-03-06-elizabeth-warren-blasts-sec-over-justin-sun-case-warns-crypto-bills-must-address-trumps-crypto-corruption-392668))。
- 米国の ETF と Tron Inc. (TRX を持つ上場企業) の話は [[銘柄の特徴の比較]] の表 2 にある (このページでは確かめ直していない)。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (Hyperliquid は 1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (Hyperliquid は 2026-09-13 11:00〜2026-12-12 10:00 UTC の 2,160 回、Binance は 2026-09-13 16:00〜2026-12-12 08:00 UTC の 270 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | -0.00138% | 約 -12.1% | 55% |
| | 直近 30 日 | -0.00129% | 約 -11.3% | 66% |
| | 直近 7 日 | -0.00001% | 約 -0.1% | 39% |
| Binance 先物 (8 時間ごと) | 直近 90 日 | -0.0118% | 約 -12.9% | 69% |
| | 直近 30 日 | -0.0091% | 約 -9.9% | 71% |
| | 直近 7 日 | +0.0014% | 約 +1.5% | 33% |

- **売りが払う側。** 調べた 3 つの場すべてで 90 日の平均がマイナス。Bybit 先物 (8 時間ごと) は直近 90 日 -15.6%/年 (マイナスの回 81%)。
- 直近 30 日には 12 月初めの急落が入る。直近 7 日はほぼゼロに戻っている。
- Hyperliquid で金利分ちょうど (0.00125%/時) だったのは 29% の時間だけ。90 日の最小は -0.0635%/時。Binance の最小は -0.243%/回。マイナス側に大きく振れる回がある。
- Binance の上下限は 1 回あたり ±0.4875% (`fundingInfo`)。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`、Bybit `GET https://api.bybit.com/v5/market/funding/history`

## bot で扱うときの注意

- **売り持ちは費用がかかる。** funding はマイナスの時期が長く、年率 10% 超を売り側が払っていた。BTC の値動きを消すために TRX を売る、のような組み方では効いてくる。
- **BTC で隠せない。** 相関 0.4、ベータ 0.2。BTC と逆に持っても TRX 自身の動きはほとんど消えない。逆に、BTC が大きく下げる日の下げは小さい。
- **刻みが粗い場がある。** Binance 現物は 0.0001 (値段の約 3.7bp) で、気配の幅は刻み 1 つに張り付く。Binance 先物は刻みが 10 分の 1。
- **Coinbase に無い。** 米国の現物の値段を基準にする作りでは使えない。
- **Tron で送金するならエネルギーを先に用意する。** 燃やすと USDT の送金 1 回で数ドル ([[チェーンの比較]])。預けた TRX を戻すには 14 日かかる。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 6) 桁まで。今の値段では 0.00001 ドル刻み。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance と Bybit は 5 USDT 以上。
- **Hyperliquid は薄い。** 24h の代金は約 100 万ドルで、Binance 先物の 25 分の 1。

## 出典

一次情報 (すべて 2026-12-12 に確認):

- https://developers.tron.network/docs/resource-model
- https://trondao.org/research/tron-q1-2026-quarterly-report
- https://www.sec.gov/enforcement-litigation/litigation-releases/lr-26496
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size

二次情報 (2026-12-12 に確認):

- https://cryptonews.net/news/altcoins/33582892/ (2026 年 7〜9 月の発行とバーン)
- https://coindcx.com/blog/news/tron-trx-crypto-surges-8-as-daily-trading-volume-tops-2-billion (2026-10-29 の上げ)
- https://www.theblock.co/news/regulation/2026-03-06-elizabeth-warren-blasts-sec-over-justin-sun-case-warns-crypto-bills-must-address-trumps-crypto-corruption-392668
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (流通量と時価総額)

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages5.py`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (TRXUSDT と BTCUSDT の日足 366 本、出来事の日の日足)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/fundingRate`、`/fundingInfo`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Bybit: `https://api.bybit.com/v5/market/tickers`、`/instruments-info`、`/funding/history`
- OKX: `https://www.okx.com/api/v5/market/ticker`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/TRX-USD`
- TronGrid: `https://api.trongrid.io/wallet/getchainparameters`
- DefiLlama: `https://stablecoins.llama.fi/stablecoin/1` (USDT のチェーン別)、`https://api.llama.fi/v2/chains`
- 国内: bitFlyer `https://api.bitflyer.com/v1/markets`、bitbank `https://api.bitbank.cc/v1/spot/pairs`、GMO コイン `https://api.coin.z.com/public/v1/symbols`、Coincheck `https://coincheck.com/api/exchange_status`、BitTrade `https://api-cloud.bittrade.co.jp/v1/common/symbols`

## 検証

- 2026-12-15: 別の目で確認。書いた担当とは別のスクリプト (`scripts/coin_verify_2026_12_15.py`、2026-12-15 10:39 UTC ごろ取得) と公開 API で取り直した。
  - 合っていた: 2025-12-11〜2026-12-11 の高値 0.3775 (2026-05-26)・安値 0.2539 (2026-12-05)、1 日 10% 超は 0 日・5% 超は 4 日、2023-03-22 の −10.8% (BTC −3.0%)、2026-03-05 の −0.7% (BTC −2.4%)、2026-10-29〜31 の +6.9%・−7.2%・−7.2%、12-03・12-04 の −2.9%・−6.0% (BTC −10.3%・−13.9%)。Binance 現物の日足と一致。
  - 合っていた (時点差の範囲): 365 日の相関 0.40・ベータ 0.21・ボラ約 26% (普通の騰落率で計算。ページは対数で約 27%)。funding の 90 日 年率は Hyperliquid −11.2%・Binance −12.0% (ページは 12-12 時点で −12.1%・−12.9%)。Binance の上下限 ±0.4875%。
  - 合っていた (公開 API): TronGrid の設定 (エネルギー 100 sun、帯域 1,000 sun、無料帯域 600、引き出し 14 日、動的エネルギーの値 34,000)、Tron 上の USDT 908 億ドル・52.6% (DefiLlama)、Hyperliquid の最大レバレッジ 10 倍・szDecimals 0、Coinbase TRX-USD は 404、国内は bitbank・BitTrade・Coincheck に円の板があり bitFlyer・GMO コインには無い。
  - 直したところは無い。SEC の訴訟の記録 (LR-26496) は sec.gov が自動の取得を拒んだので開き直せていない (未確認)。四半期の発行とバーン (TRON DAO・cryptonews) は取り直していない。
