# LTC (Litecoin)

確認日: 2026-12-12 (実測値はすべて 2026-12-12 10:09〜10:13 UTC ごろに取得。日本時間では 2026-12-12 19:09〜19:13)

## ひとことで

- Bitcoin に近い作りの決済向けの通貨 (PoW、ブロックは 2.5 分ごと、上限 8,400 万 LTC)。次の半減期はブロック 3,360,000 で、いまの速さだと 2027-07 下旬。
- 値動きは BTC についていく (日足の相関 0.69〜0.76、ベータ 0.8〜0.9) が、BTC より荒い (直近 365 日のボラ年率約 57%)。直近 365 日で -53%。
- 2026 年に、任意で使える秘匿の仕組み (MWEB) の不具合が 2 回あり、4 月にはブロック 13 個分の履歴を書き直した。米国の現物 ETF はあるが小さい。

## 何のための通貨か

- **決済向けの PoW 通貨。** 作りは Bitcoin に近く、ブロックの間隔が 2.5 分と短い。上限は 8,400 万 LTC (CoinGecko の `max_supply`。公式文書では確かめていない)。流通は約 7,793 万 LTC (上限の約 93%)、時価総額は約 30 億ドル (CoinGecko、2026-12-12。二次情報)。
- **半減期。** 次はブロック 3,360,000。いまの高さ 3,228,611 (litecoinspace.org、2026-12-12 10:13 UTC) から残り 131,389 ブロックで、2.5 分ごとに進むとすると **2027-07-28 ごろ**。実際のブロックの速さで前後する。報酬が 1 ブロック 6.25 LTC から 3.125 LTC になるはずだが、公式文書では確かめていない (未確認)。
- **MWEB (MimbleWimble 拡張ブロック)。** 金額と宛先を隠して送れる、任意で使う別枠のブロック。普通の LTC と行き来させて (peg-in / peg-out) 使う。
  - 2026-03: 検証の不具合で、約 85,034 LTC の水増しされた peg-out が作られた (二次情報。Litecoin の事後報告を引いた [KuCoin](https://www.kucoin.com/news/flash/litecoin-addresses-mweb-bug-causing-85-000-ltc-inflation)。公式の事後報告 `litecoin.com/news/litecoin-mweb-security-incident-postmortem` は 403 で読めなかった)。
  - 2026-04-25: 古い版のノードで無効な MWEB の取引が通り、3 時間以上チェーンが分かれた。13 ブロックを書き直して (reorg) 無効な取引を消した。その間に、チェーンをまたぐ交換のサービスで二重払いが試され、損をした場もあった ([The Block](https://www.theblock.co/news/ecosystems/2026-04-25-litecoin-rewrites-three-hours-of-history-to-undo-its-first-major-privacy-layer-exploit-398892)、[CoinDesk](https://www.coindesk.com/markets/2026/04/26/litecoin-says-its-13-block-reorg-was-not-a-zero-day-but-github-commit-history-shows-otherwise)。どちらも二次情報)。CoinDesk は、修正が 3 月に非公開で入っていたと指摘している。
  - その日の値動きは小さい (LTC 2026-04-25 -0.9%、04-26 +0.4%。BTC +0.2%、+1.3%)。
  - 取引所の対応: Binance は MWEB を使った入出金に対応していないと報じられている (時期は未確認)。韓国の大手取引所は MWEB の導入を理由に 2022 年に LTC の扱いをやめた (二次情報。[Cointelegraph](https://cointelegraph.com/magazine/mimblewimble-adds-new-features-for-litecoin-but-some-exchanges-balk))。
- **ETF。** 米国の現物 ETF は Canary の LTCC (2025-10-28〜) だけで、残高は数百万ドルと小さい (二次情報。[Crypto Briefing](https://cryptobriefing.com/canary-litecoin-etf-ltcc-demand-tested/))。Grayscale の Litecoin Trust (LTCN、約 197 万 LTC) は ETF への切り替えを申請中で、承認は確かめられなかった (二次情報)。上場日 2025-10-28 の LTC は -2.8% (BTC -1.1%)。
- Litecoin のチェーンの DeFi の預かり額はほぼ無い (DefiLlama で約 66 万ドル)。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 先物 LTCUSDT | 約 354 万 LTC (約 1.36 億 USDT) | 0.01 USDT (約 2.6bp) | 価格 0.01 / 数量 0.001 / **最小約定代金 20 USDT** |
| Bybit 先物 LTCUSDT | 約 128 万 LTC (約 4,940 万 USDT) | 0.01 USDT | 価格 0.01 / 数量 0.1 / 最小約定代金 5 USDT |
| Binance 現物 LTCUSDT | 約 76.5 万 LTC (約 2,950 万 USDT) | 0.01 USDT (約 2.6bp) | 価格 0.01 / 数量 0.001 / 最小約定代金 5 USDT |
| Coinbase 現物 LTC-USD | 約 30.4 万 LTC (約 1,170 万 USD) | 0.021 USD (約 5.5bp) | 価格 0.001 / 数量 0.00000001 |
| Hyperliquid LTC perp | 約 27.8 万 LTC (約 1,080 万 USD) | 0.036 USD (約 9.4bp。1 回の取得) | 価格は有効数字 5 桁・小数 4 桁まで (今の値段では 0.001) / 数量 0.01 LTC / 最大レバレッジ 10 倍 |
| OKX 現物 LTC-USDT | 約 1,020 万 USDT | 0.01 USDT | 未取得 |

- 取得時の価格は約 38.5 ドル。
- Binance では先物の代金が現物の約 4.6 倍。
- 建玉: Binance 先物は約 4,000 万ドル ([[銘柄の特徴の比較]])、Bybit 先物は約 4,070 万ドル、Hyperliquid は約 25.8 万 LTC (約 990 万ドル)。
- Hyperliquid の板は取得したときに幅が 9.4bp と広く、上位 20 段は買い約 6.7 万、売り約 20 万ドル (1 回の取得)。ほかの銘柄より薄い。
- Binance 現物 LTCUSDT の直近 30 日の平均は 1 日あたり約 1,860 万 USDT。直近 90 日では平日が平均 2,310 万、土日が 1,770 万 USDT で、週末は約 23% 薄い。
- 国内: 円建ての板 (取引所形式) があるのは bitbank・GMO コイン・BitTrade (各社の公開 API。bitFlyer・Coincheck には無い。販売所だけの扱いはこの方法では分からない)。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`、Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`、OKX `https://www.okx.com/api/v5/market/ticker`、Coinbase Exchange `https://api.exchange.coinbase.com/products/LTC-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`l2Book`)

## 値動きの癖 (実測)

Binance 現物 LTCUSDT の日足終値 (UTC 0 時区切り、2025-12-11〜2026-12-11 の 366 本) から計算。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 92% | 4 日 | 0.76 | 0.80 |
| 直近 90 日 | 約 76% | 10 日 | 0.69 | 0.91 |
| 直近 365 日 | 約 57% | 22 日 | 0.75 | 0.88 |

- 直近 30 日は 2026-12 初めの急落 (BTC が 12-03 に -10.3%、12-04 に -13.9%) を含むので、ボラティリティが高く出ている。LTC は 12-04 に -16.1% (日中の安値は前日比 -22.4%)。
- 直近 365 日の高値は 84.89 USDT (2026-01-06)、安値は 31.13 USDT (2026-12-05)。期間の始めから終わりで -53.4%。
- 大きく動いた日: 2026-09-24 に +16.3% (BTC +0.0%。理由は未確認)、2026-08-21 に +11.2% (BTC +7.3%)、2026-02-05 に -13.8% (BTC -14.0%)、2026-11-14 に -9.9% (BTC -6.1%)。
- 2025-10-10 の市場全体の急落では、Binance 現物の日中の安値が前日比 -58.1% まで付いた (終値は -23.1%)。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 3.03%、土日 1.79%。**土日は平日の 6 割しか動かない** (ZEC と並んで、28 銘柄で最も小さい。[[銘柄の特徴の比較]])。
- **BTC との連動。** 作りが Bitcoin に近く、BTC の動きにほぼついていく。BTC と同じ日に BTC より少し大きく下げる日が多い (12-04、02-05)。LTC だけの材料で動いた日は少ない。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (Hyperliquid は 1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (Hyperliquid は 2026-09-13 11:00〜2026-12-12 10:00 UTC の 2,160 回、Binance は 2026-09-13 16:00〜2026-12-12 08:00 UTC の 270 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | 0.00088% | 約 7.7% | 17% |
| | 直近 30 日 | 0.00028% | 約 2.4% | 32% |
| | 直近 7 日 | 0.00048% | 約 4.2% | 29% |
| Binance 先物 (8 時間ごと) | 直近 90 日 | 0.0038% | 約 4.2% | 24% |
| | 直近 30 日 | 0.0007% | 約 0.7% | 41% |
| | 直近 7 日 | 0.0003% | 約 0.3% | 38% |

- 買いが払う側だが、直近 30 日 (12 月初めの急落を含む) からはほぼゼロ。
- Hyperliquid は全体の 56% の時間が、ちょうど 0.00125%/時 (金利分だけ。年率約 11%)。90 日の最大は +0.0125%/時、最小は -0.0059%/時。
- Bybit 先物 (8 時間ごと) は直近 90 日 +3.4%/年 (マイナスの回 27%)、直近 30 日 +2.1%、直近 7 日 -0.7%。
- Binance の上下限は 1 回あたり ±0.375% (`fundingInfo`)。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`、Bybit `GET https://api.bybit.com/v5/market/funding/history`

## bot で扱うときの注意

- **Binance 先物の最小約定代金が 20 USDT。** ほかの多くの銘柄 (5 USDT) より大きい。小さな注文を分けて出す作りでは引っかかる。
- **Hyperliquid の板が薄い。** 幅が 9bp 開いている瞬間があり、上位 20 段で片側数万〜20 万ドル。Hyperliquid だけで大きく売買しない。
- **チェーンの履歴が書き直されたことがある。** 2026-04 は 13 ブロック (3 時間分以上)。LTC の入金を受けるなら、確定とみなすまで多めに待つ (推測。取引所ごとの待ち回数は未確認)。MWEB を経由した入出金は対応していない取引所がある。
- **荒い BTC。** 相関 0.75、ベータ 0.88。BTC と逆に持てば大半は消える。
- **半減期は予定された出来事。** 2027-07 下旬ごろ。日付はブロックの速さで前後する。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 4) 桁まで。今の値段では 0.001 ドル刻み。100 ドルを超えると 0.01 ドル刻み。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance 先物は 20 USDT 以上、Binance 現物と Bybit は 5 USDT 以上。

## 出典

一次情報 (すべて 2026-12-12 に確認):

- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size
- https://litecoin.com/news/litecoin-mweb-security-incident-postmortem (403 で本文は読めず。検索結果の抜粋のみ)

二次情報 (2026-12-12 に確認):

- https://www.theblock.co/news/ecosystems/2026-04-25-litecoin-rewrites-three-hours-of-history-to-undo-its-first-major-privacy-layer-exploit-398892 (2026-04 の書き直し)
- https://www.coindesk.com/markets/2026/04/26/litecoin-says-its-13-block-reorg-was-not-a-zero-day-but-github-commit-history-shows-otherwise
- https://www.kucoin.com/news/flash/litecoin-addresses-mweb-bug-causing-85-000-ltc-inflation (2026-03 の不具合)
- https://cointelegraph.com/magazine/mimblewimble-adds-new-features-for-litecoin-but-some-exchanges-balk (MWEB と取引所)
- https://cryptobriefing.com/canary-litecoin-etf-ltcc-demand-tested/ (LTCC の残高)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (流通量・上限・時価総額)

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages5.py`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (LTCUSDT と BTCUSDT の日足 366 本、出来事の日の日足)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/fundingRate`、`/fundingInfo`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Bybit: `https://api.bybit.com/v5/market/tickers`、`/instruments-info`、`/funding/history`
- OKX: `https://www.okx.com/api/v5/market/ticker`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/LTC-USD`、`/stats`、`/ticker`
- litecoinspace.org: `https://litecoinspace.org/api/blocks/tip/height` (ブロック高)
- DefiLlama: `https://api.llama.fi/v2/chains`
- 国内: bitFlyer `https://api.bitflyer.com/v1/markets`、bitbank `https://api.bitbank.cc/v1/spot/pairs`、GMO コイン `https://api.coin.z.com/public/v1/symbols`、Coincheck `https://coincheck.com/api/exchange_status`、BitTrade `https://api-cloud.bittrade.co.jp/v1/common/symbols`

## 検証

未検証
