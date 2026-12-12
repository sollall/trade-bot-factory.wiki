# BNB

確認日: 2026-12-12 (実測値はすべて 2026-12-12 01:30〜01:40 UTC ごろに取得。日本時間では 2026-12-12 10:30〜10:40)

## ひとことで

- Binance (取引所) と BNB Chain (チェーン) の両方で使う通貨。Binance では手数料の割引や新規トークンの配布の条件に、BNB Chain ではガス代に使う。
- 値動きは BTC にほぼついていく (日足の相関 0.84〜0.91、ベータ 0.84〜0.90)。ボラティリティは直近 365 日で年率約 49% と、アルトの中ではおとなしい。
- Binance そのものの出来事 (規制、事故) で BTC より大きく下げた日がある。四半期ごとに発行量の 1% 強が焼かれて (バーン) 減っていく。

## 何のための通貨か

- **取引所での用途。** Binance の公式ページは、現物・信用の手数料が最大 25% 引き、先物が最大 10% 引き、Launchpool (新しいトークンの配布)、HODLer Airdrops (BNB を Simple Earn に預けた人への配布)、Megadrop、VIP の階級の条件を挙げている。[Binance: BNB](https://www.binance.com/en/bnb)。料率の表は [[Binance]] と [[手数料の比較]]。
- **チェーンのガス代。** BNB Smart Chain (BSC) の取引手数料は BNB で払う。BNB を預けて検証役 (バリデーター) になるか、委任して報酬を受け取れる。ブロックの間隔は約 0.45 秒 (Lorentz・Maxwell・Fermi の更新で 3 秒から短くなった)。[BNB Chain Docs: BSC Overview](https://docs.bnbchain.org/bnb-smart-chain/overview/)
- **定期バーン (Auto-Burn)。** 四半期ごとに、BNB の価格とその四半期に BSC で作られたブロック数から焼く量を決める。発行量を 1 億 BNB まで減らすのが目標。価格が安いほど焼く枚数は増える式で、ブロックが速くなったぶん式の係数は調整済み。[BNB Chain: 37th BNB Burn](https://www.bnbchain.org/en/blog/37th-bnb-burn)
- **ガス代のバーン (BEP-95)。** 各ブロックのガス代の一部もその場で焼く。割合はバリデーターの投票で決まる (同じ公式記事)。累計の枚数は未確認。

直近のバーンの実績:

| 回 | 発表日 | 焼いた量 | 当時の金額 | 残りの発行量 | 出どころ |
|---|---|---|---|---|---|
| 37 回 | 2026-10-19 | 1,646,196.44 BNB | 約 11.97 億ドル | 131,512,085 BNB (10:05 UTC) | [公式](https://www.bnbchain.org/en/blog/37th-bnb-burn) |
| 36 回 | 2026-07-15 | 1,615,827.795 BNB | 約 9.32 億ドル | 133,166,127.91 BNB (10:35 UTC) | [公式](https://www.bnbchain.org/en/blog/36th-bnb-burn) |
| 35 回 | 2026-04-15 | 1,569,307.34 BNB | 約 10.2 億ドル | 134,786,916.53 BNB (11:55 UTC) | [公式](https://www.bnbchain.org/en/blog/35th-bnb-burn) |
| 34 回 | 2026-01-15 | 1,371,803.77 BNB (うち 100.1 BNB は Pioneer Burn) | 約 12.77 億ドル | 136,361,374.34 BNB (時刻の記載なし) | [公式](https://www.bnbchain.org/en/blog/34th-bnb-burn) |

- 1 回あたり発行量の約 1.2% が減っている (37 回: 164.6 万 ÷ 1.315 億)。次の 38 回は、これまでの間隔 (1・4・7・10 月の中旬) なら 2027-01 中旬になるはず (推測)。2026-12-12 時点で公式の告知は無く、日付は未確認。
- 流通量は約 1.315 億 BNB、時価総額は約 589 億ドル (CoinGecko、2026-12-12。二次情報)。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 先物 BNBUSDT | 約 45.6 万 BNB (約 2.01 億 USDT) | 0.01 USDT (約 0.2bp) | 価格 0.01 / 数量 0.01 / 最小約定代金 5 USDT |
| Binance 現物 BNBUSDT | 約 13.8 万 BNB (約 6,090 万 USDT) | 0.01 USDT | 価格 0.01 / 数量 0.001 / 最小約定代金 5 USDT |
| Bybit 先物 BNBUSDT | 約 4.5 万 BNB (約 1,990 万 USDT) | 0.01 USDT | 価格 0.01 / 数量 0.01 / 最小約定代金 5 USDT |
| Hyperliquid BNB perp | 約 6,760 BNB (約 298 万 USD) | 0.01 USD (約 0.22bp) | 価格は有効数字 5 桁・小数 3 桁まで (今の値段では 0.01) / 数量 0.001 BNB / 最大レバレッジ 10 倍 |
| OKX 現物 BNB-USDT | 約 9,300 BNB (約 411 万 USDT) | 0.01 USDT | 未取得 |
| Coinbase 現物 BNB-USD | 約 3,320 BNB | 0.19 USD (約 4bp) | 価格 0.01 / 数量 0.00001 |

- 取得時の価格は約 449 ドル。
- **売買は Binance に集まっている。** Binance 先物の代金は Bybit 先物の約 10 倍、Hyperliquid の約 67 倍。BTC や ETH と比べて、ほかの場がずっと薄い。
- Hyperliquid の BNB perp の建玉は約 40,350 BNB (約 1,810 万ドル)。板の上位 20 段の合計は買い約 13 万ドル、売り約 17 万ドル (1 回の取得)。
- Binance では先物の代金が現物の約 3.3 倍。
- Binance 現物 BNBUSDT の直近 30 日の平均は 1 日あたり約 9,470 万 USDT。直近 90 日では平日が平均 1.02 億、土日が 7,540 万 USDT で、週末は約 26% 薄い。
- 国内では bitbank・GMO コイン・BitTrade に円建ての板がある (各社の公開 API、2026-12-12 に確認。[[銘柄の特徴の比較]] の表 2)。販売所だけの扱いは見ていない。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`、Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`、OKX `https://www.okx.com/api/v5/market/ticker`、Coinbase Exchange `https://api.exchange.coinbase.com/products/BNB-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`l2Book`)

## 値動きの癖 (実測)

Binance 現物 BNBUSDT の日足終値 (UTC 0 時区切り、2025-12-11〜2026-12-11) から計算。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 87% | 5 日 | 0.91 | 0.90 |
| 直近 90 日 | 約 59% | 6 日 | 0.88 | 0.87 |
| 直近 365 日 | 約 49% | 17 日 | 0.84 | 0.84 |

- 直近 30 日は 2026-12 初めの急落 (BTC が 12-03 に -10.3%、12-04 に -13.9%) を含むので、ボラティリティが高く出ている。
- 直近 365 日の高値は 959.52 USDT (2026-01-17)、安値は 398.65 USDT (2026-12-04)。期間の始めから終わりで -49.7%。
- 大きく動いた日: 2026-12-04 に -17.1% (BTC -13.9%)、2026-02-05 に -12.8% (BTC -14.0%)、2026-05-30 に +11.8% (BTC +0.6%。理由は未確認)。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 1.96%、土日 1.51%。

**Binance の出来事が効いた日** (Binance 現物の日足、終値どうしの騰落率):

| 日 (UTC) | 出来事 | BNB | BTC |
|---|---|---|---|
| 2023-06-05 | 米国の証券取引委員会 (SEC) が Binance と創業者を提訴 ([SEC](https://www.sec.gov/enforcement-litigation/litigation-releases/lr-26316)) | -9.2% | -5.1% |
| 2023-11-21 | 米国の司法省との和解。Binance が有罪を認めて 40 億ドル超を払い、創業者が CEO を辞任 ([司法省](https://www.justice.gov/archives/opa/pr/binance-and-ceo-plead-guilty-federal-charges-4b-resolution)) | -10.9% | -4.6% |
| 2025-05-29 | SEC が訴えを取り下げ (同じ SEC の発表) | -1.7% | -2.0% |
| 2025-10-10 | 市場全体の急落。Binance 上で一部の銘柄の値が大きく外れた ([[Binance]]) | -12.2% (日中の安値は前日比 -31.5%) | -7.3% |
| 2026-10-29 | Binance のホットウォレットからの不正出金 ([[Binance]]) | -8.1% | -4.1% |

- 悪い知らせの日は BTC の約 2 倍下げている。良い知らせ (2025-05 の取り下げ) では動かなかった。5 例だけなので、傾向と言えるほどではない。
- 司法省の発表は本文を取得できず、検索結果の要約で確かめた。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (Hyperliquid は 1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (Hyperliquid は 2026-09-13 02:00〜2026-12-12 01:00 UTC の 2,160 回、Binance は 2026-09-13 08:00〜2026-12-12 00:00 UTC の 270 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | 0.00065% | 約 5.7% | 19% |
| | 直近 30 日 | 0.00029% | 約 2.6% | 31% |
| | 直近 7 日 | -0.00002% | 約 -0.2% | 48% |
| Binance 先物 (8 時間ごと) | 直近 90 日 | 0.00244% | 約 2.7% | 0% |
| | 直近 30 日 | 0.00091% | 約 1.0% | 0% |
| | 直近 7 日 | 0.00057% | 約 0.6% | 0% |

- Hyperliquid は全体の 51% の時間が、ちょうど 0.00125%/時 (金利分だけ。年率約 11%)。90 日の最大は +0.0057%/時、最小は -0.0211%/時。
- **Binance の BNBUSDT は 90 日のあいだ一度もマイナスになっていない** (最小が 0.00000%、最大は 0.0185%/回)。標準の 0.01%/回より低い回が多く、平均は年率 3% 弱。上下限は 1 回あたり ±0.375% (`fundingInfo`)。ゼロで止まる理由は未確認。
- Bybit 先物 (8 時間ごと) は直近 90 日の平均が 0.00113%/回 (年率約 1.2%)、マイナスの回が 38%。場によって符号の出方が違う。
- 買い持ちの費用は BTC やほかのアルトより安い。直近 7 日はどの場もほぼゼロ。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`、Bybit `GET https://api.bybit.com/v5/market/funding/history`

## bot で扱うときの注意

- **Binance の通貨。** Binance の規制・事故の知らせは、BNB の値段と Binance での売買のしやすさに同時に効く (上の表)。Binance で BNB を手数料の支払いや担保に使っていると、偏りが重なる。
- **売買の場が偏っている。** Binance 以外は薄い。Hyperliquid の板は上位 20 段で片側 13〜17 万ドル。Binance が止まると、値段の基準も逃げ場も細る (推測)。
- **手数料を BNB で払う設定。** 割引は受けられるが、手数料のぶんだけ BNB の残高が減り、持ち高の計算に小さな BNB の出入りが混ざる。料率は [[Binance]]。
- **BTC との連動は強い。** 相関 0.84〜0.91。BTC と逆に持てば値動きの大半は消えるが、上の表のような Binance 固有の日は消えない。
- **バーンは予定された出来事。** 四半期ごと (1・4・7・10 月の中旬) に発表がある。公開の情報なので、それだけで値段が動くとは限らない (バーンの前後の値動きは測っていない。未確認)。
- **funding の癖。** Binance では 90 日間マイナスが無く、Hyperliquid や Bybit ではマイナスが 2〜4 割ある。場をまたいで比べるときは 1 時間あたりか年率にそろえる。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 3) 桁まで。100 ドル以上 1,000 ドル未満では 0.01 ドル刻み、1,000 ドルを超えると 0.1 ドル刻み。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance と Bybit は 5 USDT 以上。

## 出典

一次情報 (すべて 2026-12-12 に確認):

- https://www.binance.com/en/bnb
- https://www.bnbchain.org/en/blog/37th-bnb-burn
- https://www.bnbchain.org/en/blog/36th-bnb-burn
- https://www.bnbchain.org/en/blog/35th-bnb-burn
- https://www.bnbchain.org/en/blog/34th-bnb-burn
- https://docs.bnbchain.org/bnb-smart-chain/overview/
- https://www.sec.gov/enforcement-litigation/litigation-releases/lr-26316 (2023-06-05 の提訴と 2025-05-29 の取り下げ)
- https://www.justice.gov/archives/opa/pr/binance-and-ceo-plead-guilty-federal-charges-4b-resolution (本文は取得できず、検索結果の要約で確認)
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size

二次情報 (2026-12-12 に確認):

- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (流通量と時価総額)

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages4.py`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (BNBUSDT と BTCUSDT の日足 366 本、出来事の日の日足)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/fundingRate`、`/fundingInfo`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Bybit: `https://api.bybit.com/v5/market/tickers`、`/instruments-info`、`/funding/history`
- OKX: `https://www.okx.com/api/v5/market/ticker`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/BNB-USD`、`/stats`、`/ticker`

## 検証

2026-12-12 (別の担当が数字・日付・記述を出典と公開 API で照合)

- 計算: `scripts/pages4.py` を読み、ボラ (対数収益率 × √365)・相関とベータ (普通の騰落率)・funding の年率・週末 (UTC の土日) の切り方が決まりどおりなのを確かめた。BNBUSDT と BTCUSDT の日足、Hyperliquid と Binance の funding を自分で取り直し、表の値 (ボラ・相関・ベータ・5% 超の日数・週末の代金と値動き・funding の平均・年率・マイナスの割合・最大と最小) がすべて合った。
- 記述: 37・35 回のバーンの公式記事、BSC のブロック間隔 (公式文書)、米国の現物 ETF (CoinDesk) を照合して一致。
- 直したもの: 36 回と 34 回のバーンを二次情報から公式記事に差し替え (34 回は 約 137 万 → 1,371,803.77 BNB、残りの発行量を追記)。国内の扱いを「未確認」から 3 社に。38 回の日付は公式の告知が無く未確認のまま。
- スクリプト: funding の年率を「合計 ÷ 日数 × 365」に改めた (値は変わらない)。
