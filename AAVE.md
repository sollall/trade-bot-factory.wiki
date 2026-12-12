# AAVE

確認日: 2026-12-12 (実測値はすべて 2026-12-12 01:30〜01:40 UTC ごろに取得。日本時間では 2026-12-12 10:30〜10:40)

## ひとことで

- Aave (暗号資産の貸し借りの仕組み。預かり額は約 125 億ドルで最大級) のガバナンス用の通貨。仕組みが稼いだ収益で AAVE を市場から買い戻している。
- BTC より大きく動く (直近 365 日のベータ 1.18、年率ボラティリティ約 85%)。1 日に 5% 超動いた日が 1 年で 60 日あった。
- Aave そのものの事故が値段に出る。2026-04-18 の rsETH 流出では 2 日で約 21% 下げ (BTC は約 4%)、買い戻しも止まった。

## 何のための通貨か

- **ガバナンス用。** Aave の決まりは AAVE の保有者が提案と投票で決める。[Aave Docs: AAVE Token](https://aave.com/docs/primitives/aave-token)
- 発行の上限は 1,600 万枚、出回っているのは約 1,545 万枚 (約 97%)。時価総額は約 13.6 億ドル (CoinGecko、2026-12-12。二次情報)。新しく出てくる量がほとんど無いので、アンロックの心配は小さい。
- Aave V3 の預かり額は約 125 億ドル、Aave の直近 30 日の収益は約 1,910 万ドル (DefiLlama、2026-12-12 取得。二次情報)。

### 収益での買い戻し

| 時期 | 出来事 | 出どころ |
|---|---|---|
| 2025 年の初め〜 | 買い戻しを開始。最初の半年は週に最大 100 万ドル。委員会が判断して市場で買う形 | 二次情報 ([Crypto Briefing](https://cryptobriefing.com/aave-token-burn-aavenomics-3/)) |
| 2026-03-04 | 年の予算を約 5,000 万ドルから約 3,000 万ドルに減らす提案。理由は貸し出しの収益が頂点から約 25% 減ったこと (2026-01 の収益は 795 万ドル、1 年前は 1,350 万ドル)。この時点の累計は **20.5 万 AAVE 超 (発行量の 1.28%)** | [TokenLogic の提案](https://governance.aave.com/t/arfc-buyback-program-budget-adjustment/24229) (投票の結果はこのページからは読めず、未確認) |
| 2026-04-19 | **買い戻しを停止。** 前日の rsETH 流出を受けて、金庫の余力を残すため。「状況がはっきりするまで」 | [TokenLogic の提案](https://governance.aave.com/t/arfc-pause-aave-buybacks/24686) (2026-04-22 掲示) |
| 2026-06-27 ごろ | **Aavenomics 3.0 が動き出したと Aave が発表。** 委員会の判断ではなく、仕組みが自動で買い続ける形に変わった。DAO の運営費も減らした | 二次情報 ([The Defiant](https://thedefiant.io/news/defi/aave-confirms-aavenomics-3-0-live-buybacks-dao-spending-cut)、[Whale Alert](https://whale-alert.io/stories/88c701030d2153/Aave-launches-Aavenomics-30-activating-automated-AAVE-buybacks-and-reducing-DAO-spending)) |
| 2026-09-29 | 創業者が、買った AAVE を持ち続けるのではなく焼く (バーン) 案を検討中と発言。中身は未定 | 二次情報 (同じ Crypto Briefing の記事) |

- **未確認のこと。** Aavenomics 3.0 の正式な仕様 (収益の何割を回すか、1 日に買う量、止める条件) は、ガバナンスの掲示板で見つけられなかった。報道には「収益の全部を回す」「1 日に約 292 AAVE」とあるが、一次情報で確かめていない。自動に変わってからの累計、買った AAVE を焼く案がその後どうなったかも未確認。
- 2026-06-26 に AAVE は +15.4% (BTC +0.5%)。Aavenomics 3.0 の予告と開始の報道が出た週に当たる (関係は推測)。

### 2026-04 の rsETH 流出と WETH の凍結

- 2026-04-18、KelpDAO の rsETH の橋渡しが破られ、裏付けの無い rsETH が Aave V3 の複数のチェーンの市場に入った。Aave は rsETH を凍結し、WETH の金利を調整した (上の TokenLogic の停止の提案に経緯がある)。
- Aave の WETH は利用率が 100% になり、預けた人が約 11 日引き出せなかった。預かり証 (aWETH) の割引は最大 1〜1.5% ほどで 2〜3 日で閉じた。詳しくは [[チェーンの違い]] の 1 と [[実測結果]] の 10。
- **AAVE の値段 (Binance 現物の日足):** 04-18 に -11.9% (BTC -1.8%)、04-19 に -10.7% (BTC -2.5%)。2 日で 114.8 → 90.28 USDT、約 -21%。
- 損失の最終的な額と、誰が負担したかは、このページでは確かめていない (未確認)。

### ガバナンスの動き

- **開発会社 (Aave Labs) と DAO の関係が争点。** 2025-12 に「ドメインや名前などの権利を DAO の側に移すか」の投票があり、反対 55.29%、棄権 41.21%、賛成 3.5% で否決された ([Cointelegraph](https://cointelegraph.com/news/aave-governance-vote-rejected-brand-ownership-dao)、2025-12-26。二次情報)。
- 2026-04-12 に「Aave Will Win」の枠組みの最初の投票が約 75% の賛成で可決。Aave Labs に 2,500 万ドルと 75,000 AAVE (4 年かけて渡す) を出し、代わりに Aave の名前がつく製品の収益をすべて DAO に入れる、という内容。3 月の予備投票は賛成 52.58% と割れていた (The Block・Cointelegraph の記事。検索結果の要約で確認、二次情報)。
- 大きな投票の前後に値段が動くことがある。投票の日程と結果は [governance.aave.com](https://governance.aave.com/) に出る。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 先物 AAVEUSDT | 約 78.3 万 AAVE (約 6,950 万 USDT) | 0.01 USDT (約 1.1bp) | 価格 0.01 / 数量 0.1 / 最小約定代金 5 USDT |
| Bybit 先物 AAVEUSDT | 約 30.4 万 AAVE (約 2,700 万 USDT) | 0.01 USDT | 価格 0.01 / 数量 0.01 / 最小約定代金 5 USDT |
| Hyperliquid AAVE perp | 約 21.7 万 AAVE (約 1,930 万 USD) | 0.004 USD (約 0.45bp) | 価格は有効数字 5 桁・小数 4 桁まで (今の値段では 0.001) / 数量 0.01 AAVE / 最大レバレッジ 10 倍 |
| Bybit 現物 AAVEUSDT | 約 10.5 万 AAVE (約 934 万 USDT) | 0.03 USDT | 価格 0.01 / 数量 0.0001 / 最小約定代金 5 USDT |
| Binance 現物 AAVEUSDT | 約 7.7 万 AAVE (約 688 万 USDT) | 0.01 USDT | 価格 0.01 / 数量 0.001 / 最小約定代金 5 USDT |
| Coinbase 現物 AAVE-USD | 約 2.5 万 AAVE (約 225 万 USD) | 0.05 USD (約 6bp) | 価格 0.01 / 数量 0.001 |
| OKX 現物 AAVE-USDT | 約 1.9 万 AAVE (約 164 万 USDT) | 0.04 USDT | 未取得 |

- 取得時の価格は約 88 ドル。
- **Hyperliquid の比重が大きい。** Hyperliquid の perp の代金は Binance 先物の約 28% で、ほかの 3 銘柄 (BNB 約 1.5%、SUI 約 3%、ENA 約 10%) より高い。建玉は約 36.3 万 AAVE (約 3,200 万ドル)。ただし板の上位 20 段の合計は買い・売りとも約 2.1 万ドル (1 回の取得) で、置いてある量は薄い。
- 出来高は先物が中心。Binance では先物の代金が現物の約 10 倍。
- Binance 現物 AAVEUSDT の直近 30 日の平均は 1 日あたり約 1,180 万 USDT。直近 90 日では平日が平均 1,930 万、土日が 1,360 万 USDT で、週末は約 30% 薄い。
- 国内の取引所での扱いは未確認。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`、Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`、OKX `https://www.okx.com/api/v5/market/ticker`、Coinbase Exchange `https://api.exchange.coinbase.com/products/AAVE-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`l2Book`)

## 値動きの癖 (実測)

Binance 現物 AAVEUSDT の日足終値 (UTC 0 時区切り、2025-12-11〜2026-12-11) から計算。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 103% | 6 日 | 0.78 | 0.94 |
| 直近 90 日 | 約 89% | 19 日 | 0.69 | 1.05 |
| 直近 365 日 | 約 85% | 60 日 | 0.67 | 1.18 |

- 直近 30 日は 2026-12 初めの急落 (BTC が 12-03 に -10.3%、12-04 に -13.9%) を含む。
- 直近 365 日の高値は 206.82 USDT (2025-12-12)、安値は 57.83 USDT (2026-06-06)。期間の始めから終わりで -56.3%。
- 大きく下げた日: 2026-02-05 に -18.4% (BTC -14.0%)、2026-12-04 に -16.9% (BTC -13.9%)、2026-06-05 に -12.7% (BTC -4.4%)。rsETH 流出の 04-18 (-11.9%) と 04-19 (-10.7%) は、BTC がほぼ動かない中での下げだった。
- 大きく上げた日: 2026-08-21 に +23.7% (BTC +7.3%)、2026-06-26 に +15.4% (BTC +0.5%)、2026-04-13 に +14.9% (BTC +5.2%。「Aave Will Win」の可決の翌日。関係は推測)。
- **2025-10-10 の急落では、Binance 現物の日中の安値が前日の終値から -70.9% だった** (終値は -18.0%。BTC の安値は -16.2%)。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 3.77%、土日 2.60%。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (Hyperliquid は 1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (Hyperliquid は 2026-09-13 02:00〜2026-12-12 01:00 UTC の 2,160 回、Binance は 2026-09-13 08:00〜2026-12-12 00:00 UTC の 270 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | 0.00055% | 約 4.8% | 22% |
| | 直近 30 日 | -0.00019% | 約 -1.7% | 42% |
| | 直近 7 日 | -0.00138% | 約 -12.1% | 73% |
| Binance 先物 (8 時間ごと) | 直近 90 日 | 0.00385% | 約 4.2% | 20% |
| | 直近 30 日 | 0.00223% | 約 2.4% | 27% |
| | 直近 7 日 | -0.00150% | 約 -1.6% | 67% |

- **直近 7 日は売り持ちが払う側。** Hyperliquid では 7 日のうち 73% の時間がマイナスで、平均は年率 -12%。取得した時点の率も -0.0069%/時 (年率約 -60%) だった。Binance より Hyperliquid の方がマイナスが深い。
- Hyperliquid は全体の 57% の時間が、ちょうど 0.00125%/時 (金利分だけ。年率約 11%)。90 日の最大は +0.0071%/時、最小は -0.0085%/時。直近 30 日は最大でも 0.00125%/時。
- Binance の AAVEUSDT は 8 時間ごと。上下限は 1 回あたり ±0.75% (`fundingInfo`)。90 日の最大は 0.01%/回、最小は -0.0121%/回。
- Bybit 先物 (8 時間ごと) は直近 90 日の平均が 0.00275%/回 (年率約 3.0%)、マイナスの回が 31%。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`、Bybit `GET https://api.bybit.com/v5/market/funding/history`

## bot で扱うときの注意

- **Aave の事故がそのまま値段に出る。** 貸し借りの仕組みなので、担保に使われている別のトークンの事故 (2026-04 の rsETH) でも AAVE が売られる。BTC と無関係に 2 日で 2 割下げた。
- **Aave に預けている資産と AAVE を同時に持つと、偏りが重なる。** 事故のときは「預けた分が引き出せない」と「AAVE が下がる」が同時に来る ([[実測結果]] の 10)。
- **買い戻しは止まることがある。** 収益が元手で、金庫の都合で止められる (2026-04-19)。「買い戻しがあるから下がりにくい」とは決めつけない。いまの自動の仕組みの細かい条件は未確認。
- **BTC で 6〜7 割は隠せる。** 相関 0.67〜0.78、ベータ 0.94〜1.18。独自の上げ下げは残る。
- **荒れ方。** 1 年で 5% 超の日が 60 日 (約 6 日に 1 日)。急落時は板が抜ける (2025-10-10 の安値は -71%)。
- **Hyperliquid は出来高のわりに板が薄い。** 上位 20 段で片側 約 2 万ドル。大きい注文は Binance 先物の方が通りやすい。
- **funding の向きが変わる。** 90 日で見るとプラス、直近 7 日はマイナス。場によって深さも違う。
- **場ごとに funding の間隔が違う。** Hyperliquid は 1 時間、Binance と Bybit は 8 時間。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 4) 桁まで。10 ドル以上 100 ドル未満では 0.001 ドル刻み、100 ドルを超えると 0.01 ドル刻みに変わる。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最大レバレッジは 10 倍** (Hyperliquid、公開 API `meta` の値)。
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance と Bybit は 5 USDT 以上。Binance 先物は数量が 0.1 AAVE 刻み (約 8.8 ドル分)。

## 出典

一次情報 (すべて 2026-12-12 に確認):

- https://aave.com/docs/primitives/aave-token
- https://governance.aave.com/t/arfc-buyback-program-budget-adjustment/24229 (2026-03-04。予算の見直しと累計)
- https://governance.aave.com/t/arfc-pause-aave-buybacks/24686 (2026-04-22。買い戻しの停止と rsETH の経緯)
- https://governance.aave.com/t/restart-aave-buy-backs/24936 (2026-05-18。再開を求める利用者の書き込み。公式の提案ではない)
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size

二次情報 (2026-12-12 に確認):

- https://thedefiant.io/news/defi/aave-confirms-aavenomics-3-0-live-buybacks-dao-spending-cut
- https://whale-alert.io/stories/88c701030d2153/Aave-launches-Aavenomics-30-activating-automated-AAVE-buybacks-and-reducing-DAO-spending (2026-06-27)
- https://cryptobriefing.com/aave-token-burn-aavenomics-3/ (2026-09-29)
- https://cointelegraph.com/news/aave-governance-vote-rejected-brand-ownership-dao (2025-12-26)
- https://www.theblock.co/post/397138/aave-dao-approves-25-million-aave-labs-funding-grant-in-binding-aave-will-win-vote 、 https://cointelegraph.com/news/aave-dao-approves-25m-funding-aave-labs-aave-will-win-framework (本文は読まず、検索結果の要約で確認)
- DefiLlama `https://api.llama.fi/protocols`・`/summary/fees/aave` (預かり額と収益)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (流通量と時価総額)

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages4.py`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (AAVEUSDT と BTCUSDT の日足 366 本、出来事の日の日足)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/fundingRate`、`/fundingInfo`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Bybit: `https://api.bybit.com/v5/market/tickers`、`/instruments-info`、`/funding/history`
- OKX: `https://www.okx.com/api/v5/market/ticker`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/AAVE-USD`、`/stats`、`/ticker`

## 検証

未検証
