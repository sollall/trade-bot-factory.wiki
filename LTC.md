# LTC (Litecoin)

確認日: 2026-12-12 (実測値はすべて 2026-12-12 10:09〜10:13 UTC ごろに取得。日本時間では 2026-12-12 19:09〜19:13)。2026-12-15 に追記 (「2026-12-15 追記」と書いた箇所。その実測値は 2026-12-15 02:52〜02:57 UTC ごろ、日本時間 12-15 11:52〜11:57 に取得)

## ひとことで

- Bitcoin に近い作りの決済向けの通貨 (PoW、ブロックは 2.5 分ごと、上限 8,400 万 LTC)。次の半減期はブロック 3,360,000 で、いまの速さだと 2027-07 下旬。
- 値動きは BTC についていく (日足の相関 0.69〜0.76、ベータ 0.8〜0.9) が、BTC より荒い (直近 365 日のボラ年率約 57%)。直近 365 日で -53%。
- 2026 年に、任意で使える秘匿の仕組み (MWEB) の不具合が 2 回あり、4 月にはブロック 13 個分の履歴を書き直した。米国の現物 ETF はあるが小さい。
- **2026-12-15 追記:** いまの採掘の報酬は 1 ブロック 6.25 LTC (チェーンの 24 時間の新規発行から確認)。新規発行は 1 日約 3,594 LTC (約 14 万ドル)、年に流通の約 1.7%。直近 1 週間のブロックは平均 151 秒で、半減期は 2027-07-30 ごろ。直近 90 日は BTC (−40%) より下げが小さい (−23%)。韓国の Upbit・Bithumb には今も LTC の市場が無い。funding は 4 つの場とも小さなプラスで、偏りは小さい。

## 何のための通貨か

- **決済向けの PoW 通貨。** 作りは Bitcoin に近く、ブロックの間隔が 2.5 分と短い。上限は 8,400 万 LTC (CoinGecko の `max_supply`。公式文書では確かめていない)。流通は約 7,793 万 LTC (上限の約 93%)、時価総額は約 30 億ドル (CoinGecko、2026-12-12。二次情報)。
- **半減期。** 次はブロック 3,360,000。いまの高さ 3,228,611 (litecoinspace.org、2026-12-12 10:13 UTC) から残り 131,389 ブロックで、2.5 分ごとに進むとすると **2027-07-28 ごろ**。実際のブロックの速さで前後する。報酬が 1 ブロック 6.25 LTC から 3.125 LTC になるはずだが、公式文書では確かめていない (未確認)。 (2026-12-15 検証で確認: Litecoin Core のソースで、半減の間隔は 840,000 ブロック (`nSubsidyHalvingInterval`)、報酬は 50 LTC を半減の回数だけ半分にする (`GetBlockSubsidy`)。ブロック 3,360,000 は 4 回目で、6.25 → 3.125 LTC。上限 8,400 万も 50 × 840,000 × 2 で同じ値になる。[chainparams.cpp](https://github.com/litecoin-project/litecoin/blob/master/src/chainparams.cpp)、[validation.cpp](https://github.com/litecoin-project/litecoin/blob/master/src/validation.cpp)、確認日 2026-12-15)
- **MWEB (MimbleWimble 拡張ブロック)。** 金額と宛先を隠して送れる、任意で使う別枠のブロック。普通の LTC と行き来させて (peg-in / peg-out) 使う。
  - 2026-03: 検証の不具合で、約 85,034 LTC の水増しされた peg-out が作られた (二次情報。Litecoin の事後報告を引いた [KuCoin](https://www.kucoin.com/news/flash/litecoin-addresses-mweb-bug-causing-85-000-ltc-inflation)。公式の事後報告 `litecoin.com/news/litecoin-mweb-security-incident-postmortem` は 403 で読めなかった)。
  - 2026-04-25: 古い版のノードで無効な MWEB の取引が通り、3 時間以上チェーンが分かれた。13 ブロックを書き直して (reorg) 無効な取引を消した。その間に、チェーンをまたぐ交換のサービスで二重払いが試され、損をした場もあった ([The Block](https://www.theblock.co/news/ecosystems/2026-04-25-litecoin-rewrites-three-hours-of-history-to-undo-its-first-major-privacy-layer-exploit-398892)、[CoinDesk](https://www.coindesk.com/markets/2026/04/26/litecoin-says-its-13-block-reorg-was-not-a-zero-day-but-github-commit-history-shows-otherwise)。どちらも二次情報)。CoinDesk は、修正が 3 月に非公開で入っていたと指摘している。
  - その日の値動きは小さい (LTC 2026-04-25 -0.9%、04-26 +0.4%。BTC +0.2%、+1.3%)。
  - 取引所の対応: Binance は MWEB を使った入出金に対応していないと報じられている (時期は未確認)。韓国の大手取引所は MWEB の導入を理由に 2022 年に LTC の扱いをやめた (二次情報。[Cointelegraph](https://cointelegraph.com/magazine/mimblewimble-adds-new-features-for-litecoin-but-some-exchanges-balk))。
- **ETF。** 米国の現物 ETF は Canary の LTCC (2025-10-28〜) だけで、残高は数百万ドルと小さい (二次情報。[Crypto Briefing](https://cryptobriefing.com/canary-litecoin-etf-ltcc-demand-tested/))。Grayscale の Litecoin Trust (LTCN、約 197 万 LTC) は ETF への切り替えを申請中で、承認は確かめられなかった (二次情報)。上場日 2025-10-28 の LTC は -2.8% (BTC -1.1%)。
- Litecoin のチェーンの DeFi の預かり額はほぼ無い (DefiLlama で約 66 万ドル)。

### 発行・半減期・手数料の取り直し (2026-12-15 追記)

取得は 2026-12-15 02:52〜02:57 UTC (日本時間 11:52〜11:57)。BTC は約 45,500 ドルで、12-03・12-04 の急落の 11 日後。BTC は直近 30 日で −28.7%、90 日で −39.5% (日足の終値、12-14 まで)。LTC は約 39.6 ドル。

- **いまの報酬は 1 ブロック 6.25 LTC。** Blockchair の 24 時間の値で、ブロック 575 個に対して新規発行 (`inflation_24h`) が 3,593.78 LTC。割ると 6.2500 LTC/ブロックで、手数料を含まない採掘の報酬だけの値。上で「6.25 から 3.125 になるはず」と未確認にしていたうち、いまが 6.25 であることは確かめられた。半減期のあとに 3.125 になることは、ここではチェーンの決まりの文書で確かめていない (**未確認**。「半減期」という名前のとおりなら半分になる)。
- **新規発行は 1 日 約 3,594 LTC (約 14.2 万ドル)。** 2.5 分ごとなら 1 日 576 ブロックで、年に約 131 万 LTC。流通 (約 7,794 万 LTC、Blockchair) の約 1.7%。半減期のあとは約 0.84%。上限 8,400 万までの残りは約 606 万 LTC。
  - 比べる数字: Binance 現物 LTCUSDT の 24h の代金は約 1,670 万ドル。新規発行はその約 0.9%。
- **半減期の見込みを取り直した。** ブロック高は 3,230,186 (litecoinspace.org)。残りは 129,814 ブロック。直近 4,032 ブロック (約 1 週間) の平均の間隔は 151.0 秒で、この速さが続くと **2027-07-30 ごろ**。ちょうど 150 秒なら 2027-07-28 (12-12 の見込みと同じ)。
- **手数料はごく小さい。** 直近 24 時間の取引は約 14.9 万件、手数料は中央値で約 0.0003 ドル、平均で約 0.0015 ドル (Blockchair)。
- CoinGecko の流通は約 7,794 万 LTC、時価総額 約 30.8 億ドル、23 位 (二次情報)。Blockchair の値と合う。
- MWEB の中にある LTC の量 (peg-in から peg-out を引いた残り) は、今回も取れていない (**未確認**)。2026-03 の水増しの不具合 (上) のあと、MWEB の残高がどうなったかも確かめていない (**未確認**)。
- ETF: 2026-09-22 時点の Canary の LTCC の純資産は約 860 万ドル、Grayscale は 2026-09-11 に ETF への申請を出し、承認待ち、という記事がある (二次。[24/7 Wall St.](https://247wallst.com/investing/cryptocurrency/2026/09/29/why-is-litecoin-up-44-while-bitcoin-is-up-just-8/)、検索結果の要約で確認)。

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

### ほかの場と板の厚み (2026-12-15 追記)

取得は 2026-12-15 02:52〜02:57 UTC (火曜の昼、日本時間)。価格は約 39.6 ドル。円は ECB の参考レート (1 ドル = 161.87 円、2026-12-14) でドルに直した。

| 場 | 24h の代金 | 建玉 | 中値から ±0.5% の指値 (買い / 売り) | ±1% (買い / 売り) | 気配の幅 |
|---|---|---|---|---|---|
| Binance 先物 LTCUSDT | 約 8,260 万ドル | 約 4,140 万ドル (105 万 LTC) | 約 119 万 / 73 万ドル | 約 238 万 / 115 万ドル | 2.5bp |
| Gate 先物 | 約 6,210 万ドル | (下の注) | 未取得 | 未取得 | — |
| OKX 先物 LTC-USDT-SWAP | 約 4,290 万ドル | 約 1,610 万ドル | 約 88 万 / 39 万 | 約 133 万 / 75 万 | 2.5bp |
| Bybit 先物 | 約 3,130 万ドル | 約 3,930 万ドル | 約 107 万 / 74 万 | 約 158 万 / 106 万 | 2.5bp |
| Binance 現物 | 約 1,670 万ドル | — | 約 19 万 / 16 万 | 約 27 万 / 20 万 | 2.5bp |
| Hyperliquid LTC perp | 約 870 万ドル | 約 1,040 万ドル (26.2 万 LTC) | 12.5 万 / 6.1 万 以上 (20 段で ±0.5% に届かない) | 同じ | 0.25bp |
| Gate 現物 | 約 800 万ドル | — | 未取得 | 未取得 | — |
| Coinbase LTC-USD | 約 740 万ドル | — | 約 40 万 / 13 万 | 約 61 万 / 21 万 | 1.3bp |
| OKX 現物 | 約 730 万ドル | — | 約 12 万 / 7.2 万 | 約 15 万 / 12 万 | 2.5bp |
| Kraken LTCUSD | 約 600 万ドル | — | 約 46 万 / 22 万 | 約 81 万 / 63 万 | 2.5bp |
| Bybit 現物 | 約 430 万ドル | — | 約 5.7 万 / 4.7 万 | 約 6.8 万 / 6.9 万 | 2.5bp |
| bitbank LTC/JPY | 約 3,320 万円 (約 20.5 万ドル) | — | 未取得 | 未取得 | 15bp |
| GMO コイン LTC_JPY (レバレッジ) | 約 3,330 万円 | — | 未取得 | 未取得 | 16bp |
| GMO コイン LTC (現物) | 約 1,190 万円 | — | 未取得 | 未取得 | 19bp |
| BitTrade ltcjpy | 約 280 万円 | — | 未取得 | 未取得 | 113bp |

- **24 時間の代金は 12-12 より少ない。** Binance 先物は約 1.36 億 → 8,260 万ドル。建玉は Binance 約 4,000 万 → 4,140 万ドル、Bybit 約 4,070 万 → 3,930 万ドル、Hyperliquid 約 990 万 → 1,040 万ドル。
- **Bybit 先物は代金のわりに建玉が大きい** (代金 3,130 万ドルに対して建玉 3,930 万ドル。Binance は代金が建玉の 2 倍)。
- **米国の現物の場が厚い。** Coinbase と Kraken の ±1% の買いは 61 万・81 万ドルで、Binance 現物 (27 万) より厚い。
- **板は買い側が厚い。** Binance 先物・OKX 先物・Coinbase とも、±1% の買いが売りの 1.5〜3 倍 (1 回の取得)。
- **Hyperliquid の気配の幅は 0.25bp。** 12-12 に 9.4bp 開いていたのは、その瞬間だけだったと見える。板の 20 段は ±0.5% に届かず、全部で買い 12.5 万 / 売り 6.1 万ドル。
- **国内の値段はほぼ同じ。** bitbank は Binance 現物より約 +0.11%、GMO コインの現物 −0.01%、レバレッジ −0.11% (円を ECB の参考レートで直した値。参考レートは前日の値なので、0.1% 程度の差は為替のずれの範囲)。
- **韓国の大手にはまだ無い。** Upbit (`/v1/market/all`) と Bithumb (`/v1/market/all`) の銘柄一覧に LTC は無い (上の、2022 年に MWEB を理由に扱いをやめた件と合う)。
- Gate 先物の建玉は、API から計算した値がほかの場と合う数え方か確かめていないので載せない (**未確認**)。
- 刻みと上限: Binance 先物の最小約定代金は 20 USDT のまま。Bybit 先物は最大 75 倍、OKX 先物は 1 枚 = 1 LTC・最小 0.1 枚・最大 50 倍、Hyperliquid は最大 10 倍。
- 出典 (公開 API): Binance `/api/v3/depth`・`/fapi/v1/depth`・`/openInterest`・`/exchangeInfo`、OKX `/api/v5/market/books`・`/public/open-interest`・`/public/instruments`、Bybit `/v5/market/orderbook`・`/tickers`・`/instruments-info`、Hyperliquid `l2Book`・`metaAndAssetCtxs`、Coinbase `/products/LTC-USD/book?level=2`、Kraken `/0/public/Depth`、Gate `/api/v4/spot/tickers`・`/futures/usdt/tickers`、bitbank `https://public.bitbank.cc/ltc_jpy/ticker`、GMO コイン `https://api.coin.z.com/public/v1/ticker`、BitTrade `/market/detail/merged`、為替 `https://api.frankfurter.app/latest`

### 上場廃止・監視の印 (2026-12-15 追記)

- **Binance:** 銘柄のタグは `Payments` と `mining-zone` (`get-products`)。監視タグ (Monitoring Tag) も Seed タグも付いていない。
- **廃止のお知らせ:** Binance (廃止の分類の直近 50 件)・Bybit (直近 100 件)・OKX (1 ページ目) の題に LTC は出てこない (2026-06-09 以降の計 170 件)。Gate の先物の `in_delisting` は `false`。
- 韓国の Upbit・Bithumb は、上のとおり LTC の市場そのものが無い。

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

### 取り直しと、長い目の値動き (2026-12-15 追記)

Binance 現物 LTCUSDT の日足 (最初の足は 2017-12-13、終わりは 2026-12-14)。計算のやり方は上と同じ。「日中」は前日の終値から見たその日の安値・高値。

| 期間 | ボラ (年率) | BTC との相関 | ベータ | BTC が上げた日だけのベータ | BTC が下げた日だけのベータ | 期間の騰落 (BTC) |
|---|---|---|---|---|---|---|
| 直近 30 日 | 約 86% | 0.76 | 0.77 | 0.44 | 0.82 | −11.0% (−28.7%) |
| 直近 90 日 | 約 76% | 0.69 | 0.90 | 0.59 | 0.90 | −22.7% (−39.5%) |
| 直近 365 日 | 約 57% | 0.75 | 0.87 | 0.75 | 0.90 | −49.8% (−48.1%) |

- **直近 90 日は BTC より下げが小さい。** BTC −39.5% に対して LTC −22.7%。ただ、BTC が上げた日のベータは 0.59 で、上げの日にもあまりついていかない。
- 上の「BTC と同じ日に BTC より少し大きく下げる日が多い」(12-12) は、急落の 2 日 (12-04、02-05) の話。BTC が下げた日全体のベータは 0.82〜0.90 で 1 より小さい。
- 直近 365 日のボラは BTC (約 49%) の約 1.2 倍。ほかの銘柄との相関は SOL 0.78、DOGE 0.78、ETH 0.74 (直近 365 日)。
- 日中の値幅 (高値 ÷ 安値 − 1) の平均は、直近 365 日で 4.7%、直近 90 日で 6.0%。
- **上場からの位置。** 終値の高値は 387.8 USDT (2021-05-09)、日中の高値は 413.49 USDT (2021-05-10)。今は終値の高値から −89.8%。
- 年ごとの騰落率 (Binance 現物): 2018 年 −87%、2019 年 +38%、2020 年 +201%、2021 年 +18%、2022 年 −52%、2023 年 +4%、2024 年 +42%、2025 年 −26%、2026 年 (12-14 まで) −48%。
- 大きく動いた日 (終値どうし、かっこ内は BTC):

| 日付 (UTC) | LTC | BTC | メモ |
|---|---|---|---|
| 2020-03-12 | −38.5% | −39.5% | 市場全体の急落 |
| 2021-05-19 | −36.8% (日中の安値 −50.0%) | −14.4% | 市場全体の急落 |
| 2025-10-10 | −23.1% (**日中の安値 −58.1%**) | −7.3% | 市場全体の急落 |
| 2018-02-14 | +33.0% | +10.7% | 理由は確かめていない |
| 2021-05-24 | +30.1% | +11.9% | 05-19 の急落からの戻り |
| 2023-06-30 | +28.3% | +0.1% | 理由は確かめていない |
| 2026-09-24 | +16.3% | +0.0% | 上の「理由は未確認」の日。報道は、前日までのチェーン上の送金の急増、先物の建玉の 1 日 1.3 億ドル超の増加、Grayscale の ETF の申請 (09-11) を挙げる。CoinDesk の記事は「はっきりした理由は無い」としたと伝えられる ([24/7 Wall St.](https://247wallst.com/investing/cryptocurrency/2026/09/29/why-is-litecoin-up-44-while-bitcoin-is-up-just-8/)、[KuCoin](https://www.kucoin.com/news/flash/litecoin-surges-35-amid-network-activity-and-2027-halving-expectations)。二次、検索結果の要約で確認) |

- BTC と関係なく大きく上げた日は、上場からでも数えるほどしか無い。下げの大きい日は、ほぼ市場全体の急落の日。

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

### 4 つの場の比較 (2026-12-15 追記)

実測は 2026-09-16〜2026-12-15 02:5x UTC の 90 日。年率は「期間の率の合計 ÷ 日数 × 365」。かっこ内はマイナスだった回の割合。

| 場 (間隔) | 直近 90 日 | 直近 30 日 | 直近 7 日 | 1 回の上下限 |
|---|---|---|---|---|
| Binance LTCUSDT (8 時間) | +4.1% (26%) | +0.8% (40%) | +1.2% (38%) | ±0.375% |
| OKX LTC-USDT-SWAP (8 時間) | +4.1% (25%) | +1.9% (36%) | −0.8% (48%) | ±1% |
| Bybit LTCUSDT (8 時間) | +3.3% (29%) | +2.0% (34%) | +1.9% (38%) | ±0.66% |
| Hyperliquid LTC (1 時間) | +7.2% (18%) | +1.8% (35%) | +0.6% (43%) | ([[Hyperliquid]]) |

- **4 つの場とも小さく、そろっている。** 直近 30 日は年率 +1〜+2%。90 日の 1 回の最小は Binance −0.012%、Bybit −0.016%、OKX −0.011% で、大きくマイナスに振れた回が無い。
- Hyperliquid の 90 日が高いのは、金利分 (0.00125%/時、年率約 11%) だけの時間が長いため (上)。直近 30 日はほかの場と同じくらいまで下がった。
- 取得した瞬間の次の回の率 (`predictedFundings`): Binance +0.0004%/8 時間、Bybit −0.0065%/8 時間、Hyperliquid −0.0037%/時。
- 出典: 上に加えて OKX `GET https://www.okx.com/api/v5/public/funding-rate-history`・`/public/funding-rate`、Bybit `/v5/market/instruments-info`、Hyperliquid `predictedFundings`

## bot で扱うときの注意

- **Binance 先物の最小約定代金が 20 USDT。** ほかの多くの銘柄 (5 USDT) より大きい。小さな注文を分けて出す作りでは引っかかる。
- **Hyperliquid の板が薄い。** 幅が 9bp 開いている瞬間があり、上位 20 段で片側数万〜20 万ドル。Hyperliquid だけで大きく売買しない。
- **チェーンの履歴が書き直されたことがある。** 2026-04 は 13 ブロック (3 時間分以上)。LTC の入金を受けるなら、確定とみなすまで多めに待つ (推測。取引所ごとの待ち回数は未確認)。MWEB を経由した入出金は対応していない取引所がある。
- **荒い BTC。** 相関 0.75、ベータ 0.88。BTC と逆に持てば大半は消える。
- **半減期は予定された出来事。** 2027-07 下旬ごろ。日付はブロックの速さで前後する。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 4) 桁まで。今の値段では 0.001 ドル刻み。100 ドルを超えると 0.01 ドル刻み。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance 先物は 20 USDT 以上、Binance 現物と Bybit は 5 USDT 以上。

### 2026-12-15 追記

- **Hyperliquid の幅は普段は狭い。** 12-12 の 9.4bp は 1 回の取得の値で、今回は 0.25bp。ただし板の 20 段は全部で片側 6〜13 万ドルで、厚くはない。
- **現物は米国の場も使える。** Coinbase と Kraken の板は Binance 現物より厚かった (±1% の買いで 61 万・81 万ドル対 27 万ドル)。
- **funding で稼げる幅も払う幅も小さい。** 直近 30 日は 4 つの場とも年率 +1〜+2%。場どうしの差も小さい。
- **半減期は 2027-07-30 ごろ** (直近 1 週間のブロックの速さで計算)。新規発行は 1 日 約 14 万ドル分で、Binance 現物の 24h の代金の 1% 弱。半減期で半分になっても、日々の売買の量に比べれば小さい。
- **韓国の大手に市場が無い。** 韓国の値段との差 (いわゆるキムチプレミアム) を使う仕組みは、LTC では Upbit・Bithumb の板が無いので組めない。
- 上場廃止・監視の印は無い (上)。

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

### 2026-12-15 の追記の出典

二次情報 (2026-12-15 に確認、検索結果の要約で確認し本文は読んでいない):

- https://247wallst.com/investing/cryptocurrency/2026/09/29/why-is-litecoin-up-44-while-bitcoin-is-up-just-8/ (2026-09-24 の上げ、LTCC の純資産、Grayscale の申請)
- https://www.kucoin.com/news/flash/litecoin-surges-35-amid-network-activity-and-2027-halving-expectations (2026-09 の上げ)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (流通量・時価総額・順位)

実測に使った公開 API (読み取りだけ、認証なし、2026-12-15 02:52〜02:57 UTC。スクリプトは `scripts/coin_pages_2026_12_15.py`):

- Blockchair `https://api.blockchair.com/litecoin/stats` (24 時間のブロック数・新規発行・手数料・流通)
- litecoinspace.org `https://litecoinspace.org/api/blocks/tip/height`・`/api/block-height/<高さ>`・`/api/block/<ハッシュ>` (ブロック高と、直近 4,032 ブロックの間隔)
- Binance: 現物の日足 (2017-12-13 から全部)・`/api/v3/depth`、先物 `/fapi/v1/ticker/24hr`・`/depth`・`/openInterest`・`/premiumIndex`・`/fundingRate`・`/fundingInfo`・`/exchangeInfo`、銘柄のタグ `https://www.binance.com/bapi/asset/v2/public/asset-service/product/get-products`、廃止のお知らせ `https://www.binance.com/bapi/composite/v1/public/cms/article/list/query` (`catalogId=161`)
- OKX `https://www.okx.com/api/v5/market/ticker`・`/market/books`・`/public/open-interest`・`/public/instruments`・`/public/funding-rate-history`・`/public/funding-rate`・`/support/announcements`
- Bybit `https://api.bybit.com/v5/market/tickers`・`/orderbook`・`/instruments-info`・`/funding/history`・`/v5/announcements/index`
- Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`、`predictedFundings`)
- Coinbase `https://api.exchange.coinbase.com/products/LTC-USD/stats`・`/book?level=2`、Kraken `https://api.kraken.com/0/public/Ticker`・`/Depth`、Gate `https://api.gateio.ws/api/v4/spot/tickers`・`/futures/usdt/tickers`・`/futures/usdt/contracts/LTC_USDT`
- Upbit `https://api.upbit.com/v1/market/all?isDetails=true`、Bithumb `https://api.bithumb.com/v1/market/all?isDetails=true` (LTC が無いこと)
- 国内: bitbank `https://public.bitbank.cc/ltc_jpy/ticker`、GMO コイン `https://api.coin.z.com/public/v1/ticker?symbol=LTC`・`?symbol=LTC_JPY`、BitTrade `https://api-cloud.bittrade.co.jp/market/detail/merged?symbol=ltcjpy`。為替 `https://api.frankfurter.app/latest`

## 検証

2026-12-15: 別の目で確認。書いた担当とは別のスクリプト (`scripts/coin_verify_2026_12_15.py`、2026-12-15 10:39 UTC ごろ取得) と公開 API で測り直した。
- 合っていた: 直近 365 日のボラ約 56%・相関 0.75・ベータ 0.87・騰落 −49.8%、365 日の高値 84.89 (2026-01-06)・安値 31.13 (2026-12-05)、上場からの終値の高値 387.8 (2021-05-09)・日中の高値 413.49 (2021-05-10)、年ごとの騰落率、表と本文の大きく動いた日 (2020-03-12・2021-05-19・2018-02-14・2021-05-24・2023-06-30・2025-10-10・2026-02-05・08-21・09-24・11-14・12-04・04-25・04-26・2025-10-28) の騰落率と日中の値、Hyperliquid funding 90 日 年率約 7.1%、Binance 90 日 約 4.1%、Binance の上下限 ±0.375%、Binance 先物の最小約定代金 20 USDT、Hyperliquid の szDecimals 2・最大 10 倍、CoinGecko の流通 約 7,793 万・上限 8,400 万、Blockchair の 24 時間の新規発行 (570 ブロックで 3,562.5 LTC = 6.25 LTC/ブロック)、Upbit・Bithumb に LTC が無いこと、国内で円の板があるのは bitbank・GMO コイン・BitTrade。
- 直した: 「半減期のあと 3.125 LTC」と「上限 8,400 万」が未確認だったのを、Litecoin Core のソースで確かめて追記した (上の「半減期」の項)。
- 確かめていない: MWEB の 2 件の事故、ETF の残高 (記事を開き直していない)。板・出来高の表 (1 回の取得)。

