# HYPE (Hyperliquid)

確認日: 2026-12-10 (実測値はすべて 2026-12-09 21:51〜21:55 UTC ごろに取得。日本時間では 2026-12-10 06:51〜06:55)。2026-12-15 に追記 (「2026-12-15 追記」と書いた箇所。その実測値は 2026-12-14 22:17〜22:24 UTC ごろ、日本時間 12-15 07:17〜07:24 に取得)

## ひとことで

- Hyperliquid (取引所を兼ねた専用チェーン) の自前の通貨。いちばん売買されているのは Hyperliquid 自身の無期限先物 (perp) と Binance の先物で、Binance の現物は 2026-09 下旬からと新しい。
- BTC との連動は弱めで (日足の相関 0.45〜0.53)、独自の材料で動く。直近 1 年は 1 日に 5% 超動いた日が 85 日あった (BTC は 19 日)。
- Hyperliquid の perp の funding は、BTC と同じく平常時は「買い持ちが 1 時間に 0.00125% 払う」に張り付く (90 日の 74%)。
- **2026-12-15 追記:** 上限は 10 億 HYPE。手数料で買われた HYPE をためる口座 (Assistance Fund) に約 5,030 万 HYPE があり、公式文書はこれを「焼却済み」と扱う。ステーキングは約 4.35 億 HYPE で、その 44% は財団のバリデーター 4 つ。2025-10-10 の急落では、同じ HYPE の先物でも Hyperliquid は日中 −28%、Binance は −52% と下ひげの深さが倍違った (実測)。

## 何のための通貨か

- Hyperliquid のチェーンでステーキングに使う。仕組みは委任型のプルーフ・オブ・ステーク (PoS) で、ステーキングは HyperCore (取引の仕組みが載っている層) の中で行う。[Hyperliquid Docs: Staking](https://hyperliquid.gitbook.io/hyperliquid-docs/hypercore/staking)
- バリデーターになるには自分で 10,000 HYPE を預ける必要がある。ステーキングの報酬は、将来の発行分としてとってある枠から出る。[Hyperliquid Docs: Staking](https://hyperliquid.gitbook.io/hyperliquid-docs/hypercore/staking)
- 委任には 1 日のロックがあり、ステーキング口座から現物口座に戻すには 7 日の待ちがある。すぐ売りたいときに出せない。[Hyperliquid Docs: Staking](https://hyperliquid.gitbook.io/hyperliquid-docs/hypercore/staking)
- 発行の上限、始まった日、HyperEVM のガス代に使うこと、手数料の割引、手数料での買い戻しの仕組みは、このページでは一次情報で確かめていない (未確認)。

### 供給・買い戻し・ステーキングのいま (2026-12-15 追記)

取得は 2026-12-14 22:17〜22:24 UTC (日本時間 12-15 07:17〜07:24)。BTC は約 46,300 ドルで、12-03・12-04 の急落の 10 日後。上で未確認としていた「上限」「始まった日」「手数料の割引」「買い戻し」を埋めた。HyperEVM のガス代に使う点は、今回も公式文書では確かめていない (**未確認**)。

供給 (Hyperliquid の公開 API `tokenDetails`):

| 項目 | 量 | 総量に対して |
|---|---|---|
| 上限 (`maxSupply`) | 10 億 HYPE | — |
| 総量 (`totalSupply`) | 約 9.986 億 | 100% |
| これから出す分 (`futureEmissions`) | 約 4.091 億 | 41.0% |
| 流通していない口座 (1 つ目、`0x43e9…a251`) | 約 2.386 億 | 23.9% |
| Assistance Fund (`0xfefe…fefe`) | 約 0.503 億 | 5.0% |
| 流通 (`circulatingSupply`) | 約 3.006 億 | 30.1% |

- トークンができたのは **2024-11-29** (`deployTime`)。
- **流通の数え方は出どころで違う。** CoinGecko (二次情報) の流通は約 2.375 億 HYPE (時価総額 約 146 億ドル、10 位。上限で数えた額は約 583 億ドル)。API の 3.006 億とは約 6,300 万違う。どちらが何を除いているかは確かめていない (**未確認**)。
- 最初の配分は、報道では「配布 31% / これからの発行と報酬 38.888% / 中核の貢献者 23.8% / 財団 6% / 助成 0.3% / HIP-2 0.012%」(二次情報。[eco.com の解説](https://eco.com/support/en/articles/15039718) ほか複数の記事で同じ数字。検索結果の要約で確認、公式の文面は見つけられなかった)。上の表の「流通していない口座」の 23.9% は、中核の貢献者の 23.8% と大きさが合う (推測。口座の持ち主は確かめていない)。貢献者の分の解除の日付は [[銘柄の特徴の比較]] (毎月 6 日、量は報道で幅がある)。

買い戻し (Assistance Fund):

- **手数料は全部コミュニティ側に回る。** 公式文書は「手数料はすべて HLP・Assistance Fund・(銘柄を作った) デプロイヤーに向かう」と書く。Assistance Fund は「取引の手数料を、L1 の処理の一部として自動で HYPE に換える」口座で、アドレスは `0xfefe…fefe`。**「Assistance Fund の HYPE は焼却され、流通量と総量から永久に除かれる」** ともある。[Hyperliquid Docs: Fees](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees)
- **残高は 50,273,356 HYPE** (`spotClearinghouseState`。取得時の値段で約 31 億ドル)。API の取得額の欄 (`entryNtl`) は約 15.2 億ドルで、1 枚あたり約 30.3 ドルで買ってきた計算。
- 2025-12 に、この口座の HYPE (当時 約 3,750 万) を「焼却済み」と認める投票をバリデーターが行い、賛成約 85% で通った。口座から動かす取引はしていない (報道。[The Block](https://www.theblock.co/news/defi/2025-12-17-hyper-foundation-proposes-removing-1-billion-hype-tokens-from-circulating-supply-by-zeroing-out-hyperliquids-assistance-fund-383091)、[crypto.news](https://crypto.news/hyper-foundation-confirms-hype-burn-as-validators-back-assistance-fund-vote/)。検索結果の要約で確認)。
  - API の `totalSupply` (約 9.986 億) には、この口座の分がまだ入っている。「総量」を使う計算では、引くかどうかを決めておく。
  - 報道の 3,750 万 (2025-12) からいまの 5,027 万まで、約 1 年で約 1,280 万 HYPE 増えた。月に 100 万 HYPE 前後を市場から買っている計算 (推測。2 点の差だけで、月ごとの量は測っていない)。

ステーキング (公開 API `validatorSummaries`):

- **預けられているのは約 4.351 億 HYPE** (総量の 43.6%)。バリデーターは 35 (動いているのは 27)。
- **上位に偏る。** 上位 5 つで 53%。「Hyper Foundation 1〜4」の 4 つだけで約 1.924 億 HYPE (預け入れ全体の 44%)。
- 表示されている見込みの利回りは年 約 2.2% (`predictedApr`)。
- **預ける理由は利回りだけではない。** 預けた量で取引の手数料が 5〜40% 引かれる (10 HYPE 超で 5%、50 万 HYPE 超で 40%。上の Fees。表は [[Hyperliquid]])。HIP-3 (自分で perp の市場を作る仕組み) のデプロイヤーは 50 万 HYPE を預け続ける必要があり、質が悪いとバリデーターの投票で削られる ([Hyperliquid Docs: HIP-3](https://hyperliquid.gitbook.io/hyperliquid-docs/hyperliquid-improvement-proposals-hips/hip-3-builder-deployed-perpetuals))。
- 預け入れの量 (4.351 億) は API の「流通」(3.006 億) より多い。流通に数えられていない分も預けられている、ということになる。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Hyperliquid HYPE perp | 約 712 万 HYPE (約 4.4 億 USD) | 0.001 USD (約 0.16bp) | 価格は有効数字 5 桁・小数 4 桁まで (今の値段では 0.001) / 数量 0.01 HYPE / 最大レバレッジ 10 倍 |
| Binance 先物 HYPEUSDT | 約 1,008 万 HYPE (約 6.2 億 USDT) | 0.001 USDT | 価格 0.001 / 数量 0.01 / 最小約定代金 5 USDT |
| Hyperliquid 現物 HYPE/USDC | 約 7,660 万 USDC | 未取得 | 未確認 |
| Binance 現物 HYPEUSDT | 約 68.5 万 HYPE (約 4,270 万 USDT) | 0.01 USDT | 価格 0.01 / 数量 0.001 / 最小約定代金 5 USDT |
| Coinbase 現物 HYPE-USD | 約 91 万 HYPE | 0.01 USD | 価格 0.01 / 数量 0.001 |

- 取得時の価格は約 63 ドル。
- Hyperliquid の HYPE perp の建玉は約 1,858 万 HYPE (約 11.7 億ドル)。板の上位 20 段の合計は 2 回の取得で「買い 17 万 / 売り 13 万ドル」と「買い 0.2 万 / 売り 26 万ドル」で、1 段目の厚さは数秒で大きく変わる。
- Hyperliquid の現物には HYPE/USDT0 (24h 約 4 万ドル) と HYPE/USDH (24h ほぼ 0) もあるが、ほとんど売買されていない。USDH は 2026-05 に終了が決まり、USDC への切り替えが進んでいる (報道、[[ステーブルコインの比較]])。
- 出来高は先物が中心。Binance では先物の代金が現物の約 15 倍。
- Binance 先物 HYPEUSDT の直近 30 日の平均は 1 日あたり約 6.9 億 USDT。直近 90 日では平日が平均 7.5 億、土日が 4.7 億 USDT で、週末は約 4 割薄い。
- 国内の取引所での扱いは未確認。 (2026-12-15 追記: 調べた 5 社の公開 API に無い。下の「ほかの場を足した表」)
- 出典 (公開 API): Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`spotMetaAndAssetCtxs`・`l2Book`)、Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Coinbase Exchange `https://api.exchange.coinbase.com/products/HYPE-USD`・`/stats`・`/ticker`

### ほかの場を足した表 (2026-12-15 追記)

取得は 2026-12-14 22:17〜22:24 UTC。価格は約 61.4 ドル。

| 場 | 24h の代金 | 建玉 | 刻み・最小・funding の間隔 |
|---|---|---|---|
| Binance 先物 HYPEUSDT | 約 4.6 億 USDT (約 744 万 HYPE) | 約 478 万 HYPE (約 2.94 億ドル) | 4 時間ごと (上の表) |
| Hyperliquid HYPE perp | 約 2.8 億ドル (約 453 万 HYPE) | **約 1,827 万 HYPE (約 11.2 億ドル)** | 1 時間ごと (上の表) |
| Bybit 先物 HYPEUSDT | 約 1.54 億 USDT | 約 1.88 億ドル | 価格 0.001 / 数量 0.01 HYPE / 最小 5 USDT / 最大 75 倍。**8 時間ごと** |
| OKX 先物 HYPE-USDT-SWAP | 約 244 万 HYPE (約 1.5 億ドル) | 約 8,520 万ドル | 価格 0.001 / 1 枚 = 0.1 HYPE、最小 1 枚 / 最大 50 倍。**8 時間ごと** |
| Binance 現物 HYPEUSDT | 約 6,280 万 USDT | — | (上の表) |
| Coinbase HYPE-USD | 約 54.3 万 HYPE (約 3,330 万ドル) | — | (上の表) |
| Bybit 現物 / OKX 現物 | 約 3,120 万 / 約 2,180 万 USDT | — | Bybit 現物は価格 0.001 / 数量 0.001 HYPE |
| Kraken HYPE/USD | 約 13.9 万 HYPE (約 850 万ドル) | — | 最良気配 61.41 / 61.42 |

- **建玉は Hyperliquid が飛びぬけて大きい。** 約 11.2 億ドルで、Binance (約 2.94 億)・Bybit (約 1.88 億)・OKX (約 0.85 億) を足した額の約 2 倍。1 日の代金は Binance 先物のほうが多い。
- **中値から ±0.1% の中にある指値の合計 (1 回の取得):** Binance 先物は買い 約 20 万 / 売り 約 17 万ドル、Binance 現物は 約 8.7 万 / 約 20 万ドル、Hyperliquid は 約 3.3 万 / 約 17 万ドル (API が返す片側 20 段の中での値。上で書いたとおり、Hyperliquid の板の片側は数秒で大きく変わる)。
- **上で未確認だった国内の扱い:** 調べた 5 社 (bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade) の公開 API に HYPE は無い。
- 出典 (公開 API): Binance 先物 `/fapi/v1/ticker/24hr`・`/openInterest`・`/depth`、Bybit `/v5/market/tickers`・`/instruments-info`、OKX `/api/v5/market/ticker`・`/public/open-interest`・`/public/instruments`・`/public/funding-rate`、Kraken `/0/public/Ticker`、Coinbase `/products/HYPE-USD/stats`、Hyperliquid `metaAndAssetCtxs`・`l2Book`、国内 5 社の銘柄一覧

## 値動きの癖 (実測)

Binance 先物 HYPEUSDT の日足終値 (UTC 0 時区切り、2025-12-08〜2026-12-08) から計算。Binance 現物は 2026-09-24 からしかないので、先物を使った。BTC との比較も同じ場の先物 BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 82% | 9 日 | 0.53 | 0.56 |
| 直近 90 日 | 約 72% | 16 日 | 0.46 | 0.61 |
| 直近 365 日 | 約 88% | 85 日 | 0.45 | 0.84 |

- 直近 365 日の高値は 98.06 USDT (2026-09-23)、安値は 20.48 USDT (2026-01-21)。期間の始めから終わりで +101%。同じ期間に BTC は高値から半値以下になっており ([[BTC]])、向きがまったく違う。
- 大きく動いた日: 2026-01-27 に +23.5% (BTC は +1.0%)、2026-08-19 に +19.3% (この日は BTC も +7.1%)、2026-06-04 に -13.6% (BTC は -0.4%)。BTC がほとんど動かない日に 10% 以上動くことがある。
- 一方、BTC が大きく下げた日にはつられて下げる (例: 2026-11-14 に HYPE -10.3%、BTC -6.1%。いずれも Binance 現物)。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 3.0%、土日 2.3%。

### 上場からの値動きと過去の出来事 (2026-12-15 追記)

Hyperliquid の HYPE perp の日足 (公開 API で取れる最初の足は 2024-12-05、始値 13.207)。騰落率は終値どうし、「日中」は前日の終値から見たその日の安値・高値。かっこ内は同じ日の BTC (Binance 現物)。

- **安値は 9.3061 (2025-04-07)、高値は 97.999 (2026-09-23)。** 年ごとの騰落率は 2025 年 +6%、2026 年は 12-14 まで +141%。

| 日付 (UTC) | 出来事 | HYPE | 出典 |
|---|---|---|---|
| 2025-03-26 | JELLY の件。バリデーターが投票で銘柄を外し、建玉を強制決済した ([[Hyperliquid]]) | −12.2% (−0.6%)。日中の安値 −22.1% | 値動きは実測 |
| 2025-10-10 | 市場全体の急落。Hyperliquid で初めてクロス証拠金の ADL が発動 ([[Hyperliquid]]) | −15.0% (−7.3%)。日中の安値 **−27.7%**。Binance 先物では **−52.2%** | 実測 (下) |
| 2025-12 | Assistance Fund の HYPE を焼却済みと認める投票 (上) | 測っていない | — |
| 2026-01-27 | HIP-3 の市場 (銀などの商品 perp) の建玉と出来高が記録的に増えた、と報じられた | **+23.6% (+1.0%)** | [Cointelegraph](https://cointelegraph.com/markets/hype-price-soars-58-percent-exploding-commodities-trading-hyperliquid)、[CoinGape](https://coingape.com/hype-token-jumps-24-as-hyperliquid-hip-3-sees-record-793m-open-interest) (二次。検索結果の要約で確認) |
| 2026-05-12 | 米国の現物 ETF の取引が始まった日 ([[銘柄の特徴の比較]]) | −4.1% (−1.5%) | 値動きは実測 |
| 2026-06-04 | 理由は探したが見つからなかった (**未確認**) | −13.6% (−0.4%) | 実測 |
| 2026-12-03・04 | 市場全体の急落 | +1.7% (−10.3%)、−5.6% (−13.9%)。どちらの日も日中の安値は −11% 台 | 実測 |

- **Hyperliquid 自身の事故の日に下げる。** JELLY の件の日は、BTC が −0.6% の日に −12.2%。Hyperliquid の評判に関わる出来事が、そのまま HYPE の値段に出た例。
- **Hyperliquid の出来高の話で上げる。** 2026-01-27 は、暗号資産ではなく商品 perp の売買が増えたという話で +23.6%。手数料が増えると買い戻しが増える、という見方と合う (推測)。
- **同じ銘柄でも、場で下ひげの深さが倍違った。** 2025-10-10 の安値は、Hyperliquid の perp で 31.8 (前日の終値から −27.7%)、Binance 先物で 21.029 (−52.2%、1 分足で 21:21 UTC)。終値はどちらも −14〜−15%。建玉の大きい Hyperliquid のほうが浅かった。Binance の逆指値や清算は、Hyperliquid では付かなかった値で起きたことになる。
- 2026-12-03 は BTC が −10.3% の日に +1.7% で引けた。ただし日中は一時 −11% まで下げている。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (1 時間ごと、金利は 8 時間あたり 0.01% 固定)。[Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

実測 (2026-09-10 22:00〜2026-12-09 21:00 UTC。Hyperliquid は 2,160 回、Binance は 540 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | 0.00116% | 約 10.2% | 9% |
| | 直近 30 日 | 0.00103% | 約 9.0% | 10% |
| | 直近 7 日 | 0.00117% | 約 10.2% | 9% |
| Binance 先物 (4 時間ごと) | 直近 90 日 | 0.00317% | 約 6.9% | 15% |
| | 直近 30 日 | 0.00338% | 約 7.4% | 11% |
| | 直近 7 日 | 0.00277% | 約 6.1% | 21% |

- Hyperliquid は全体の 74% の時間が、ちょうど 0.00125%/時 (金利分だけ。年率約 11%)。90 日の最大は +0.0217%/時、最小は -0.0097%/時。
- Binance の HYPEUSDT は 4 時間ごとの受け払い (`fundingInfo` の `fundingIntervalHours` が 4)。上下限は 1 回あたり ±2%。90 日の最大は 0.005%/回 (= 8 時間 0.01% の金利分を 4 時間に直した値) で、それより上には振れていない。
- 両方の場で買い持ちが払う側が多いが、Hyperliquid の方が年率で 3 ポイントほど高い。
- 年率換算は単純に (1 年の回数) を掛けただけ。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`

### Bybit を足した比較 (2026-12-15 追記)

実測 (2026-09-15〜2026-12-14 の 90 日、Bybit は 8 時間ごとで 270 回)。年率は「期間の率の合計 ÷ 日数 × 365」。

| 場 | 直近 90 日 (年率 / マイナスの割合) | 直近 30 日 | 直近 7 日 |
|---|---|---|---|
| Bybit 先物 (8 時間ごと) | +4.1% / 24% | +4.1% / 23% | +4.2% / 29% |

- **高い順に Hyperliquid (約 10%) > Binance (約 7%) > Bybit (約 4%)。** 買い持ちが払う向きは 3 つとも同じ。建玉がいちばん大きい Hyperliquid がいちばん高い。
- **間隔が 3 通りある。** Hyperliquid 1 時間、Binance 4 時間、Bybit と OKX は 8 時間。上下限は Bybit ±0.63%、OKX ±1% (8 時間ごとの 1 回あたり)。
- 場どうしの差の比べ方は [[fundingの比較]]。
- 出典: Bybit `/v5/market/funding/history`・`/instruments-info`、OKX `/api/v5/public/funding-rate`

## bot で扱うときの注意

- **Hyperliquid 自身の通貨。** Hyperliquid の不具合・障害・規制の話は、HYPE の値段と Hyperliquid での売買のしやすさに同時に効く (推測。実測していない)。Hyperliquid で HYPE を証拠金代わりに持つ、HYPE で稼いで HYPE で持つ、のように偏りが重なりやすい。
- **BTC で隠せない。** 相関が 0.5 前後なので、BTC と逆に持って値動きを消すつもりでも半分ほどしか消えない。
- **最大レバレッジは 10 倍** (Hyperliquid、公開 API `meta` の値)。BTC の 40 倍より低い。
- **場ごとに funding の間隔が違う。** Hyperliquid は 1 時間、Binance は 4 時間。比べるときは 1 時間あたりか年率にそろえる。Binance の間隔は銘柄ごとに変わることがあるので `fundingInfo` を見る。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 4) 桁まで。今の値段 (約 63 ドル) では 0.001 ドル刻み。100 ドルを超えると 0.01 ドル刻みに変わる。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最小注文。** Hyperliquid は 1 件 10 ドル以上 ([[BTC]] 参照)、Binance 先物は 5 USDT 以上。
- **データの長さ。** Binance 現物の日足は 2026-09-24 からしかない。長い期間を見るときは先物か Hyperliquid の足を使う。
- **荒れ方。** 1 年で 5% 超の日が 85 日 (約 4 日に 1 日)。BTC 用の損切り幅をそのまま使わない。

### 2026-12-15 追記

- **値段を決めているのは Hyperliquid の板。** 建玉は Hyperliquid がほかの 3 つの合計の約 2 倍。急落のときも Hyperliquid のほうが下ひげが浅かった (2025-10-10)。Binance や Bybit の HYPE 先物で逆指値を置くと、Hyperliquid では付かなかった値で約定することがある。
- **買い戻しは毎日の買い手、解除は毎月の売り手。** 手数料で HYPE を買う口座 (約 5,030 万 HYPE) があり、貢献者の分の解除は毎月ある ([[銘柄の特徴の比較]])。どちらも量は Hyperliquid の出来高や解除の実績で変わり、このページでは月ごとには測っていない (**未確認**)。
- **「流通量」「総量」は出どころで違う。** API の流通 約 3.0 億、CoinGecko 約 2.4 億。総量から Assistance Fund の分を引くかどうかでも変わる。時価総額を使う計算は、どの数字かを固定する。
- **入出金は 2 つの層がある。** HYPE は HyperCore (取引の層) と HyperEVM の両方にある。Bitget の公開 API では HyperEVM だけ (入金 30 承認、出金の手数料 約 0.016 HYPE)。KuCoin は HyperEVM (60 承認、手数料 0.025 HYPE) と HyperCore 側 (出金だけ、入金は止まっている) の 2 つ (2026-12-14)。取引所がどちらの層のアドレスを出しているかを確かめてから送る。Binance・Bybit・OKX の値は鍵が要るので見ていない。
- **ステーキングした HYPE はすぐ売れない。** 委任のロック 1 日 + 現物口座に戻す待ち 7 日 (上の Staking)。手数料の割引を取るために預けた分は、急落のときに 1 週間動かせない。
- **funding の間隔は場で 1・4・8 時間と違う** (上の表)。場をまたぐときは年率にそろえる。
- **国内の取引所には無い** (調べた 5 社)。

## 出典

一次情報 (すべて 2026-12-10 に確認):

- https://hyperliquid.gitbook.io/hyperliquid-docs/hypercore/staking
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages3.py`):

- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`spotMetaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Binance 現物: `https://data-api.binance.vision/api/v3/klines`、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/klines` (日足 366 本)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/fundingRate`、`/fundingInfo`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/HYPE-USD`、`/stats`、`/ticker`

### 2026-12-15 の追記の出典

一次情報 (2026-12-15 に確認):

- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees (手数料の行き先、Assistance Fund のアドレスと焼却、ステーキングの割引の段)
- https://hyperliquid.gitbook.io/hyperliquid-docs/hyperliquid-improvement-proposals-hips/hip-3-builder-deployed-perpetuals (デプロイヤーの 50 万 HYPE の預け入れ、7 日の解除待ちの間も削られうる)
- Hyperliquid の公開 API `POST https://api.hyperliquid.xyz/info`: `spotMeta`・`tokenDetails` (供給)、`spotClearinghouseState` (Assistance Fund の残高)、`validatorSummaries` (預け入れ)

二次情報 (2026-12-15 に確認。どれも検索結果の要約で確認し、本文は読んでいない):

- https://eco.com/support/en/articles/15039718 ほか (最初の配分)
- https://www.theblock.co/news/defi/2025-12-17-hyper-foundation-proposes-removing-1-billion-hype-tokens-from-circulating-supply-by-zeroing-out-hyperliquids-assistance-fund-383091 、https://crypto.news/hyper-foundation-confirms-hype-burn-as-validators-back-assistance-fund-vote/ (2025-12 の投票)
- https://cointelegraph.com/markets/hype-price-soars-58-percent-exploding-commodities-trading-hyperliquid 、https://coingape.com/hype-token-jumps-24-as-hyperliquid-hip-3-sees-record-793m-open-interest (2026-01-27 の上げ)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (流通量・時価総額)

実測に使った公開 API (読み取りだけ、認証なし、2026-12-14 22:17〜22:24 UTC。スクリプトは `scripts/` にまだ置いていない):

- Hyperliquid: `candleSnapshot` (HYPE perp の日足、2024-12-05 から全部)、`metaAndAssetCtxs`、`l2Book`
- Binance 先物: `/fapi/v1/klines` (日足と 2025-10-10 の 1 分足)、`/ticker/24hr`・`/openInterest`・`/depth`。Binance 現物の BTCUSDT の日足 (同じ日の BTC)
- Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`・`/funding/history`、OKX `https://www.okx.com/api/v5/market/ticker`・`/public/open-interest`・`/public/instruments`・`/public/funding-rate`、Kraken `https://api.kraken.com/0/public/Ticker`、Coinbase `https://api.exchange.coinbase.com/products/HYPE-USD/stats`
- 入出金: Bitget `https://api.bitget.com/api/v2/spot/public/coins`、KuCoin `https://api.kucoin.com/api/v3/currencies/HYPE`
- 国内 5 社 (bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade) の銘柄一覧

## 検証

2026-12-10 (別の担当が数字・日付・記述を出典と公開 API で照合。指摘のあった点は直した)
