# STRK (Starknet)

確認日: 2026-12-12 (実測値はすべて 2026-12-12 10:09〜10:16 UTC ごろに取得。日本時間では 2026-12-12 19:09〜19:16)

## ひとことで

- Ethereum の上で動く L2 の Starknet の通貨。手数料の支払い・ステーキング・投票に使う。発行量に上限は無く、ステーキングの報酬で増える。毎月 15 日に 1.27 億 STRK の解除が 2027-03 まで続く。
- 直近 365 日のボラは年率約 142% で、調べた 28 銘柄でいちばん荒い。**2026-12-03 に +37.1%、12-05 に +97.8%** (どちらも BTC は下げ)。その後 12-06〜12-09 は毎日 -8〜-12%。
- 12-03 の上げは、同じ日に運営の StarkWare が「量子コンピュータに耐える自前の L1 を作り、Ethereum の代わりの決済の土台にする」案を出したことと、前日の米国政府の量子への呼びかけによるもの (報道)。12-05 の上げに固有の新しい材料は見つからなかった。国内の取引所に円の板は無い。

## 何のための通貨か

- **手数料。** v0.14.0 (2025-09-01) から、Starknet の手数料は STRK でしか払えない。運営側は受け取った手数料の一部を ETH に替えて Ethereum に払う。[Starknet Docs: STRK](https://docs.starknet.io/architecture/strk/)
- **ステーキング。** バリデーターは 2 万 STRK 以上を預けてフルノードを動かす。委任する側に下限は無い。引き出すには 7 日待つ (その間は報酬なし)。報酬の重みは STRK が 75%、BTC が 25%。最初の設定ではインフレは年 1.6% 未満に抑える。[Starknet: Staking](https://www.starknet.io/staking)
- **投票。** STRK の持ち主は提案に投票する (委任もできる)。Starknet の大きな更新には承認が要る (Starknet Docs)。
- **供給。** 最初の発行は 100 億 STRK (2022-11-30 にチェーン上で発行)。上限は無く、ステーキングなどの報酬として新しく発行される (Starknet Docs)。CoinGecko では総量約 102 億、流通約 79.1 億 (二次情報、2026-12-12)。
- **毎月の解除。** 投資家と初期の貢献者の分は、2025-04-15〜2027-03-15 に毎月 15 日、最大 1.27 億 STRK (総量の 1.27%) ずつ解ける (Starknet Docs)。残りは 2026-12-15・2027-01-15・02-15・03-15 の 4 回。1.27 億は今の値段で約 500 万ドル、流通量の約 1.6%。解除前のロック中の STRK は売れず、ステーキングにも使えない。

**Starknet の更新 (2026-12)**

- **12-03 (木):** StarkWare が、量子コンピュータに耐える独立した L1 (CEO は「金庫 (vault)」と呼ぶ) を作り、Starknet の決済の土台を Ethereum からそこへ移す案を出した。新しい通貨は作らず、STRK を両方の層で使う。署名はハッシュに基づく方式で、引き出しに待ち時間を付けて怪しい送金を取り消せるようにする。公開のテストネットのあと 2027 年 1〜3 月の開始を目指す。最終的な設計は STRK の持ち主の投票で決める。2026-10 の投票では 93% 超が「独立した L1 の研究」に賛成していた ([The Block 2026-12-03](https://theblock.co/news/ecosystems/2026-12-03-starkware-pitches-quantum-resistant-vault-replace-ethereum-starknets-settlement-layer-449655)、二次情報)。
- **12-09:** その L1 のノードのコードを公開した。まだ開発用の手元のネットワークでしか動かない。公開テストネットはおよそ 40〜45 日後の予定。移行そのものを承認する投票はまだ ([The Block 2026-12-09](https://www.theblock.co/news/ecosystems/2026-12-09-starknet-open-sources-post-quantum-layer-1-code-plans-early-2027-launch-452637)、二次情報)。
- StarkWare の公式の発表文そのものは見つけられなかった (未確認)。

## 2026-12 初めの急騰 (12-03〜12-09)

| 日 (UTC) | STRK | BTC | その日の出来事 |
|---|---|---|---|
| 12-02 (水) | -8.7% | -1.3% | 米国の国家安全保障局 (NSA) が量子耐性のある暗号への移行を急ぐよう求め、大手 8 社が支持の声明 (詳しくは [[ALGO]]) |
| 12-03 (木) | +37.1% | -10.3% | StarkWare の L1 の案。Nikita Bier 氏が助言役に就いた ([KuCoin](https://www.kucoin.com/blog/strk-surges-over-40-as-starknet-unveils-quantum-resistant-l1-plans-and-adds-nikita-bier)、二次情報) |
| 12-04 (金) | -5.9% | -13.9% | |
| 12-05 (土) | +97.8% | -5.3% | 新しい材料は見つからなかった。同じ時間帯に ALGO も +24.1% |
| 12-06 (日) | -8.2% | +7.8% | |
| 12-07 (月) | -8.5% | +2.2% | 韓国の Upbit がウォン建ての売買を始めた (16:40 韓国時間 = 07:40 UTC。BTC・USDT 建ては 11-19 から。報道) |
| 12-08 | -8.4% | -0.2% | |
| 12-09 | -11.9% | +6.6% | L1 のコードの公開 |

騰落率は Binance 現物の日足 (終値どうし)。12-02 の終値 0.02491 から 12-05 の終値 0.06362 で +155%、12-11 の終値は 0.04072 USDT (12-05 から -36%)。

- **上げた時間帯** (Binance 現物の 4 時間足): 12-03 は 04:00〜16:00 UTC に 0.0250 → 0.0381 USDT。報道では、上げは L1 の案が出る前から始まっていた (KuCoin が The Defiant を引用、二次情報)。12-05 は 1 日を通して上げ、とくに 12:00〜24:00 UTC に 0.0399 → 0.0636 USDT。
- **先物では売りが増えた。** Binance 先物の funding は 12-03 20:00 UTC に -0.062%/回、12-04 00:00 に -0.087%/回 と沈み、12-06 まで毎回マイナス。12-07 08:00 (Upbit のウォン建ての直後) には -0.139%/回。建玉は 12-05 12:00 の約 2,530 万ドルから 12-06 16:00 に約 4,510 万ドルへ増え、12-12 には約 2,800 万ドルに戻った (それより前の 4 時間ごとの建玉は API で取れない)。
- 12-07 04:00〜08:00 UTC の 4 時間足は +16% (0.0545 → 0.0631) で、Upbit のウォン建て開始の時刻と重なる。次の 4 時間で -14% と戻した。
- **まとめ:** 12-03 は L1 の案と「量子」の話題。12-05 は、その続きの買いに、売りの持ち高の多い先物が重なって大きくなった可能性がある (推測。先物の代金が現物の約 9 倍だったという記事がある、二次情報)。12-05 当日の固有のきっかけは確かめられなかった。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 先物 STRKUSDT | 約 22.6 億 STRK (約 9,120 万 USDT) | 0.00001 USDT (約 2.6bp) | 価格 0.00001 / 数量 0.1 / 最小約定代金 5 USDT |
| OKX 先物 STRK-USDT-SWAP | 約 22.0 億 STRK (約 8,530 万 USDT) | 0.00001 USDT | 未取得 |
| Bybit 先物 STRKUSDT | 約 9.78 億 STRK (約 3,947 万 USDT) | 0.00001 USDT | 価格 0.00001 / 数量 0.1 / 最小約定代金 5 USDT |
| Binance 現物 STRKUSDT | 約 3.11 億 STRK (約 1,255 万 USDT) | 0.00001 USDT (約 2.6bp) | 価格 0.00001 / 数量 0.01 / 最小約定代金 5 USDT |
| Hyperliquid STRK perp | 約 2.21 億 STRK (約 892 万 USD) | 0.00001 USD (約 2.6bp) | 価格は有効数字 5 桁・小数 5 桁まで / 数量 0.1 STRK / 最大レバレッジ 5 倍 |
| OKX 現物 STRK-USDT | 約 1.36 億 STRK (約 549 万 USDT) | 0.00002 USDT | 未取得 |
| Coinbase 現物 STRK-USD | 約 5,525 万 STRK | 0.00004 USD | 価格 0.00001 / 数量 0.01 |

- 取得時の価格は約 0.039 ドル。24 時間は金曜 10 時〜土曜 10 時 (UTC)。
- **刻みが粗い。** どの場も 0.00001 刻みで、今の値段では 1 刻み約 2.6bp。値段が 0.02 台に戻ると 1 刻み約 4〜5bp。
- 建玉: Binance 先物 約 7.08 億 STRK (約 2,740 万ドル)、Bybit 約 4.78 億 STRK (約 1,860 万ドル)、Hyperliquid 約 2.97 億 STRK (約 1,160 万ドル)。
- Hyperliquid の板の上位 20 段の合計は、買い約 21 万ドル、売り約 13 万ドル (1 回の取得)。
- Binance では先物の代金が現物の約 7 倍。
- Binance 現物 STRKUSDT の直近 30 日の平均は 1 日あたり約 1,988 万 USDT。直近 90 日では平日が平均 1,449 万、土日が 2,163 万 USDT。急騰の 12-05 (土)・12-06 (日) で土日が大きく出ている。
- 国内: bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade の公開 API に円建ての組は無い (2026-12-12 10:16 UTC)。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/openInterest`・`/futures/data/openInterestHist`、Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`、OKX `https://www.okx.com/api/v5/market/ticker`、Coinbase Exchange `https://api.exchange.coinbase.com/products/STRK-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`l2Book`)

## 値動きの癖 (実測)

Binance 現物 STRKUSDT の日足終値 (UTC 0 時区切り、2025-12-11〜2026-12-11、366 本) から計算。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 287% | 11 日 | -0.30 | -1.38 |
| 直近 90 日 | 約 245% | 36 日 | -0.04 | -0.19 |
| 直近 365 日 | 約 142% | 91 日 | 0.19 | 0.66 |

- **直近 30・90 日は 12 月初めの急騰で大きく崩れている。** BTC が 12-03 に -10.3%、12-04 に -13.9% と急落した週に、STRK は 2.5 倍になった。30・90 日の相関とボラはしばらく当てにならない。
- 12 月だけではない。2026-09-18 に +52.6%、10-10 に +41.2%、10-12 に -30.9%、10-16 に -14.5% と、9〜10 月も BTC とは関係なく大きく動いている (BTC はその日 +5.8%・+0.4%・-2.3%・-0.8%)。9〜10 月の理由は未確認。
- 直近 365 日の高値は 0.1265 USDT (2026-10-11)、安値は 0.02217 USDT (2026-08-12)。期間の始めから終わりで -61.9%。
- 2025-10-10 の市場全体の急落では、終値で -29.0%、日中の安値は前日比 -81.1% (Binance 現物)。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 6.71%、土日 11.52%。土日は 12-05・12-06 を含むので高い。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (Hyperliquid は 1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (Hyperliquid は 2026-09-13 11:00〜2026-12-12 10:00 UTC の 2,160 回、Binance は 2026-09-13 12:00〜2026-12-12 08:00 UTC の 540 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | 0.00071% | 約 6.2% | 12% |
| | 直近 30 日 | -0.00105% | 約 -9.2% | 33% |
| | 直近 7 日 | -0.00530% | 約 -46.4% | 81% |
| Binance 先物 (4 時間ごと) | 直近 90 日 | 0.00044% | 約 1.0% | 22% |
| | 直近 30 日 | -0.00567% | 約 -12.4% | 44% |
| | 直近 7 日 | -0.02129% | 約 -46.6% | 88% |

- **直近 7 日は売りが年率 46% 払っている** (両方の場)。急騰のあと、売りの持ち高が多い。
- Binance の STRKUSDT は 4 時間ごとの受け払い (`fundingInfo` の `fundingIntervalHours` が 4)。上下限は 1 回あたり ±2%。90 日の最大は 0.005%/回 (= 8 時間 0.01% の金利分を 4 時間に直した値)、最小は -0.139%/回 (2026-12-07 08:00 UTC)。
- Hyperliquid は全体の 79% の時間が、ちょうど 0.00125%/時 (金利分だけ)。90 日の最大は +0.0229%/時、最小は -0.0851%/時。
- Bybit 先物 (4 時間ごと、上下限 ±0.33%) は直近 90 日の平均が年率約 2.7%、直近 7 日は約 -24.8%。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`、Bybit `GET https://api.bybit.com/v5/market/funding/history`

## bot で扱うときの注意

- **いちばん荒い部類。** 365 日で 5% 超の日が 91 日 (4 日に 1 日)、1 日で 2 倍になった日がある。BTC 用の損切り幅や持ち高の大きさをそのまま使わない。
- **BTC で隠せない。** 365 日の相関 0.19。直近はマイナス。
- **解除の日が決まっている。** 毎月 15 日に 1.27 億 STRK (流通の約 1.6%)。残りは 2026-12-15〜2027-03-15 の 4 回。公開の予定なので、それだけで値段が動くとは限らない (解除の前後の値動きは測っていない。未確認)。
- **L1 の移行は予定の段階。** テストネット、持ち主の投票、2027 年 1〜3 月の開始と、日付の決まった出来事が続く。どれも遅れたり中身が変わったりしうる。
- **funding の符号がいまは逆で、振れが大きい。** 1 回で -0.139% (4 時間) の回があった。売りで持つと費用が大きくなりうる。間隔は Binance と Bybit が 4 時間、Hyperliquid が 1 時間。
- **価格の刻み。** どの場も 0.00001 刻みで 1 刻み約 2.6bp。Hyperliquid は有効数字 5 桁、かつ小数は 6 - szDecimals (= 5) 桁まで。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最大レバレッジ 5 倍** (Hyperliquid、`meta`)。
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance と Bybit は 5 USDT 以上。

## 出典

一次情報 (すべて 2026-12-12 に確認):

- https://docs.starknet.io/architecture/strk/ (発行・解除の予定・手数料・投票)
- https://www.starknet.io/staking (ステーキングの条件とインフレの上限)
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size

二次情報 (2026-12-12 に確認):

- https://theblock.co/news/ecosystems/2026-12-03-starkware-pitches-quantum-resistant-vault-replace-ethereum-starknets-settlement-layer-449655 (12-03 の L1 の案)
- https://www.theblock.co/news/ecosystems/2026-12-09-starknet-open-sources-post-quantum-layer-1-code-plans-early-2027-launch-452637 (12-09 のコードの公開)
- https://www.kucoin.com/blog/strk-surges-over-40-as-starknet-unveils-quantum-resistant-l1-plans-and-adds-nikita-bier (12-03〜12-05 の値動きと Nikita Bier 氏)
- https://beincrypto.com/upbit-listing-starknet-sapien-price-impact/ (Upbit のウォン建て。検索結果の要約で確認)
- https://ambcrypto.com/starknet-strk-rides-post-quantum-hype-with-86-rally-but-these-warn-of-pullback/ (12-07 時点の 1 週間の値動き)
- 先物と現物の代金の比 (約 9 倍) は検索結果の要約 (CoinGlass の数字を引いた記事) で確認。元の記事は特定できていない
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (総量と流通量)

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages7.py`、建玉と 12 月初めの 4 時間足・建玉・funding の推移は `--addon`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (STRKUSDT と BTCUSDT の日足 366 本、4 時間足、出来事の日の日足)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/fundingRate`、`/fundingInfo`、`/openInterest`、`https://fapi.binance.com/futures/data/openInterestHist`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Bybit: `https://api.bybit.com/v5/market/tickers`、`/instruments-info`、`/funding/history`
- OKX: `https://www.okx.com/api/v5/market/ticker`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/STRK-USD`、`/stats`、`/ticker`
- 国内: bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade の銘柄一覧

## 検証

2026-12-15: 別の目で確認。Binance 現物の日足 (2025-12-11〜2026-12-11) から 30/90/365 日のボラ・相関・ベータ・5% 超の日数、365 日の高値 0.1265 (2026-10-11)・安値 0.02217 (2026-08-12)・期間の騰落率 -61.9%、12-02〜12-09 の騰落率の表を計算し直し、すべて合った (30 日のボラは 282% と出て、約 287% との差は窓の取り方の差の範囲)。毎月 15 日・最大 1.27 億 STRK・2025-04-15〜2027-03-15 の解除は [Starknet Docs](https://docs.starknet.io/architecture/strk/) の原文で確認。CoinGecko の総量約 102 億・流通約 79.1 億、Binance・Bybit・OKX・Hyperliquid (最大 5 倍) の上場、建玉 (Binance 約 7.05 億 STRK・Hyperliquid 約 2.88 億 STRK) も 2026-12-15 10:40 UTC ごろに取り直して合った。Hyperliquid の 90 日 funding は 2026-12-15 時点で年率約 3.1%・ちょうど 0.00125% の時間が 76% (ページは 12-12 時点で 6.2%・79%。12-12 以降もマイナスが続いた時点差)。直したところは無い。The Block などの報道 (L1 の案、Upbit) の中身と、Starknet の手数料・ステーキングの条件は開き直していない (未確認のまま)。スクリプトは `scripts/coin_verify_2026_12_15.py`。
