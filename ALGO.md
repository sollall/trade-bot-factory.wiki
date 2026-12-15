# ALGO (Algorand)

確認日: 2026-12-12 (実測値はすべて 2026-12-12 10:09〜10:16 UTC ごろに取得。日本時間では 2026-12-12 19:09〜19:16)

## ひとことで

- Algorand というチェーン (PoS) の通貨。発行量は 100 億で固定。運営の財団が約 10.8 億 ALGO を持ち、決まった規則で少しずつ売っている。
- ふだんは BTC にゆるくついていく (365 日の相関 0.34) が、**2026-12-03〜12-05 は BTC の急落中に 3 日で +65% 上げた** (+18.2%・+12.3%・+24.1%)。このため直近 30・90 日の相関はマイナス。
- 急騰のきっかけは、12-02 に米国の国家安全保障局 (NSA) などが「量子コンピュータに耐える暗号への移行を急げ」と呼びかけたこと (報道)。Algorand は量子耐性のある署名をすでに使っているので、その話題で買われた。国内の取引所に円の板は無い。

## 何のための通貨か

- **チェーンの手数料とステーキング。** Algorand は PoS のチェーン。ALGO を持ってオンライン (合意に参加) にすると、ブロックを作る側に回れる。2026-12-12 時点で、合意に参加している ALGO は約 20.3 億 (総量の約 21%)。(Algorand の公開ノード `https://mainnet-api.algonode.cloud/v2/ledger/supply`、ラウンド 67,810,528)
- **発行量は 100 億で固定。** 財団の文書は、総量を「固定で変わらない 100 億 ALGO」とし、配り終えるのは 2030 年としている。[Algorand Foundation: Long Term Algo Dynamics](https://algorand.co/hubfs/Website%20-%20Archive%20files/Long%20Term%20Algo%20Dynamics.pdf)。チェーン上の総額 (`total-money`) は約 98.4 億、CoinGecko の流通量は約 90.9 億 (二次情報、2026-12-12)。
- **量子耐性。** Algorand は量子コンピュータに耐える署名 (Falcon) をすでに本番で使っていると説明しており、2027 年末までにネットワーク全体を量子耐性にする計画を出している ([Decrypt 2026-12-03](https://decrypt.co/384463/algorand-rallies-double-digits-as-fears-of-ai-threat-to-encryption-rattle-crypto)、二次情報)。どこまで移行済みかは未確認。

**財団の保有と売却** ([Algorand Foundation: Transparency Report Q1 2026](https://algorand.co/hubfs/Algorand%20Transparency%20Report%20Q1-2026.pdf)):

- 財団の保有は 2025-12-31 に約 11.35 億 ALGO、2026-03-31 に約 10.79 億 ALGO。3 か月で約 5,566 万減った。
- そのうち市場での売却 (structured & OTC selling) は 2,400 万 ALGO。ほかはバリデーターへの報酬 (約 2,003 万) や運営費など。
- **売り方の規則:** 1 日の売却量は「中期の出来高から決めた固定量」と「その日の市場全体の出来高の小さな割合」の少ない方まで。24 時間で 10% 下げたとき、または決めた値段を下回ったときは自動で止める。売却は公開されている 2 つのアドレスから行う (`37VPAD3C…`、`44GWRTQG…`)。財団はいつでも止められる。
- 2026 年 4〜6 月 (Q2) の売却は約 1,060 万 ALGO という記事がある (二次情報、Bitcoin.com の要約。財団の Q2 の報告書は見つけられなかった)。7〜9 月 (Q3) の報告書も見つけられなかった (未確認)。
- 財団は 2026-03 に人員を 25% 減らした (同じ報告書)。

## 2026-12 初めの急騰 (12-03〜12-05)

| 日 (UTC) | ALGO | BTC | その日の出来事 |
|---|---|---|---|
| 12-02 (水) | -0.9% | -1.3% | NSA が国の重要なシステムの運用者に、量子耐性のある暗号への移行を「すぐに急ぐ」よう求めた。同じ日の夜、Amazon・Anthropic・Apple・Cloudflare・Google・Microsoft・OpenAI・Oracle の 8 社がこれを支持する共同声明を出した。政府側は「すぐに広く脅かされるわけではない」とも述べた ([Al Jazeera 2026-12-03](https://aljazeera.com/economy/2026/12/3/tech-giants-urge-shift-to-post-quantum-encryption-after-us-govt-warning)、二次情報) |
| 12-03 (木) | +18.2% | -10.3% | 量子耐性を売りにする通貨 (ALGO・STRK・QRL など) がまとめて上げた。報道は上の呼びかけと結びつけている ([Decrypt 2026-12-03](https://decrypt.co/384463/algorand-rallies-double-digits-as-fears-of-ai-threat-to-encryption-rattle-crypto)、二次情報) |
| 12-04 (金) | +12.3% | -13.9% | 新しい材料は見つからなかった |
| 12-05 (土) | +24.1% | -5.3% | 新しい材料は見つからなかった。同じ時間帯に [[STRK]] も +97.8% |
| 12-06〜12-11 | 12-06 -5.6%、12-08 -12.3% など | | 12-11 の終値は 0.1023 USDT で、12-05 の終値 0.1310 から -22% |

騰落率は Binance 現物の日足 (終値どうし)。

- **上げた時間帯** (Binance 現物の 4 時間足): 12-03 は 04:00〜16:00 UTC の 12 時間で 0.0805 → 0.1060 USDT。12-05 は 12:00〜24:00 UTC に 0.1035 → 0.1310 USDT。12-05 は STRK と同じ時間帯に上げている。
- **先物では売りが増えた。** Binance 先物の funding は 12-03 16:00 UTC から -0.06%/回 前後に沈み、12-11 までほぼずっとマイナス (12-07 08:00 に -0.081%/回)。上げに逆らって売る人が多かった。建玉は 12-05 12:00 の約 1,380 万ドルから 12-06 00:00 に約 1,840 万ドルへ増えた (それより前の 4 時間ごとの建玉は API で取れない)。
- **まとめ:** 12-03 の上げは「量子への備え」の話題で買われたもの、というのが報道の見方。Algorand 自身の大きな発表はこの 3 日間に見つからなかった (12-01 に、主要な財布アプリ Pera で Falcon で守られた口座を使えるようになったという記事はある。二次情報、KuCoin の速報)。12-04・12-05 の追加の上げに固有の理由は見つからなかった。
- 同じ話題での上げは 2026-04 にもあり、11 月末までに消えたという記事がある (二次情報。このページでは測っていない)。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 先物 ALGOUSDT | 約 5.43 億 ALGO (約 5,461 万 USDT) | 0.00001 USDT (約 1.0bp) | 価格 0.00001 / 数量 0.1 / 最小約定代金 5 USDT |
| Bybit 先物 ALGOUSDT | 約 2.04 億 ALGO (約 2,052 万 USDT) | 0.00001 USDT | 価格 0.00001 / 数量 0.1 / 最小約定代金 5 USDT |
| OKX 先物 ALGO-USDT-SWAP | 約 1.55 億 ALGO (約 1,540 万 USDT) | 0.00001 USDT | 未取得 |
| Binance 現物 ALGOUSDT | 約 8,000 万 ALGO (約 806 万 USDT) | 0.0001 USDT (約 10bp) | 価格 0.0001 / 数量 1 / 最小約定代金 5 USDT |
| Hyperliquid ALGO perp | 約 4,541 万 ALGO (約 458 万 USD) | 0.000032 USD (約 3.2bp) | 価格は有効数字 5 桁・小数 6 桁まで / 数量 1 ALGO / 最大レバレッジ 5 倍 |
| Coinbase 現物 ALGO-USD | 約 3,622 万 ALGO | 0.0001 USD | 価格 0.00001 / 数量 0.1 |
| OKX 現物 ALGO-USDT | 約 2,912 万 ALGO (約 294 万 USDT) | 0.00005 USDT | 未取得 |

- 取得時の価格は約 0.099 ドル。24 時間は金曜 10 時〜土曜 10 時 (UTC)。
- **Binance 現物は刻みが粗い。** 0.0001 USDT 刻みで、今の値段では 1 刻み約 10bp。先物は刻みが 10 分の 1。
- 建玉: Binance 先物 約 1.64 億 ALGO (約 1,620 万ドル)、Bybit 約 1.28 億 ALGO (約 1,270 万ドル)、Hyperliquid 約 4,942 万 ALGO (約 490 万ドル)。
- Hyperliquid の板の上位 20 段の合計は、買い約 1.6 万ドル、売り約 0.7 万ドル (1 回の取得)。とても薄い。
- Binance では先物の代金が現物の約 7 倍。
- Binance 現物 ALGOUSDT の直近 30 日の平均は 1 日あたり約 807 万 USDT (12 月初めの急騰で膨らんでいる)。直近 90 日では平日が平均 546 万、土日が 553 万 USDT。急騰の 12-05 が土曜だったので土日が多めに出ている。
- 国内: bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade の公開 API に円建ての組は無い (2026-12-12 10:16 UTC)。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/openInterest`・`/futures/data/openInterestHist`、Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`、OKX `https://www.okx.com/api/v5/market/ticker`、Coinbase Exchange `https://api.exchange.coinbase.com/products/ALGO-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`l2Book`)

## 値動きの癖 (実測)

Binance 現物 ALGOUSDT の日足終値 (UTC 0 時区切り、2025-12-11〜2026-12-11、366 本) から計算。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 138% | 9 日 | -0.45 | -0.77 |
| 直近 90 日 | 約 104% | 22 日 | -0.11 | -0.20 |
| 直近 365 日 | 約 81% | 67 日 | 0.34 | 0.58 |

- **直近 30・90 日の相関がマイナスなのは、12 月初めの数日のせい。** BTC が 12-03 に -10.3%、12-04 に -13.9% と急落した日に、ALGO は逆に上げた。365 日で見ると相関は 0.34 でプラス (この数日を除いた計算はしていない)。12 月初めの数日がこの先も効くので、30・90 日の数字はしばらく当てにならない。
- 直近 365 日の高値は 0.1456 USDT (2026-01-06)、安値は 0.0692 USDT (2026-11-21)。期間の始めから終わりで -21.2%。BTC (-49%) よりは下げが小さい。
- 大きく動いた日: 2026-12-05 に +24.1% (BTC -5.3%)、2026-12-03 に +18.2% (BTC -10.3%)、2026-04-03 に +15.8% (BTC +0.1%。理由は未確認)、2026-02-05 に -14.3% (BTC -14.0%)、2026-12-08 に -12.3% (BTC -0.2%)。
- 2025-10-10 の市場全体の急落では、終値で -20.4%、日中の安値は前日比 -54.6% (Binance 現物)。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 3.89%、土日 3.69%。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (Hyperliquid は 1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (Hyperliquid は 2026-09-13 11:00〜2026-12-12 10:00 UTC の 2,160 回、Binance は 2026-09-13 16:00〜2026-12-12 08:00 UTC の 270 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | 0.00011% | 約 0.9% | 25% |
| | 直近 30 日 | -0.00128% | 約 -11.2% | 48% |
| | 直近 7 日 | -0.00324% | 約 -28.4% | 67% |
| Binance 先物 (8 時間ごと) | 直近 90 日 | -0.00076% | 約 -0.8% | 39% |
| | 直近 30 日 | -0.00987% | 約 -10.8% | 63% |
| | 直近 7 日 | -0.02802% | 約 -30.7% | 95% |

- **12 月の急騰のあと、売りが大きく払っている。** 直近 7 日は Binance で年率 -31%、Hyperliquid で -28%。上げに逆らって売る持ち高が多い。
- Hyperliquid は全体の 66% の時間が、ちょうど 0.00125%/時 (金利分だけ)。90 日の最大は +0.0085%/時、最小は -0.0250%/時。
- Binance の上下限は 1 回あたり ±2% (`fundingInfo`)。90 日の最小は -0.0810%/回。Bybit は上下限が ±0.33% (`instruments-info`)。
- Bybit 先物 (8 時間ごと) は直近 90 日の平均が年率約 3.7%、直近 7 日は年率約 -3.4%。Binance や Hyperliquid ほど沈んでいない。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`、Bybit `GET https://api.bybit.com/v5/market/funding/history`

## bot で扱うときの注意

- **話題で急に動く。** 12-03〜12-05 のように、BTC と逆向きに 1 日 +10〜25% 動くことがある。「量子」の話題は政府や大手企業の発表で再燃しうる (推測)。
- **BTC で隠せない。** 30・90 日の相関はマイナス、365 日でも 0.34。BTC と逆に持っても値動きはほとんど消えない。
- **財団の売りは規則で決まっている。** 1 日の上限と、急落時の自動停止がある。売却のアドレスは公開されているので、チェーン上で動きを追える (このページでは追っていない)。
- **Binance 現物は 1 刻み約 10bp。** 刻みの粗さがそのまま費用。先物は 1bp。
- **Hyperliquid は板が薄い。** 上位 20 段で片側 1〜2 万ドル。最大レバレッジ 5 倍。
- **funding の符号がいまは逆。** 直近 7 日は売りが年率 30% 前後払っている。売りで持つと費用、買いで持つと受け取りになる。急騰のあとの一時的なものかは分からない。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 6) 桁まで。今の値段では 0.000001 ドル刻み。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance と Bybit は 5 USDT 以上。

## 出典

一次情報 (すべて 2026-12-12 に確認):

- https://algorand.co/hubfs/Algorand%20Transparency%20Report%20Q1-2026.pdf (財団の保有・売却・売り方の規則)
- https://algorand.co/hubfs/Website%20-%20Archive%20files/Long%20Term%20Algo%20Dynamics.pdf (総量 100 億と配り方。検索結果の要約で確認し、本文は取得していない)
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size

二次情報 (2026-12-12 に確認):

- https://decrypt.co/384463/algorand-rallies-double-digits-as-fears-of-ai-threat-to-encryption-rattle-crypto (12-03 の急騰と理由)
- https://aljazeera.com/economy/2026/12/3/tech-giants-urge-shift-to-post-quantum-encryption-after-us-govt-warning (NSA の呼びかけと 8 社の共同声明)
- https://www.kucoin.com/news/flash/algorand-and-near-introduce-quantum-resistant-accounts (12-01 の Pera の口座。検索結果の要約で確認)
- Bitcoin.com の ALGO の解説ページ (Q2 の売却量。検索結果の要約で確認)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (流通量)

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages7.py`、建玉と 12 月初めの 4 時間足・建玉・funding の推移は `--addon`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (ALGOUSDT と BTCUSDT の日足 366 本、4 時間足、出来事の日の日足)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/fundingRate`、`/fundingInfo`、`/openInterest`、`https://fapi.binance.com/futures/data/openInterestHist`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Bybit: `https://api.bybit.com/v5/market/tickers`、`/instruments-info`、`/funding/history`
- OKX: `https://www.okx.com/api/v5/market/ticker`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/ALGO-USD`、`/stats`、`/ticker`
- Algorand の公開ノード: `https://mainnet-api.algonode.cloud/v2/ledger/supply`
- 国内: bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade の銘柄一覧

## 検証

2026-12-15: 別の目で確認。書いた担当とは別のスクリプト (`scripts/coin_verify_2026_12_15.py`、2026-12-15 10:39 UTC ごろ取得) と公開 API で測り直した。
- 合っていた: 直近 365 日のボラ約 83%・相関 0.33・ベータ 0.57、365 日の高値 0.1456 (2026-01-06)・安値 0.0692 (2026-11-21)・騰落 −21.2% (2025-12-11〜2026-12-11)、12-02〜12-11 の日ごとの騰落率と 12-05・12-11 の終値、大きく動いた日 (04-03・02-05・2025-10-10) の騰落率と日中の値、Binance の上下限 ±2%、Binance 現物の刻み 0.0001・先物 0.00001、Hyperliquid の szDecimals 0・最大 5 倍、Algorand の公開ノードの `online-money` 約 20.3 億・`total-money` 約 98.4 億、CoinGecko の流通 約 90.9 億・上限 100 億、Upbit・Bithumb にあること、国内 5 社に無いこと。
- 直したところは無い。funding の 90 日は Hyperliquid 年率約 −0.3%・Binance 約 −1.5% と、12-12 の値 (+0.9%・−0.8%) より下がっているが、取得の時点の差 (急騰のあとのマイナスが続いた分)。
- 確かめていない: 財団の報告書の数字 (保有・売却・売り方の規則)、NSA の呼びかけと急騰の理由、量子耐性の移行の進み具合 (文書・記事を開き直していない)。板・出来高の表 (1 回の取得)。

