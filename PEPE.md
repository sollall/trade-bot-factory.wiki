# PEPE

確認日: 2026-12-12 (実測値はすべて 2026-12-12 10:10〜10:18 UTC ごろに取得。日本時間では 2026-12-12 19:10〜19:18)。2026-12-15 に追記 (「2026-12-15 追記」と書いた箇所。その実測値は 2026-12-15 02:52〜02:57 UTC ごろ、日本時間 12-15 11:52〜11:57 に取得)

## ひとことで

- Ethereum の上のミームの通貨。用途は無く、発行量は 420.69 兆枚で固定。追加の発行も、運営による買い戻しも無い。
- **場によって単位と名前が違う。** 現物は 1 枚単位の `PEPEUSDT`、Binance と Bybit の先物は 1,000 枚単位の `1000PEPEUSDT`、Hyperliquid は 1,000 枚単位の `kPEPE`、OKX の先物は 1 枚 = 1,000 万 PEPE。
- 値動きは「荒い BTC」で、DOGE とよく似る。funding は直近 30 日、Binance と Hyperliquid の両方で大きくマイナス (売りが払う側)。
- **2026-12-15 追記:** 売買の中心は Binance 先物と OKX 先物 (24h で 1.66 億・0.99 億ドル)。BTC が上げる日は BTC の約 1.5 倍動き、下げる日は 0.9 倍ほど (直近 365 日)。直近 90 日は BTC が −40% のなかで +4%。funding の売りの払いは Binance と OKX で深く、Bybit は浅い (直近 30 日の年率 −27%・−20% に対し −5%)。Binance の監視タグは無く、Seed タグは 2025-07 に外れている。

## 何のための通貨か

- **ミーム。** 公式サイトは「税 (売買ごとの手数料) なし、事前販売なし、LP トークンは焼いた、契約の管理者権限は放棄した」と書いている。用途は書いていない。[pepe.vip](https://www.pepe.vip/)
- **供給。** 420,690,000,000,000 枚 ([pepe.vip](https://www.pepe.vip/))。チェーン上の `totalSupply` は約 420,689.9 兆枚 (実測) で、少しだけ焼かれて減っている。焼却用のアドレス (`0x…dEaD`) に約 6.92 兆枚 (1.64%) がある (実測)。全部が流通扱い (CoinGecko、二次情報)。時価総額は約 15 億ドル。
- **大口の偏り。** Etherscan の保有者の一覧 (2026-12-12 に確認) では、上位 10 の口座で約 38%、上位 100 で約 77%。ただし上位の多くは取引所の口座:
  - 1 位 Binance の保管用口座 (11.9%)、3 位 Binance の別の保管用口座 (4.9%)、5 位 OKX (2.9%)、6 位 Bybit (1.9%)、8 位 Poloniex、9 位 Bithumb、10 位 焼却用アドレス (1.6%)、11 位 BtcTurk、13 位 Crypto.com、14 位 Binance。
  - 名前の付いていない口座が 2 位 (6.5%)、4 位 (3.1%)、7 位 (1.9%) にある。持ち主は未確認。
  - 個人で最大の保有者は Justin Sun 氏 (約 5,100 万ドル分、Arkham の 2026-10-27 の表示) という報道がある ([Crypto Briefing](https://cryptobriefing.com/justin-sun-top-pepe-holder-51-million/)、二次情報)。
  - 取引所の口座に多くあるので、「大口が売る」というより、取引所の中で売り買いが回っている形 (推測)。

### 供給と大口の取り直し (2026-12-15 追記)

取得は 2026-12-15 02:52〜02:57 UTC (日本時間 11:52〜11:57)。BTC は約 45,500 ドルで、12-03・12-04 の急落の 11 日後。BTC は直近 30 日で −28.7%、90 日で −39.5% (日足の終値、12-14 まで)。

- **総量は変わっていない。** `totalSupply` は約 420,689.9 兆枚、焼却用アドレスに約 6.92 兆枚 (1.64%)。12-12 と同じ (Ethereum の公開 RPC)。追加の発行の仕組みが無いので、アンロックの予定も無い (上の公式サイト)。
- **上位の保有の割合** (Ethplorer の `getTopTokenHolders`): 1 位 11.92%、2 位 6.48%、3 位 4.87%、4 位 3.08%、5 位 3.04%。上位 10 で約 38.3%、上位 20 で約 50.9%。12-12 の Etherscan の一覧 (上位 10 で約 38%) とほぼ同じ。上位 11〜20 位の口座のどれが取引所かは、Ethplorer の結果だけでは分からない (**未確認**)。
- CoinGecko では時価総額 約 14.6 億ドル、50 位 (二次情報)。

## 流動性と主な取引の場 (実測)

**単位に注意。** 下の出来高は PEPE の枚数にそろえた。

| 場 | 銘柄名と単位 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|---|
| Binance 先物 | `1000PEPEUSDT` (1 = 1,000 PEPE) | 約 51.7 兆 PEPE (約 1.85 億 USDT) | 0.0000001 USDT/1,000 枚 (約 0.27bp) | 価格 0.0000001 / 数量 1 (= 1,000 PEPE) / 最小約定代金 5 USDT |
| OKX 先物 | `PEPE-USDT-SWAP` (1 枚 = 1,000 万 PEPE) | 約 33.5 兆 PEPE (約 1.2 億 USDT) | 0.0000000001 USDT | 価格 0.0000000001 / 数量 0.1 枚 |
| Bybit 先物 | `1000PEPEUSDT` (1 = 1,000 PEPE) | 約 16.1 兆 PEPE (約 5,790 万 USDT) | 0.000001 USDT/1,000 枚 (約 2.75bp) | 価格 0.000001 / 数量 100 (= 10 万 PEPE) / 最小 5 USDT |
| Binance 現物 | `PEPEUSDT` (1 枚単位) | 約 6.14 兆 PEPE (約 2,200 万 USDT) | 0.00000001 USDT (約 27bp) | 価格 0.00000001 / 数量 1 / 最小約定代金 1 USDT |
| Hyperliquid perp | `kPEPE` (1 = 1,000 PEPE) | 約 2.01 兆 PEPE (約 719 万 USD) | 0.000001 USD/1,000 枚 (約 2.75bp) | 価格は有効数字 5 桁・小数 6 桁まで / 数量 1 kPEPE / 最大レバレッジ 10 倍 |
| OKX 現物 | `PEPE-USDT` | 約 2.51 兆 PEPE (約 900 万 USDT) | 約 2.75bp | 未取得 |
| Bybit 現物 | `PEPEUSDT` | 約 1.60 兆 PEPE (約 579 万 USDT) | 0.000000002 USDT (約 5bp) | 価格 0.000000001 / 最小 5 USDT |
| Coinbase 現物 | `PEPE-USD` | 約 0.44 兆 PEPE | 0.00000001 USD (約 27bp) | 価格 0.00000001 / 数量 1 |

- 取得時の価格は 1 PEPE 約 0.00000363 ドル (1,000 PEPE で約 0.00363 ドル)。
- **Binance の現物と Coinbase は刻みが粗い。** 1 刻みが値段の約 27bp で、気配の幅もちょうど 1 刻み。Binance 先物は刻みが 100 分の 1 (約 0.27bp)。
- 建玉: Binance 先物 約 18.7 兆 PEPE (約 6,800 万 USDT)、Bybit 約 3,860 万 USDT、Hyperliquid 約 3.89 兆 PEPE (約 1,420 万ドル)。
- Hyperliquid の kPEPE の板は上位 20 段の合計で買い・売りとも約 121 万ドル (1 回の取得)。この 5 銘柄の中でいちばん厚い。
- Hyperliquid の現物に `PEPE` という名前の銘柄があるが、値段がまったく違う別のトークン (24h の出来高ゼロ)。取り違えない。
- Binance では先物の代金が現物の約 8.4 倍。
- Binance 現物 PEPEUSDT の直近 30 日の平均は 1 日あたり約 4,180 万 USDT。直近 90 日では平日が平均 5,140 万、土日が 3,300 万 USDT で、週末は約 36% 薄い。
- 国内: Coincheck と BitTrade に円建ての組がある。bitFlyer・bitbank・GMO コインには無い (公開 API、2026-12-12 に確認)。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/openInterest` (`symbol=1000PEPEUSDT`)、Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`、OKX `https://www.okx.com/api/v5/market/ticker`・`/public/instruments`、Coinbase Exchange `https://api.exchange.coinbase.com/products/PEPE-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`spotMetaAndAssetCtxs`・`l2Book`、`coin=kPEPE`)

### ほかの場と板の厚み (2026-12-15 追記)

取得は 2026-12-15 02:52〜02:57 UTC (火曜の昼、日本時間)。価格は 1 PEPE 約 0.00000349 ドル。代金はドルにそろえた (ウォンは Upbit の KRW-USDT 1 USDT = 1,350 ウォン、円は ECB の参考レート 1 ドル = 161.87 円、2026-12-14)。

| 場 | 24h の代金 | 建玉 | 中値から ±0.5% の指値 (買い / 売り) | ±1% (買い / 売り) |
|---|---|---|---|---|
| Binance 先物 `1000PEPEUSDT` | 約 1.66 億ドル | 約 6,310 万ドル | 約 78 万 / 112 万ドル | 約 164 万 / 206 万ドル |
| OKX 先物 `PEPE-USDT-SWAP` | 約 9,880 万ドル | 約 2,480 万ドル | 約 107 万 / 83 万 | 約 125 万 / 101 万 |
| Gate 先物 `PEPE_USDT` | 約 4,970 万ドル | (下の注) | 未取得 | 未取得 |
| Bybit 先物 `1000PEPEUSDT` | 約 3,990 万ドル | 約 3,550 万ドル | 約 73 万 / 94 万 | 約 193 万 / 219 万 |
| Binance 現物 `PEPEUSDT` | 約 1,760 万ドル | — | 約 17 万 / 30 万 | 約 32 万 / 41 万 |
| Hyperliquid `kPEPE` | 約 660 万ドル | 約 1,330 万ドル | 約 66 万 / 76 万 | 108 万 / 123 万 以上 (20 段で ±1% に届かない) |
| OKX 現物 | 約 790 万ドル | — | 約 21 万 / 17 万 | 約 32 万 / 21 万 |
| Gate 現物 | 約 520 万ドル | — | 未取得 | 未取得 |
| Bybit 現物 | 約 390 万ドル | — | 約 25 万 / 16 万 | 約 30 万 / 16 万 |
| Coinbase `PEPE-USD` | 約 190 万ドル | — | 約 5.5 万 / 5.6 万 | 約 13 万 / 11 万 |
| Upbit `KRW-PEPE` | 約 185 万ドル | — | 約 11 万 / 10 万 | 約 18 万 / 12 万 |
| Kraken `PEPEUSD` | 約 130 万ドル | — | 約 18 万 / 8 万 | 約 33 万 / 11 万 |
| Bithumb `KRW-PEPE` | 約 97 万ドル | — | 未取得 | 未取得 |
| Coincheck `pepe_jpy` | 約 6.8 万円 (約 420 ドル) | — | 気配の幅 約 2.5% | — |
| BitTrade `pepejpy` | 約 0.1 万円 | — | 気配の幅 約 0.4% | — |

- **先物が 9 割。** 上の先物 4 場 (Hyperliquid を除く) で約 3.5 億ドル、現物 (上の全部) は約 4,100 万ドル。12-12 と比べると Binance 先物の代金は 1.85 億 → 1.66 億ドル、建玉は 6,800 万 → 6,310 万ドル、Hyperliquid の建玉は 1,420 万 → 1,330 万ドル、Bybit は 3,860 万 → 3,550 万ドルで、どれも 1 割ほど減った。
- **±0.1% の中はほぼ空。** Binance 現物と Coinbase は 1 刻みが約 29bp なので、中値から ±0.1% の中に指値が 1 つも無い。Binance 先物でも ±0.1% の中は買い約 5 万 / 売り約 11 万ドル。Kraken と OKX の現物は刻みが細かく、気配の幅は約 3bp と約 1bp。
- **韓国と国内。** Upbit・Bithumb の値段は Binance 現物より約 0.24% 安かった (USDT 建てに直して比べた値)。Upbit・Bithumb とも注意・警告の印は付いていない (下)。国内は Coincheck と BitTrade に円の板があるが、1 日の代金は数万円以下で、気配の幅は Coincheck で約 2.5%。
- Gate 先物の建玉は API の値 (枚数 × 倍率 × 値段) が Binance より大きく出た。ほかの場と同じ数え方かを確かめていないので、表に載せない (**未確認**)。
- 刻みと上限: Bybit 先物は価格 0.000001 / 数量 100 (= 10 万 PEPE) / 最大 75 倍、OKX 先物は 1 枚 = 1,000 万 PEPE・最小 0.1 枚・最大 50 倍、Hyperliquid は最大 10 倍 (12-12 と同じ)。
- 出典 (公開 API): Binance `/api/v3/depth`・`/fapi/v1/depth`・`/fapi/v1/openInterest`・`/fapi/v1/premiumIndex`、OKX `/api/v5/market/books`・`/public/open-interest`・`/public/instruments`、Bybit `/v5/market/orderbook`・`/tickers`、Hyperliquid `l2Book`・`metaAndAssetCtxs`、Coinbase `/products/PEPE-USD/book?level=2`、Kraken `/0/public/Ticker`・`/Depth`、Gate `/api/v4/spot/tickers`・`/futures/usdt/tickers`・`/contracts`、Upbit `/v1/ticker`・`/v1/orderbook`、Bithumb `/v1/ticker`、Coincheck `/api/ticker`、BitTrade `/market/detail/merged`、為替 `https://api.frankfurter.app/latest`

### 上場廃止・監視の印 (2026-12-15 追記)

- **Binance:** 銘柄のタグは `Meme` と `innovation-zone` (Binance の銘柄一覧の公開 API `get-products`)。監視タグ (Monitoring Tag) は付いていない。`innovation-zone` という文字列が今どういう意味かは確かめていない (**未確認**。Binance は 2023 年に Innovation Zone を Seed タグに置き換えたと報じられている)。PEPE の Seed タグは 2025-07-21 に外れた ([Binance のお知らせ](https://www.binance.com/en/support/articles/5d96278f80374c02aebbd3d488315661)、検索結果の要約で確認)。
- **Upbit:** `KRW-PEPE`・`USDT-PEPE` とも、注意 (caution) の 5 項目 (値動き・出来高の急増・入金の急増・海外との値差・少数口座への集中) はすべて付いていない (`/v1/market/all?isDetails=true`)。**Bithumb** も警告なし (`NONE`)。
- **廃止のお知らせ:** Binance (廃止の分類の直近 50 件)・Bybit (直近 100 件)・OKX (1 ページ目) の題に PEPE は出てこない。見た範囲は 2026-06-09 以降の計 170 件。
- Gate の先物の `in_delisting` は `false`。

## 値動きの癖 (実測)

Binance 現物 PEPEUSDT の日足終値 (UTC 0 時区切り、2025-12-11〜2026-12-11) から計算。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 106% | 5 日 | 0.59 | 0.75 |
| 直近 90 日 | 約 106% | 21 日 | 0.56 | 1.02 |
| 直近 365 日 | 約 97% | 71 日 (10% 超は 21 日) | 0.63 | 1.30 |

- 直近 30 日は 2026-12 初めの急落 (BTC が 12-03 に -10.3%、12-04 に -13.9%) を含む。PEPE は 12-04 に -15.7%。
- 直近 365 日の高値は 0.00000726 USDT (2026-01-04)、安値は 0.00000223 USDT (2026-07-01)。期間の始めから終わりで -22.0%、終値での最大の下げは -67.5%。最高値は 2024-12-09 の約 0.000028 ドル (CoinGecko、二次情報) で、今はその約 8 分の 1。
- **ミームとしての動き方。** BTC とは 0.6 前後の相関だが、ほかのミームとはもっと強く連動する (DOGE との相関 0.83、[[銘柄の特徴の比較]])。ベータは 1.3 で、上げも下げも BTC より大きい。
- 大きく動いた日: 2026-08-21 +28.3% (BTC +7.3%)、2026-02-14 +27.8% (BTC +1.4%)、2026-01-02 +22.2% (BTC +1.3%)、2026-02-05 -18.3% (BTC -14.0%)、2026-11-11 -16.0% (BTC +0.3%)。BTC が動かない日に 15% 以上動く日がある。11-11 は 11 月初めの上げのあとの反落と報じられたが、はっきりした理由は未確認。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 4.0%、土日 3.7%。週末も値動きがあまり落ちない。

### 取り直しと、上場からの長い目の値動き (2026-12-15 追記)

Binance 現物 PEPEUSDT の日足 (最初の足は 2023-05-05、終わりは 2026-12-14)。BTC は同じ場の BTCUSDT。計算のやり方は上と同じ。「日中」は前日の終値から見たその日の安値・高値。

| 期間 | ボラ (年率) | BTC との相関 | ベータ | BTC が上げた日だけのベータ | BTC が下げた日だけのベータ | 期間の騰落 (BTC) |
|---|---|---|---|---|---|---|
| 直近 30 日 | 約 97% | 0.57 | 0.68 | 1.48 | 0.77 | −10.0% (−28.7%) |
| 直近 90 日 | 約 106% | 0.56 | 1.01 | 1.49 | 0.82 | +3.6% (−39.5%) |
| 直近 365 日 | 約 97% | 0.63 | 1.29 | 1.50 | 0.87 | −16.1% (−48.1%) |

- **上げに強く、下げは BTC 並み。** 上で「上げも下げも BTC より大きい」と書いたが (12-12)、BTC の向きで分けると、BTC が上げた日のベータは約 1.5、下げた日は 0.8〜0.9 だった。直近 90 日は BTC が約 4 割下げたのに、PEPE は +3.6%。
  - これは日々の終値だけで見た形で、急落の日の中の下ひげは大きい (下の 2025-10-10)。
- 直近 365 日のほかの銘柄との相関: DOGE 0.83、SOL 0.66、ETH 0.65。直近 30 日は DOGE 0.73、SOL 0.69。
- 日中の値幅 (高値 ÷ 安値 − 1) の平均は、直近 365 日で 8.1%、直近 90 日で 9.9%。
- **上場からの高値は 0.00002836 USDT (2024-12-09 の日中)。** 終値の高値 (同じ日の 0.00002649) から今は −86.8%。
- 年ごとの騰落率: 2023 年 (05-05 の終値から) −65% (05-05 の始値からなら −34%。上場の日に約 +89% 上げたため。2026-12-15 検証で追記)、2024 年 +1,435%、2025 年 −80%、2026 年 (12-14 まで) −13%。
- 上場からの大きく動いた日 (終値どうし、かっこ内は BTC):

| 日付 (UTC) | PEPE | BTC | メモ |
|---|---|---|---|
| 2024-02-27 | +47.5% (日中の高値 +64.1%) | +4.7% | 理由は確かめていない |
| 2024-11-13 | +47.3% | +2.8% | 理由は確かめていない |
| 2024-03-01 | +45.6% | +2.1% | 理由は確かめていない |
| 2023-05-08 | −30.5% (日中の安値 −44.8%) | −2.7% | 上場の週。05-06 −29.5%、05-11 −27.5% も同じ週 |
| 2025-10-10 | −27.5% (**日中の安値 −69.8%**) | −7.3% | 市場全体の急落 |
| 2026-02-05 | −18.3% | −14.0% | 市場全体の下げ |

- 大きく上げた日はどれも BTC があまり動いていない日。理由は調べていない (**未確認**)。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (Hyperliquid は 1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (Hyperliquid `kPEPE` は 2026-09-13 11:00〜2026-12-12 10:00 UTC の 2,160 回、Binance `1000PEPEUSDT` は 2026-09-13 16:00〜2026-12-12 08:00 UTC の 270 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | 0.00021% | 約 1.9% | 28% |
| | 直近 30 日 | -0.00187% | 約 -16.4% | 60% |
| | 直近 7 日 | -0.00426% | 約 -37.3% | 83% |
| Binance 先物 (8 時間ごと) | 直近 90 日 | -0.00664% | 約 -7.3% | 45% |
| | 直近 30 日 | -0.02386% | 約 -26.1% | 78% |
| | 直近 7 日 | -0.03907% | 約 -42.8% | 86% |

- Binance は 90 日の最小が -0.216%/回、最大が +0.069%/回と振れが大きい。上下限は 1 回あたり ±2% (`fundingInfo`)。
- Hyperliquid は全体の 56% の時間が、ちょうど 0.00125%/時 (金利分だけ)。
- Bybit 先物 (`1000PEPEUSDT`、8 時間ごと) は直近 90 日の平均が年率約 1.6%、直近 30 日が約 -3.5%。Binance よりずっと浅い。
- 12 月初めの急落のあと、売りが払う側に大きく傾いている。いつまで続くかは分からない。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`、Bybit `GET https://api.bybit.com/v5/market/funding/history`

### 4 つの場の比較 (2026-12-15 追記)

実測は 2026-09-16〜2026-12-15 02:5x UTC の 90 日。年率は「期間の率の合計 ÷ 日数 × 365」(上の表の「平均 × 1 年の回数」とほぼ同じ)。かっこ内はマイナスだった回の割合。

| 場 (間隔) | 直近 90 日 | 直近 30 日 | 直近 7 日 | 1 回の上下限 |
|---|---|---|---|---|
| Binance `1000PEPEUSDT` (8 時間) | −7.8% (46%) | −26.8% (77%) | −18.6% (71%) | ±2% |
| OKX `PEPE-USDT-SWAP` (8 時間) | −3.8% (42%) | −19.8% (82%) | −11.2% (76%) | ±1% |
| Bybit `1000PEPEUSDT` (8 時間) | +1.2% (36%) | −4.5% (58%) | −5.9% (62%) | ±0.43% |
| Hyperliquid `kPEPE` (1 時間) | +1.2% (29%) | −17.3% (62%) | −14.9% (68%) | (金利と上限は [[Hyperliquid]]) |

- **場どうしの差が大きい。** 直近 30 日で Binance と Bybit の差は年率で約 22 ポイント。Binance の 90 日の最小は 1 回 −0.216%、Bybit は −0.047%、OKX は −0.134%。
- 12-12 からの変化: Binance の直近 7 日は −42.8% → −18.6%、Hyperliquid は −37.3% → −14.9% と浅くなった。直近 30 日は大きく変わらない。
- 取得した瞬間の次の回の率 (Hyperliquid の `predictedFundings`): Binance −0.0135%/8 時間、Bybit +0.0053%/8 時間、Hyperliquid −0.0075%/時。同じ瞬間でも Bybit だけプラス。
- 出典: 上に加えて OKX `GET https://www.okx.com/api/v5/public/funding-rate-history`・`/public/funding-rate`、Bybit `/v5/market/instruments-info` (上下限)、Hyperliquid `predictedFundings`

## bot で扱うときの注意

- **単位をそろえる。** `PEPEUSDT` (1 枚) と `1000PEPEUSDT` / `kPEPE` (1,000 枚) と OKX の先物 (1 枚 = 1,000 万 PEPE) を混ぜると、数量も値段も 1,000 倍・1,000 万倍ずれる。現物と先物の値段を比べるときは必ず換算する。
- **名前の取り違え。** Hyperliquid の perp は `PEPE` ではなく `kPEPE`。Hyperliquid の現物の `PEPE` は別物。
- **現物の刻みが粗い。** Binance 現物は 1 刻みで約 27bp。細かく指値を置くなら先物の方が刻みが細かい。
- **funding が大きく振れる。** 直近は Binance で年率 -40% 前後 (12-12 時点の直近 7 日。12-15 の直近 30 日は約 −27%、直近 7 日は約 −19%)。売りで持ち続けると費用が大きい。場によって深さが違う (Bybit は浅い)。
- **最小注文。** Binance 現物は 1 USDT、Binance 先物・Bybit は 5 USDT、Hyperliquid は 10 ドル以上 ([[BTC]] 参照)。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 6) 桁まで。今の値段 (1 kPEPE 約 0.0036 ドル) では 0.000001 ドル刻み (約 2.75bp)。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)

### 2026-12-15 追記

- **板は ±0.5% まで見ないと厚くない。** 中値から ±0.1% の中は Binance 先物でも片側 5〜11 万ドル。±0.5% まで広げると Binance・OKX・Bybit の先物でそれぞれ片側 70〜110 万ドル。Hyperliquid は API が返す 20 段で ±1% に届かない。
- **funding は場で 20 ポイント以上違う。** 売りで持つなら Bybit が浅く、Binance・OKX が深い (直近 30 日)。上下限も Binance ±2% と Bybit ±0.43% で大きく違う。
- **上げと下げで動き方が違う。** BTC が上げた日のベータは約 1.5、下げた日は 0.8〜0.9 (日々の終値)。BTC の値動きの大きさから決めた PEPE のヘッジの量は、上げの日には足りず、下げの日には多すぎる形になりうる。
- **下ひげ。** 2025-10-10 は終値 −27.5% に対し、日中は −69.8% まで付いた。
- **国内の板は小さい。** Coincheck と BitTrade は 1 日数万円以下で、気配の幅も広い。
- **単位の違い (上) は変わっていない。** Bybit 先物の数量の刻みは 100 (= 1,000 PEPE × 100 = 10 万 PEPE)。

## 出典

一次情報 (すべて 2026-12-12 に確認):

- https://www.pepe.vip/
- https://etherscan.io/token/tokenholderchart/0x6982508145454Ce325dDbE47a25d4ec3d2311933 (保有者の一覧。口座の名前は Etherscan の付けたもの)
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size

二次情報 (2026-12-12 に確認):

- https://cryptobriefing.com/justin-sun-top-pepe-holder-51-million/ (個人の大口)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (流通量・時価総額・最高値)

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages6.py`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (PEPEUSDT と BTCUSDT の日足 366 本、出来事の日の日足)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物 (`1000PEPEUSDT`): `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/openInterest`、`/fundingRate`、`/fundingInfo`
- Hyperliquid (`kPEPE`): `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`spotMetaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Bybit: `https://api.bybit.com/v5/market/tickers`、`/instruments-info`、`/funding/history`
- OKX: `https://www.okx.com/api/v5/market/ticker`、`/public/instruments`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/PEPE-USD`、`/stats`、`/ticker`
- Ethereum の公開 RPC `https://ethereum-rpc.publicnode.com` (PEPE の `totalSupply` と `0x…dEaD` の残高)
- 国内 5 社の銘柄一覧 (bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade の公開 API)

### 2026-12-15 の追記の出典

二次情報 (2026-12-15 に確認、検索結果の要約で確認し本文は読んでいない):

- https://www.binance.com/en/support/articles/5d96278f80374c02aebbd3d488315661 (PEPE などの Seed タグを 2025-07-21 に外す)
- https://www.binance.com/en/academy/glossary/seed-tag (Seed タグの意味)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (時価総額・順位)

実測に使った公開 API (読み取りだけ、認証なし、2026-12-15 02:52〜02:57 UTC。スクリプトは `scripts/coin_pages_2026_12_15.py`):

- Binance: 現物の日足 (2023-05-05 から全部)・`/api/v3/depth`、先物 `/fapi/v1/ticker/24hr`・`/depth`・`/openInterest`・`/premiumIndex`・`/fundingRate`・`/fundingInfo`・`/exchangeInfo`、銘柄のタグ `https://www.binance.com/bapi/asset/v2/public/asset-service/product/get-products`、廃止のお知らせ `https://www.binance.com/bapi/composite/v1/public/cms/article/list/query` (`catalogId=161`)
- OKX `https://www.okx.com/api/v5/market/ticker`・`/market/books`・`/public/open-interest`・`/public/instruments`・`/public/funding-rate-history`・`/public/funding-rate`・`/support/announcements`
- Bybit `https://api.bybit.com/v5/market/tickers`・`/orderbook`・`/instruments-info`・`/funding/history`・`/v5/announcements/index`
- Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`、`predictedFundings`)
- Coinbase `https://api.exchange.coinbase.com/products/PEPE-USD/stats`・`/book?level=2`、Kraken `https://api.kraken.com/0/public/Ticker`・`/Depth`、Gate `https://api.gateio.ws/api/v4/spot/tickers`・`/futures/usdt/tickers`・`/futures/usdt/contracts/PEPE_USDT`
- Upbit `https://api.upbit.com/v1/ticker`・`/v1/orderbook`・`/v1/market/all?isDetails=true`、Bithumb `https://api.bithumb.com/v1/ticker`・`/v1/market/all?isDetails=true`
- 国内: Coincheck `https://coincheck.com/api/ticker?pair=pepe_jpy`、BitTrade `https://api-cloud.bittrade.co.jp/market/detail/merged?symbol=pepejpy`。為替 `https://api.frankfurter.app/latest`
- Ethereum の公開 RPC `https://ethereum-rpc.publicnode.com` (`totalSupply`、`0x…dEaD` の残高)、Ethplorer `https://api.ethplorer.io/getTopTokenHolders/0x6982508145454Ce325dDbE47a25d4ec3d2311933` (Ethplorer が公開している共用の `apiKey=freekey` で読める。個人の鍵ではない)

## 検証

2026-12-15: 別の目で確認。書いた担当とは別のスクリプト (`scripts/coin_verify_2026_12_15.py`、2026-12-15 10:39 UTC ごろ取得) と公開 API で取り直した。
- 合っていた: 単位と名前 (Binance・Bybit 先物 `1000PEPEUSDT`、Hyperliquid `kPEPE`・最大 10 倍・数量の小数 0 桁)。Binance 先物は 8 時間ごと・上下限 ±2% (`fundingInfo`)。Ethereum 上の `totalSupply` 約 420.69 兆・`0x…dEaD` に約 6.92 兆。CoinGecko の時価総額 約 14.6 億ドル。上場からの高値 0.00002836 USDT (2024-12-09)。直近 365 日 (〜2026-12-11) の高値・安値・期間の騰落 −22.0%・5% 超 71 日・10% 超 21 日、大きく動いた日 (2026-08-21・02-14・11-11、2024-02-27、2025-10-10 の日中 −69.8%)。年ごとの騰落 2024 年 +1,435%・2025 年 −80%。BTC との相関 0.63・ベータ 1.29 (直近 365 日)。funding は Hyperliquid の 30 日 年率 −17.4%・マイナス 62%、Binance の 90 日 −7.9%・46% で、12-15 追記の表と時点差の範囲で合う。
- 直した: 2023 年の騰落率 −65% は 05-05 の終値から数えた値と注記 (始値からだと −34%)。「bot で扱うときの注意」の「直近は年率 −40% 前後」に、12-12 の直近 7 日の値であることと 12-15 の値を添えた。
- 未確認のまま: 大口の持ち主 (Etherscan・Ethplorer の名前と報道)、上場廃止・監視の印 (取り直していない)、板の厚みと 24h の代金 (1 回の取得)、大きく上げた日の理由。
