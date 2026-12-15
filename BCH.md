# BCH (Bitcoin Cash)

確認日: 2026-12-12 (実測値はすべて 2026-12-12 10:09〜10:16 UTC ごろに取得。日本時間では 2026-12-12 19:09〜19:16)

## ひとことで

- 2017 年に BTC から分かれたチェーンの通貨。仕組み (PoW、上限 2,100 万、約 21 万ブロックごとの半減) は BTC と同じで、ブロックを大きくして決済に向けた。次の半減期は 2028-04 ごろ。
- 値動きは BTC についていく (日足の相関 0.59〜0.83、ベータ 1.0 前後) が、BTC より荒い (365 日のボラ 年率約 78%)。BTC と関係なく 1 日 +29% 上げた日もある。直近 365 日で -67%。
- 採掘の計算力 (ハッシュレート) は BTC の約 0.46% しかない。米国の現物 ETF はまだ無い (Grayscale の信託は店頭のまま)。国内では 4 社に円の板がある。

## 何のための通貨か

- **決済向けの PoW のチェーン。** 2017-08-01 に BTC から分かれ、ブロックの大きさの上限を 8MB に上げた。その後も更新を重ね、2020-11-15 からは難易度の調整に ASERT という方式を使う (計算力が急に出入りしても、ブロックの間隔が崩れにくくする仕組み)。[Bitcoin Cash Node: BCH upgrades](https://docs.bitcoincashnode.org/doc/bch-upgrades/)
- **2026-05-15 の更新 (Layla)。** P2S (Pay to Script)、回数を区切ったループ、関数、ビット演算の 4 つを足した。2026-05-15 12:00 UTC (直近 11 ブロックの中央の時刻で判定) から有効。スクリプトでできることを広げる更新。[Bitcoin Cash Node: 2026-05-15 Network Upgrade Specification](https://upgradespecs.bitcoincashnode.org/2026-05-15-upgrade/)。この日の BCH は -1.9% (BTC -2.4%) で、値段への影響は見えない。
- **半減期。** 次は高さ 1,050,000。2026-12-12 09:49 UTC の高さは 981,389 で、残り 68,611 ブロック。10 分ごとなら 2028-04-01 ごろ (Blockchair の公開 API から計算)。今の 1 ブロックの報酬は 3.125 BCH (21 万ブロックごとに半分なので、4 回目の半減のあと)。BTC の次の半減期も 2028-04 ごろで、ほぼ同じ時期 ([[BTC]])。
- **流通量** は約 2,013 万 BCH、上限 2,100 万 (CoinGecko、二次情報、2026-12-12)。

**計算力の少なさ** (Blockchair `https://api.blockchair.com/{bitcoin-cash,bitcoin}/stats`、2026-12-12 10:13 UTC、24 時間の推定値):

| | BCH | BTC |
|---|---|---|
| ハッシュレート | 約 3.8 EH/s | 約 831 EH/s |
| 24 時間のブロック数 | 137 | 124 |
| 24 時間の取引数 | 約 2.1 万 | 約 47.3 万 |

- **BCH の計算力は BTC の約 0.46%。** 同じ形の採掘機 (SHA-256) で掘れるので、BTC の採掘者のごく一部が BCH に向かうだけで、BCH の計算力の過半を握れる。過半を握ると、自分の送金を取り消すような書き換え (51% 攻撃) がしやすくなる (仕組みからの推測。BCH で実際に起きたかはこのページでは調べていない)。
- 取引所が BCH の入金に何ブロックの承認を求めるかは、取引所ごとに違う (未確認)。BTC より多くの承認を求められることがある (推測)。

**ETF・ファンド**

- **Grayscale Bitcoin Cash Trust (BCHG) は ETF になっていない。** 2026-09-11 に、名前を「Grayscale Bitcoin Cash Trust ETF」に変えて NYSE Arca に上場するための登録書類の修正 (S-3/A) を SEC に出した。2026-11-10 に出した四半期報告 (10-Q、2026-09-30 時点) では、株は 2020-07-20 から店頭市場 (OTCQX) で BCHG として売買されている、とある。純資産は約 1.16 億ドル、発行済み 4,712 万株、1 株の純資産 2.46 ドル。[SEC: 提出書類の一覧](https://data.sec.gov/submissions/CIK0001732409.json)、[10-Q (2026-09-30)](https://www.sec.gov/Archives/edgar/data/1732409/000173240926000005/bchg-20260930.htm)
- SEC のデータでは、2026-12-12 時点でも上場先は「OTC」のまま。10-Q のあとに出た書類は無い (`https://data.sec.gov/submissions/CIK0001732409.json`)。
- 報道では、上場は NYSE Arca の一般上場基準 (Rule 8.201-E) の承認しだいで、SEC の判断の時期は示されていない (二次情報、KuCoin の速報など、検索結果の要約で確認)。
- 書類を出した 2026-09-11 の BCH は +2.0% (BTC +0.9%)。2026-09-22 の +29.1% (BTC -0.5%) は理由が未確認。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 先物 BCHUSDT | 約 27.4 万 BCH (約 5,115 万 USDT) | 0.01 USDT (約 0.54bp) | 価格 0.01 / 数量 0.001 / **最小約定代金 20 USDT** |
| OKX 先物 BCH-USDT-SWAP | 約 17.0 万 BCH (約 3,150 万 USDT) | 0.01 USDT | 未取得 |
| Bybit 先物 BCHUSDT | 約 6.0 万 BCH (約 1,119 万 USDT) | 0.01 USDT | 価格 0.01 / 数量 0.01 / 最小約定代金 5 USDT |
| Binance 現物 BCHUSDT | 約 2.2 万 BCH (約 413 万 USDT) | 0.1 USDT (約 5.4bp) | 価格 0.1 / 数量 0.001 / 最小約定代金 5 USDT |
| OKX 現物 BCH-USDT | 約 1.1 万 BCH (約 213 万 USDT) | 0.05 USDT | 未取得 |
| Coinbase 現物 BCH-USD | 約 1.0 万 BCH | 0.10 USD (約 5.4bp) | 価格 0.01 / 数量 0.00000001 |
| Hyperliquid BCH perp | 約 7,420 BCH (約 137 万 USD) | 0.01 USD (約 0.54bp) | 価格は有効数字 5 桁・小数 3 桁まで (今の値段では 0.01) / 数量 0.001 BCH / 最大レバレッジ 10 倍 |

- 取得時の価格は約 185 ドル。24 時間は金曜 10 時〜土曜 10 時 (UTC)。
- **Binance 現物は刻みが先物の 10 倍粗い** (0.1 と 0.01)。
- 建玉: Binance 先物 約 19.5 万 BCH (約 3,610 万ドル)、Bybit 約 11.5 万 BCH (約 2,120 万ドル)、Hyperliquid 約 2.0 万 BCH (約 370 万ドル)。
- Hyperliquid の板の上位 20 段の合計は、買い約 6.5 万ドル、売り約 11.8 万ドル (1 回の取得)。
- Binance では先物の代金が現物の約 12 倍。
- Binance 現物 BCHUSDT の直近 30 日の平均は 1 日あたり約 692 万 USDT。直近 90 日では平日が平均 1,393 万、土日が 787 万 USDT で、**週末は約 44% 薄い** (調べた 5 銘柄でいちばん落ちる)。
- 国内: bitbank・GMO コイン・Coincheck・BitTrade の公開 API に円建ての組がある。bitFlyer には無い (2026-12-12 10:16 UTC)。bitbank は BCH を `bcc` と書く。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/openInterest`、Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`、OKX `https://www.okx.com/api/v5/market/ticker`、Coinbase Exchange `https://api.exchange.coinbase.com/products/BCH-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`l2Book`)

## 値動きの癖 (実測)

Binance 現物 BCHUSDT の日足終値 (UTC 0 時区切り、2025-12-11〜2026-12-11、366 本) から計算。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 101% | 5 日 | 0.83 | 0.99 |
| 直近 90 日 | 約 94% | 16 日 | 0.59 | 1.00 |
| 直近 365 日 | 約 78% | 44 日 | 0.65 | 1.07 |

- 直近 30 日は 2026-12 初めの急落 (BTC が 12-03 に -10.3%、12-04 に -13.9%) を含むので、ボラティリティと相関が高く出ている。この 2 日の BCH は -2.9% と -16.7%。
- **BTC から分かれた通貨だが、BTC との連動は大型アルトより弱い。** 365 日の相関 0.65 は ETH (0.90)・BNB (0.84) より低い ([[銘柄の特徴の比較]])。ベータはほぼ 1 で、BTC が動いた分はほぼ同じだけ動き、そのうえに BCH 固有の動きが乗る。
- 直近 365 日の高値は 669.6 USDT (2026-01-05)、安値は 149.3 USDT (2026-12-05)。期間の始めから終わりで -67.1% (BTC は -49%)。
- 大きく動いた日: 2026-08-21 に +29.3% (BTC +7.3%)、2026-09-22 に +29.1% (BTC -0.5%)、2026-02-06 に +15.3% (BTC +12.2%)、2026-12-04 に -16.7% (BTC -13.9%)、2026-06-05 に -14.5% (BTC -4.4%)。BTC がほとんど動かない日に +29% 上げた日がある (理由は未確認)。
- 2025-10-10 の市場全体の急落では、終値で -11.5%、日中の安値は前日比 -16.9% (BTC は -7.3%、-16.2%)。ほかのアルトほど日中に外れなかった。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 3.20%、土日 2.83%。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (Hyperliquid は 1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (Hyperliquid は 2026-09-13 11:00〜2026-12-12 10:00 UTC の 2,160 回、Binance は 2026-09-13 16:00〜2026-12-12 08:00 UTC の 270 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | 0.00034% | 約 3.0% | 30% |
| | 直近 30 日 | -0.00082% | 約 -7.1% | 65% |
| | 直近 7 日 | -0.00142% | 約 -12.4% | 80% |
| Binance 先物 (8 時間ごと) | 直近 90 日 | 0.00047% | 約 0.5% | 44% |
| | 直近 30 日 | -0.00549% | 約 -6.0% | 77% |
| | 直近 7 日 | -0.00576% | 約 -6.3% | 86% |

- **直近 30 日は売りが払う側。** 90 日で見ても買い・売りの払いはほぼ半々で、平均は年率 0.5〜3%。
- Hyperliquid は全体の 50% の時間が、ちょうど 0.00125%/時 (金利分だけ)。90 日の最大は +0.0093%/時、最小は -0.0063%/時。
- Binance の BCHUSDT の上下限は 1 回あたり ±0.375% (`fundingInfo`)。ほかの 4 銘柄 (±2%) より狭い。90 日の最小は -0.0204%/回。
- Bybit 先物 (8 時間ごと、上下限 ±0.66%) は直近 90 日の平均が年率約 0.9%、マイナスの回が 46%。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`、Bybit `GET https://api.bybit.com/v5/market/funding/history`

## bot で扱うときの注意

- **計算力が小さいチェーン。** BTC の約 0.46%。入金・出金の承認に時間がかかったり、まれにチェーンの書き換えが起きたりする危険は BTC より高い (推測)。現物を送る仕組みを組むなら、取引所ごとの承認数を確かめる。
- **BTC で半分強しか消えない。** 相関 0.6〜0.65 で、BTC と逆に持っても BCH 固有の動きが残る。固有の動きは、ほかのアルトともあまり連動しない ([[銘柄の特徴の比較]] の「BTC の動きを引いた残り」で 0.16)。
- **ETF の判断は予定が無い。** Grayscale の転換は SEC と NYSE Arca の判断待ち。決まれば値段が飛ぶかもしれないが、時期は分からない。
- **週末が薄い。** 現物の代金は土日に約 44% 落ちる。
- **Binance 先物の最小約定代金は 20 USDT。** ほかの多くの銘柄 (5 USDT) と違う。
- **Binance 現物の刻みは 0.1 USDT** (今の値段で約 5.4bp)。先物は 0.01。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 3) 桁まで。100 ドル以上 1,000 ドル未満では 0.01 ドル刻み、100 ドルを下回ると 0.001 ドル刻み。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Bybit は 5 USDT 以上、Binance 先物は 20 USDT 以上。

## 出典

一次情報 (すべて 2026-12-12 に確認):

- https://docs.bitcoincashnode.org/doc/bch-upgrades/
- https://upgradespecs.bitcoincashnode.org/2026-05-15-upgrade/
- https://www.sec.gov/Archives/edgar/data/1732409/000173240926000005/bchg-20260930.htm (BCHG の 10-Q、2026-09-30 時点)
- https://data.sec.gov/submissions/CIK0001732409.json (BCHG の提出書類の一覧と上場先)
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size

二次情報 (2026-12-12 に確認):

- https://www.kucoin.com/news/flash/grayscale-files-to-convert-bitcoin-cash-trust-bchg-into-spot-etf (ETF への転換の申請と NYSE Arca の基準。検索結果の要約で確認)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (流通量)

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages7.py`、建玉は `--addon`。2026-09-11 と 09-22 の騰落率は同じ API から 10:20 UTC ごろに取得し、あとから `EVENTS` に足した):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (BCHUSDT と BTCUSDT の日足 366 本、出来事の日の日足)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/fundingRate`、`/fundingInfo`、`/openInterest`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Bybit: `https://api.bybit.com/v5/market/tickers`、`/instruments-info`、`/funding/history`
- OKX: `https://www.okx.com/api/v5/market/ticker`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/BCH-USD`、`/stats`、`/ticker`
- Blockchair: `https://api.blockchair.com/bitcoin-cash/stats`、`https://api.blockchair.com/bitcoin/stats` (ブロック高・ハッシュレート・ブロック数)
- 国内: bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade の銘柄一覧

## 検証

2026-12-15: 別の目で確認。Binance 現物の日足 (2025-12-11〜2026-12-11) から 30/90/365 日のボラ・相関・ベータ・5% 超の日数、365 日の高値 669.6 (2026-01-05)・安値 149.3 (2026-12-05)・期間の騰落率 -67.1%、大きく動いた日・2026-05-15・09-11・2025-10-10 の騰落率を計算し直し、すべて合った。SEC の提出書類の一覧で、2026-09-11 の S-3/A、2026-11-10 の 10-Q、上場先が OTC のままであることを確認。半減期の高さ 1,050,000 と報酬 3.125 BCH は、2026-12-15 の高さ 981,798 (Blockchair) から計算しても 2028-04 ごろで合う。ハッシュレートの比は 2026-12-15 の Blockchair の 24 時間の推定では約 3.2 EH/s 対 約 999 EH/s で約 0.32% (ページの 0.46% は 12-12 の値。24 時間の推定は日ごとに振れるので、0.3〜0.5% 程度と読むのがよい)。直したところは無い。10-Q の純資産・株数、Layla の更新の中身は開き直していない (未確認のまま)。スクリプトは `scripts/coin_verify_2026_12_15.py`。
