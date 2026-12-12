# SUI

確認日: 2026-12-12 (実測値はすべて 2026-12-12 01:30〜01:40 UTC ごろに取得。日本時間では 2026-12-12 10:30〜10:40)

## ひとことで

- Sui (2023-05 に始まった独自のチェーン) のガス代とステーキングに使う通貨。発行の上限は 100 億枚で、いま出回っているのは約 42%。残りは 2030 年ごろまで少しずつ解除される。
- BTC より大きく動く (直近 365 日のベータ 1.26、年率ボラティリティ約 82%)。1 日に 5% 超動いた日が 1 年で 57 日あった。
- チェーンが 2026 年に 2 度 (1 月と 5 月) 数時間ずつ止まっている。止まっている間は送金も DeFi も動かない。

## 何のための通貨か

- **用途。** ガス代の支払い、ステーキング (委任型のプルーフ・オブ・ステーク)、ガバナンスの投票。[Sui Docs: Tokenomics](https://docs.sui.io/concepts/tokenomics)
- **上限は 100 億枚。** 上限つきで、ステーキングの報酬は「その期のガス代 + 補助金」。補助金は初期だけで、出回る量が上限に近づくにつれて減る。データを置くための料金は storage fund という積み立てに入り、そのぶん出回る量が減る仕組み (同じ公式文書)。
- **始まり。** メインネットは 2023-05-03 に開始。そのとき出回っていたのは全体の約 5%。[Sui: Token Schedule](https://www.sui.io/token-schedule)

### 供給とアンロック

- 出回っている量は約 41.6 億枚 (上限の 41.6%)。時価総額は約 24 億ドル (Tokenomist と CoinGecko、2026-12-12。どちらも二次情報)。
- **毎月 1 日ごろに解除がある。** 次は 2027-01-01 に約 1,284 万枚 (出回っている量の 0.31%、約 740 万ドル)。受け取るのは初期の貢献者、コミュニティ向けの準備金、開発会社 (Mysten Labs) の金庫 ([Tokenomist](https://tokenomist.ai/sui)、二次情報)。
- 2026-12-01 の解除は、情報源によって大きく開きがある。記事では約 720 万〜1,400 万枚 (TechFlow・Coinranking。検索結果の要約で確認、二次情報)。DefiLlama の公開データ (`https://defillama-datasets.llama.fi/emissions/sui`、2026-12-12 取得) の予定表では、2026-12-01 と 2027-01-01 はどちらも約 8,241 万枚 (Community Reserve 約 5,860 万 + Mysten Labs Treasury 約 2,381 万)。ただしこの予定表の累計は 2026-12-12 時点で約 74.8 億枚と、実際に出回っている約 41.6 億枚よりずっと多く、「予定の上限」で実際に市場に出た量ではないとみられる (推測)。実際の月ごとの枚数は未確認。
- **1 年前より小さくなっている。** 2025-12-01 の解除は約 5,554 万枚と報じられていた (二次情報)。DefiLlama の予定表では、この 5,556 万枚は Early Contributors の分で、2026-12 からはこの区分の毎月の解除が無くなっている。投資家と初期メンバーの 3 年の解除が終わりに近づいたため、という解説がある ([KuCoin の記事](https://www.kucoin.com/blog/sui-three-year-unlock-ends-inflation-pressure-eases-in-2026)、二次情報。公式の数字では確かめていない)。
- 解除の予定は 2030 年まで続く。Tokenomist の区分では、全体の約 52% が「2030 年より後に出る分」。公式の予定表は図だけで、月ごとの枚数は本文から読めなかった (2026-12-12 に再確認。未確認のまま)。Sui Foundation は「予定は調整することがある」と書いている。[Sui: Token release schedule](https://www.sui.io/blog/token-release-schedule)

### 過去のチェーン停止

| 日 (UTC) | 止まった長さ | 原因 | SUI の日足 (BTC) | 出どころ |
|---|---|---|---|---|
| 2024-11-21 | 約 2 時間 (二次情報) | バリデーターが落ちた | +2.9% (+4.3%) | [Sui Status](https://status.sui.io/history) に「Validators are down」の記録 |
| 2026-01-14 | 約 6 時間 | 合意の処理のバグで、バリデーターごとに違う結果になり、チェックポイントを確定できなくなった | -1.5% (+1.6%) | [公式の事後報告](https://www.sui.io/blog/sui-mainnet-network-stall-resolution) |
| 2026-05-28〜05-30 | 3 回 (約 6.5 時間、約 3.5 時間、約 6 時間) | 新しい版のガス代の計算のバグ。1 回目の応急の直しが別の形で再発し、3 回目は鍵の更新処理の別のバグ | 05-28 に -3.2% (-1.1%)、05-29 に -2.6% (-0.2%) | [公式の事後報告](https://www.sui.io/blog/sui-mainnet-halts-resolved-after-major-upgrade) |

- どの回も「利用者の資金に危険はなく、確定済みの取引の巻き戻しも無かった」と公式は説明している。読み取り (残高の表示など) は動き続けた。
- 値段の下げは 1 日 2〜3% で、止まったこと自体では大きく崩れていない。ただし止まっている間は、チェーン上で売ることも担保を足すこともできない。
- 2026-06 以降に止まった記録は、Sui Status の一覧には無かった (2026-12-12 時点)。

### 主な DeFi

DefiLlama の集計 (2026-12-12 取得、二次情報)。Sui 全体の預かり額は約 3.35 億ドルで、Ethereum (約 321 億)、Solana (約 40 億)、BSC (約 36 億) よりずっと小さい。

| 種類 | 主なもの (預かり額) |
|---|---|
| 貸し借り | Suilend (約 1.06 億ドル)、NAVI (約 0.67 億)、Current (約 0.46 億)、Fluid (約 0.32 億) |
| 流動性ステーキング | SpringSui (約 0.36 億)、Haedal (約 0.20 億) |
| 担保型のステーブルコイン | Bucket Protocol (約 0.30 億) |
| DEX (直近 30 日の出来高) | DeepBook V3 (約 2.95 億ドル)、Cetus (約 2.28 億)、Turbos (約 1.13 億)、Bluefin (約 0.99 億)。合計は約 7.83 億ドル |

- **2025-05 の Cetus の流出。** Sui で最大だった DEX の Cetus から約 2.23 億ドルが流出し、そのうち約 1.62 億ドルをバリデーターが凍結した、と報じられている ([Cointelegraph](https://cointelegraph.com/news/dedaub-cetus-hack-post-mortem)、[Blockworks](https://blockworks.co/news/suis-decentralization-dex-put-to-the-test)。検索結果の要約で確認、二次情報)。原因は Cetus が使っていた計算ライブラリで、Sui 本体ではないとされる。バリデーターが特定のアドレスを止められる、という点は覚えておく。
- 報酬つきの小さなプールの様子は [[実測結果]] の 14 に Sui の分がある。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 先物 SUIUSDT | 約 1.30 億 SUI (約 7,430 万 USDT) | 0.0001 USDT (約 1.7bp) | 価格 0.0001 / 数量 0.1 / 最小約定代金 5 USDT |
| Bybit 先物 SUIUSDT | 約 4,900 万 SUI (約 2,800 万 USDT) | 0.0001 USDT | 価格 0.0001 / 数量 10 / 最小約定代金 5 USDT |
| Binance 現物 SUIUSDT | 約 1,780 万 SUI (約 1,020 万 USDT) | 0.0001 USDT | 価格 0.0001 / 数量 0.1 / 最小約定代金 5 USDT |
| Coinbase 現物 SUI-USD | 約 741 万 SUI (約 430 万 USD) | 0.0004 USD (約 7bp) | 価格 0.0001 / 数量 0.1 |
| OKX 現物 SUI-USDT | 約 559 万 SUI (約 320 万 USDT) | 0.0001 USDT | 未取得 |
| Hyperliquid SUI perp | 約 448 万 SUI (約 256 万 USD) | 0.00006 USD (約 1.0bp) | 価格は有効数字 5 桁・小数 5 桁まで (今の値段では 0.00001) / 数量 0.1 SUI / 最大レバレッジ 10 倍 |

- 取得時の価格は約 0.58 ドル。
- **値段が 1 ドルを割っているので、刻みが粗い。** Binance と Bybit の刻み 0.0001 は約 1.7bp に当たる。最良気配の幅はいつも 1 刻みで、それより細かくは詰まらない。Hyperliquid の刻みは 0.00001 (約 0.17bp) で、幅は板の厚みで決まる。
- Hyperliquid の SUI perp の建玉は約 2,164 万 SUI (約 1,255 万ドル)。板の上位 20 段の合計は買い約 2.2 万ドル、売り約 11 万ドル (1 回の取得)。薄い。
- Binance では先物の代金が現物の約 7 倍。
- Binance 現物 SUIUSDT の直近 30 日の平均は 1 日あたり約 2,570 万 USDT。直近 90 日では平日が平均 5,480 万、土日が 4,600 万 USDT で、週末は約 16% 薄い (直近 30 日は 90 日の平均の半分ほどに減っている)。
- 国内では bitbank・GMO コイン・Coincheck・BitTrade に円建ての板がある (各社の公開 API、2026-12-12 に確認。[[銘柄の特徴の比較]] の表 2)。販売所だけの扱いは見ていない。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`、Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`、OKX `https://www.okx.com/api/v5/market/ticker`、Coinbase Exchange `https://api.exchange.coinbase.com/products/SUI-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`l2Book`)

## 値動きの癖 (実測)

Binance 現物 SUIUSDT の日足終値 (UTC 0 時区切り、2025-12-11〜2026-12-11) から計算。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 87% | 4 日 | 0.74 | 0.74 |
| 直近 90 日 | 約 94% | 17 日 | 0.66 | 1.07 |
| 直近 365 日 | 約 82% | 57 日 | 0.74 | 1.26 |

- 直近 30 日は 2026-12 初めの急落 (BTC が 12-03 に -10.3%、12-04 に -13.9%) を含む。この 30 日だけはベータが 1 を下回った。
- 直近 365 日の高値は 2.0244 USDT (2026-01-06)、安値は 0.4980 USDT (2026-12-04)。期間の始めから終わりで -64.2%。
- 大きく下げた日: 2026-02-05 に -18.6% (BTC -14.0%)、2026-12-04 に -14.6% (BTC -13.9%)、2026-11-14 に -11.9% (BTC -6.1%)。BTC の下げについていき、たいてい BTC より深い。
- 大きく上げた日: 2026-05-10 に +24.5% (BTC +1.9%)、2026-09-25 に +17.8% (BTC -0.4%)、2026-09-21 に +16.2% (BTC +6.7%)。BTC が動かない日に 2 割上げることがある (理由は未確認)。
- **2025-10-10 の急落では、Binance 現物の日中の安値が前日の終値から -83.6% だった** (終値は -23.6%。BTC の安値は -16.2%)。板が一瞬抜けた値で、逆指値はこういう値で約定しうる。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 3.58%、土日 3.19%。週末もあまり静かにならない。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (Hyperliquid は 1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (Hyperliquid は 2026-09-13 02:00〜2026-12-12 01:00 UTC の 2,160 回、Binance は 2026-09-13 08:00〜2026-12-12 00:00 UTC の 270 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | 0.00059% | 約 5.1% | 24% |
| | 直近 30 日 | -0.00057% | 約 -5.0% | 56% |
| | 直近 7 日 | -0.00032% | 約 -2.8% | 45% |
| Binance 先物 (8 時間ごと) | 直近 90 日 | 0.00291% | 約 3.2% | 30% |
| | 直近 30 日 | -0.00150% | 約 -1.6% | 56% |
| | 直近 7 日 | -0.00340% | 約 -3.7% | 57% |

- **直近 30 日は平均がマイナス** (売り持ちが払う側)。どちらの場でも半分以上の回がマイナスだった。値下がりが続いた時期と重なる。
- Hyperliquid は全体の 50% の時間が、ちょうど 0.00125%/時 (金利分だけ。年率約 11%)。90 日の最大は +0.0126%/時、最小は -0.0128%/時。直近 30 日は最大でも 0.00125%/時で、上に振れた時間がない。
- Binance の SUIUSDT は 8 時間ごと。上下限は 1 回あたり ±0.75% (`fundingInfo`)。90 日の最大は 0.01%/回、最小は -0.0383%/回。
- Bybit 先物 (8 時間ごと) も同じ向きで、直近 30 日の平均は -0.00175%/回 (年率約 -1.9%)。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`、Bybit `GET https://api.bybit.com/v5/market/funding/history`

## bot で扱うときの注意

- **チェーンが止まることがある。** 2026 年だけで 1 月と 5 月に数時間ずつ。止まっている間は入出金と DeFi が動かないが、取引所の現物と先物の売買は続く。チェーン上の持ち高と取引所の持ち高を組み合わせるときは、片方だけ動かせない時間を見込む。
- **毎月の解除。** 月初に出回る量が増える。いまは 1 回あたり出回る量の 0.3% ほどで、1 年前よりは小さい。予定は公開情報。
- **刻みが粗い。** 0.58 ドルに対して 0.0001 刻み (約 1.7bp)。値段が下がるほど、1 刻みの重みが増える。
- **荒れ方。** 1 年で 5% 超の日が 57 日 (約 6 日に 1 日)。BTC 用の損切り幅をそのまま使わない。急落時は板が抜けて、日中の安値が終値よりずっと深くなる (2025-10-10)。
- **BTC で半分強は隠せる。** 相関 0.66〜0.74、ベータ 1.07〜1.26 (90 日と 365 日)。BTC と逆に持つなら BTC を多めに要るが、独自の上げ下げは残る。
- **funding の向きが変わる。** 90 日で見るとプラス、30 日で見るとマイナス。向きを決め打ちしない。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 5) 桁まで。1 ドル未満では 0.00001 ドル刻み、1 ドル以上 10 ドル未満では 0.0001 ドル刻み。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最大レバレッジは 10 倍** (Hyperliquid、公開 API `meta` の値)。
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance と Bybit は 5 USDT 以上。Bybit 先物は数量が 10 SUI 刻み。

## 出典

一次情報 (すべて 2026-12-12 に確認):

- https://docs.sui.io/concepts/tokenomics
- https://www.sui.io/token-schedule
- https://www.sui.io/blog/token-release-schedule
- https://www.sui.io/blog/sui-mainnet-network-stall-resolution (2026-01-14 の停止)
- https://www.sui.io/blog/sui-mainnet-halts-resolved-after-major-upgrade (2026-05-28〜30 の停止)
- https://status.sui.io/history (`/history.rss` で一覧を取得)
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size

二次情報 (2026-12-12 に確認):

- https://tokenomist.ai/sui (出回っている量、次の解除、配分の区分)
- DefiLlama `https://defillama-datasets.llama.fi/emissions/sui` (解除の予定表の数字)
- https://www.kucoin.com/blog/sui-three-year-unlock-ends-inflation-pressure-eases-in-2026
- https://cointelegraph.com/news/dedaub-cetus-hack-post-mortem 、 https://blockworks.co/news/suis-decentralization-dex-put-to-the-test (Cetus の流出)
- DefiLlama `https://api.llama.fi/protocols`・`/v2/chains`・`/overview/dexs/Sui` (預かり額と DEX の出来高)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (流通量と時価総額)

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages4.py`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (SUIUSDT と BTCUSDT の日足 366 本、出来事の日の日足)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/fundingRate`、`/fundingInfo`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Bybit: `https://api.bybit.com/v5/market/tickers`、`/instruments-info`、`/funding/history`
- OKX: `https://www.okx.com/api/v5/market/ticker`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/SUI-USD`、`/stats`、`/ticker`

## 検証

2026-12-12 (別の担当が数字・日付・記述を出典と公開 API で照合)

- 計算: `scripts/pages4.py` の計算が決まりどおりなのを確かめ、SUIUSDT と BTCUSDT の日足、Hyperliquid と Binance の funding を自分で取り直した。表の値はすべて合った。
- 記述: 2026-01-14 と 2026-05-28〜30 の停止 (公式の事後報告。3 回目は 05-29 20:30〜05-30 02:20 UTC ごろの約 5.8 時間)、上限 100 億枚と開始時の約 5% (公式)、次の解除 2027-01-01 に約 1,284 万枚 (Tokenomist) を照合して一致。
- 直したもの: 国内の扱いを「未確認」から 4 社に。月ごとの解除に DefiLlama の予定表の数字を足した (情報源どうしの食い違いは残る)。月ごとの公式の枚数は未確認のまま。
