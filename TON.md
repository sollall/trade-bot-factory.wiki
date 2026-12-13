# TON (Toncoin。2026-06 から名前は Gram、ティッカーは GRAM)

確認日: 2026-12-14 (実測値はすべて 2026-12-13 15:41 UTC ごろから数分で取得。日本時間では 2026-12-14 00:41 ごろ。BTC が 12-03 に -10.3%、12-04 に -13.9% と急落した 9 日後)

## ひとことで

- TON (The Open Network) というチェーンの通貨。手数料とステーキングに使う。**2026-06 に通貨の名前が Toncoin から Gram (GRAM) に変わった。** チェーンの名前は TON のまま。交換は要らないが、取引所の銘柄名は変わった (Binance は TONUSDT が止まり、2026-07-02 から GRAMUSDT)。
- 値段は Telegram と創業者 Pavel Durov の発表で動く。2024-08 の拘束で 3 日で -23%、2026-05 の「Telegram が TON を引き取る」発表で 4 日で約 2 倍。そのあと高値から -73%。
- **2027-02-21 に、止められている約 10.8 億 GRAM (発行量の約 20%) の期限が来る。** ほかに約 12.4 億 GRAM (約 23%) がロック用の契約に入っている (うち約 4.3 億は、もう解けていて引き出せる計算)。どちらもチェーン上で確かめた。
- ボラは年率 79〜110%、BTC との相関は 0.48〜0.63。板は細かくなく、Binance は現物も先物も 1 刻みが約 13bp。

## 何のための通貨か

- **手数料とステーキング。** TON の取引手数料は GRAM で払う。GRAM を預けた検証役 (バリデーター) がブロックを作る。[TON docs: Staking overview](https://docs.ton.org/llms/nodes/staking/overview/content.md)
- **名前の変更。** 2026-06-01 に Durov が「通貨の名前を Gram に戻す」と発表した。Gram は 2018 年の最初の白書での名前。移行は約 3 週間と説明された ([The Block 2026-06-01](https://www.theblock.co/news/ecosystems/2026-06-01-ton-revives-gram-token-brand-telegram-ceo-durov-network-returning-roots-403231)、二次情報)。公式文書もいまは GRAM と書いている (上の TON docs)。
  - 取引所での名前 (公開 API、2026-12-13): Binance・Bybit・OKX・Hyperliquid は GRAM。Coinbase は `TON-USD` のまま。Hyperliquid の `TON` は上場廃止の印が付いている。
  - Binance 現物の TONUSDT は 2026-06-30 が最後 (終値 1.600)、GRAMUSDT は 2026-07-02 から (始値 1.600)。枚数の付け替えは無い。1 時間足で見ると、TONUSDT の最後の足は 06-30 02:00 UTC 台、GRAMUSDT の最初の足は 07-02 08:00 UTC で、**止まっていたのは約 53 時間** (2026-12-14 の検証で足した)。OKX は 2026-06-17 に GRAM-USDT を始めている (`instruments` の `listTime`、OKX の告知)。
- **Telegram との関係。** もとは Telegram が計画したチェーン。いまは Telegram が前面に出ている。
  - 2026-04-09: 合意の仕組みの更新 (Catchain 2.0)。ブロックの間隔が約 2.5 秒から約 400ms に、確定は約 10 秒から約 1 秒に。[TON docs](https://docs.ton.org/llms/subsecond/content.md)
  - 2026-05-04: Durov が「手数料は 6 分の 1 になった」「Telegram が TON Foundation に代わって TON を引っぱる」「Telegram が最大の検証役になる」と発表 ([CoinDesk 2026-05-05](https://www.coindesk.com/tech/2026/05/05/ton-jumps-36-as-messaging-giant-telegram-to-take-control-of-network-push)、[Cointelegraph](https://cointelegraph.com/news/telegram-to-become-tons-largest-validator-durov-says)、二次情報)。
  - 2026-06-01: 上の名前の変更。Durov の 7 段階の計画 (「Make TON Great Again」) の 4 つ目とされ、残り 3 つは記事の時点で未公表。いまの進み具合は未確認。
  - Telegram の預け入れの量、TON Foundation のいまの役割は未確認 (Cointelegraph も「不明」と書いている)。
  - Telegram のアプリの中の財布は、公式文書で「Telegram Money (GRAM の標準の財布)」と呼ばれている ([TON docs の目次](https://docs.ton.org/llms.txt))。
- **供給。** 総量は約 53.0 億 GRAM、流通は約 29.25 億、時価総額は約 22.6 億ドル (CoinGecko、二次情報)。発行の上限は無い。新規発行の率と「手数料の半分を焼く」仕組みは、今日は公式文書で確かめられなかった (未確認。[[銘柄の特徴の比較]] に同じ記載がある)。
- **大口の保有 (チェーン上の実測、2026-12-13 15:42 UTC):**

| かたまり | 量 | 総量に対して | 中身 |
|---|---|---|---|
| 止められた口座 (チェーンの設定 44) | 約 10.81 億 GRAM (180 口座) | 約 20.4% | 初期の採掘で得たまま動いていなかった口座。2023-02 に検証役の投票で 48 か月止めた ([Blockworks](https://blockworks.co/news/ton-governance-votes-to-freeze-20-of-its-ton-supply)、二次情報)。**期限は 2027-02-21 06:00 UTC** |
| TON Believers Fund (ロック用の契約) | 約 12.39 億 GRAM | 約 23.4% | 保有者が自分で預けたロック。報道では約 13.17 億を預け、2025-10-12 から 3 年かけて毎月約 3,660 万ずつ解ける (二次情報。[crypto.news](https://crypto.news/ton-locks-up-25-of-token-supply-to-make-tokenomics-predictable/)、[Bitrue](https://www.bitrue.com/blog/gram-token-unlock)) |
| 検証役への預け入れ | 約 6.93 億 GRAM (384 役) | 約 13.1% | 上位 10 役で 4.3%。1 役の上限は 1,000 万 GRAM (設定 17) |

  - 上の 2 つで総量の約 44%。総量からこの 2 つを引くと約 29.8 億で、CoinGecko の流通 (約 29.25 億) とほぼ合う。
  - 止められた口座の数は報道では 171、期限は 09:00 UTC とされるが、チェーンの設定は 180 口座・06:00 UTC だった。180 のうち 171 は一度も使われていない口座 (`uninit`)。
  - 期限のあと、これらの口座が実際に動くかは分からない (もともと動いていなかった口座)。期限を延ばす提案があるかは未確認。
  - Believers Fund の残高は、預け入れより約 0.79 億しか減っていない。**解けた分の大半が、引き出されずに契約に残っている** (2026-12-14 の検証で、契約の値を読んで埋めた)。
    - 契約の `get_locker_data` (tonapi): 預け入れ 約 10.34 億 + 報酬 約 2.84 億 = **約 13.17 億** (報道の数字と合う)。預け入れの締め切り 2023-10-23、解除の開始 **2025-10-12 00:00 UTC**、解除の期間 1,080 日、1 回の間隔 30 日 (= 36 回)。
    - 36 回で均等に解けるなら 1 回 約 3,659 万。検証の時点で開始から 14 回ぶんの間隔が過ぎていて、解けた量は約 5.12 億の計算になる。実際に減ったのは約 0.79 億なので、**約 4.3 億 GRAM は「もう解けていて、いつでも引き出せる」状態** と読める。
    - この計算は契約の値からのもので、契約のコード (均等に解けるか、最初の解除が開始の日か 30 日後か) は読んでいない (未確認)。最後の動きは 2026-12-13 20:57 UTC で、引き出しは続いている。
  - 上場会社 TON Strategy の保有は [[銘柄の特徴の比較]] にある (このページでは確かめ直していない)。
- **チェーンの上のお金は小さい。** DeFi の預かり額は約 0.33 億ドル (DefiLlama `v2/chains`、2026-12-13)。ステーブルコインの量と DEX の出来高は [[チェーンの比較]]。
- **公式のブリッジは止まった。** Toncoin とトークンのブリッジは 2026-09-01 に通常の運用を終え、包んだトークンは裏付けが保証されなくなった ([TON Status](https://t.me/s/tonstatus) の 2026-12-12 の投稿)。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 先物 GRAMUSDT | 約 541 万 GRAM (約 420 万 USDT) | 0.001 USDT (約 13bp) | 価格 0.001 / 数量 0.1 / 最小約定代金 5 USDT |
| OKX 先物 GRAM-USDT-SWAP | 約 337 万 GRAM (OKX の `volCcy24h`) | 0.0001 USDT | 価格 0.0001 / 1 枚 = 1 GRAM / 最小 1 枚 (2026-12-14 に足した) |
| Binance 現物 GRAMUSDT | 約 222 万 GRAM (約 173 万 USDT) | 0.001 USDT (約 13bp) | 価格 0.001 / 数量 0.01 / 最小約定代金 5 USDT |
| Bybit 現物 GRAMUSDT | 約 210 万 GRAM (約 163 万 USDT) | 0.001 USDT | 価格 0.001 / 数量 0.01 / 最小 5 USDT |
| OKX 現物 GRAM-USDT | 約 201 万 GRAM (約 156 万 USDT) | 0.0003 USDT | 価格 0.0001 / 数量 0.001 / 最小 1 GRAM (2026-12-14 に足した) |
| Bybit 先物 GRAMUSDT | 約 195 万 GRAM (約 151 万 USDT) | 0.001 USDT | 価格 0.001 / 数量 0.1 / 最小 5 USDT |
| Hyperliquid GRAM perp | 約 79 万 GRAM (約 61 万 USD) | 0.0002 USD (約 2.7bp。数分前の取得では 1.4bp) | 価格は有効数字 5 桁・小数 6 桁まで (今の値段では 0.00001) / 数量 1 GRAM / 最大レバレッジ 5 倍 |
| Coinbase 現物 TON-USD | 約 15.7 万 GRAM | 0.0009 USD (約 12bp) | 価格 0.0001 / 数量 0.01 |

- 取得時の価格は約 0.774 ドル。
- 建玉: Bybit 先物 約 1,337 万 USDT、Binance 先物 約 1,107 万 GRAM (約 856 万 USDT)、Hyperliquid 約 926 万 GRAM (約 717 万ドル)。建玉は Bybit が Binance より大きい。
- **時価総額のわりに薄い。** 時価総額は約 22.6 億ドルあるが、Binance 先物の 1 日の代金は約 420 万 USDT。同じ日の OP (時価総額 約 1.4 億ドル) の先物は約 1,115 万 USDT だった ([[OP]])。
- **Binance は現物も先物も刻みが粗い。** 0.001 USDT は今の値段の約 13bp。気配の幅は刻み 1 つ分。
- Hyperliquid の板は上位 20 段の合計で買い 約 1.5 万 / 売り 約 1.7 万ドル (1 回の取得)。薄い。
- Binance 現物の直近 30 日の平均は 1 日あたり約 761 万 USDT。直近 90 日では平日が平均 991 万、土日が 857 万 USDT で、週末は約 14% 薄い。
- 国内: BitTrade に円建ての組がある (GRAM の名前)。bitFlyer・bitbank・GMO コイン・Coincheck には無い (公開 API、2026-12-13)。
- 出典 (公開 API): Binance `https://data-api.binance.vision/api/v3/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/klines`、Binance 先物 `https://fapi.binance.com/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/exchangeInfo`・`/openInterest`、Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`、OKX `https://www.okx.com/api/v5/market/ticker`、Coinbase Exchange `https://api.exchange.coinbase.com/products/TON-USD`・`/stats`・`/ticker`、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`l2Book`)

## 値動きの癖 (実測)

Binance 現物の日足終値 (UTC 0 時区切り、2025-12-12〜2026-12-12 の 366 本) から計算。2026-06-30 までは TONUSDT、2026-07-02 からは GRAMUSDT をつないだ。2026-07-01 は Binance に足が無く、前後の値段が同じ (1.600) なので、動かなかった 1 日として埋めた。BTC は同じ場の BTCUSDT。ボラティリティは対数収益率の標準偏差を 365 日換算。相関とベータは日々の騰落率で計算。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 | BTC との相関 | BTC に対するベータ |
|---|---|---|---|---|
| 直近 30 日 | 約 110% | 7 日 | 0.63 | 0.80 |
| 直近 90 日 | 約 84% | 17 日 | 0.57 | 0.81 |
| 直近 365 日 | 約 79% | 53 日 | 0.48 | 0.79 |

- **つなぎ目の扱い (2026-12-14 の検証で足した)。** Binance が止まっていた約 53 時間 (06-30 03:00 ごろ〜07-02 08:00 UTC) も、ほかの場は動いていた。Bybit 現物の日足の終値は 06-29 1.603 → 06-30 1.511 (-5.7%) → 07-01 1.561 (+3.3%) → 07-02 1.670 (+7.0%)。Binance をつないだ列では、この 3 日が「0%、0%、+4.3%」になる (3 日の合計は同じ)。5% を超えた日が 2 日ぶん隠れている。
  - 365 日の値への影響は小さい。06-30 と 07-01 の終値を Bybit の値に替えて計算すると、ボラ 79.3%、5% 超 55 日、相関 0.49、ベータ 0.81、騰落率は同じ -51.2%。07-01 を埋めずに飛ばしても 78.9%、0.48、0.79。**表の値 (約 79%、0.48、0.79) はどの扱いでもほぼ同じ** なので、埋めた扱いのままにした。
- 直近 30 日と 90 日の値は [[銘柄の特徴の比較]] (2026-12-12 取得) とほぼ同じ。あちらは GRAMUSDT だけを使ったので 365 日の欄が空いていた (2026-12-14 に、このページのつないだ値で埋めた)。
- 直近 365 日の高値は 2.907 USDT (2026-05-07)、安値は 0.626 USDT (2026-12-04)。期間の始めから終わりで -51.2%。高値からは -73%。
- 過去最高値は 8.25 ドル (2024-06、CoinGecko)。いまはそこから約 -91%。

過去の大きな出来事 (Binance 現物の日足、終値どうし。かっこ内は同じ日の BTC):

| 日付 (UTC) | 出来事 | GRAM (旧 TON) | 出典 |
|---|---|---|---|
| 2024-08-24 | Durov がパリ近郊の空港で拘束された | -11.5% (+0.2%)。日中の安値は前日比 -18.6% | [TechCrunch](https://techcrunch.com/2025/03/17/telegram-founder-pavel-durov-allowed-to-leave-france) (二次) |
| 2024-08-25・26 | 拘束が続く | -2.6% (+0.1%)、-11.1% (-2.2%)。08-23 の終値から 3 日で -23.4% (BTC は -1.9%) | |
| 2024-08-27・28 | 08-28 に訴追され、国外に出ない条件で釈放。同じ時期にチェーンが停止 (下) | +6.0% (-5.4%)、+1.5% (-0.6%) | 同上 |
| 2025-10-10 | 市場全体の急落 | -25.1% (-7.3%)。日中の安値は前日比 **-79.8%** (BTC は -16.2%) | |
| 2026-05-04〜07 | Telegram が TON を引き取るという発表 | +22.2%、+18.1%、+25.7%、+10.6%。4 日で約 2.0 倍 (1.353 → 2.714)。BTC は 4 日とも ±2% 以内 | CoinDesk (上) |
| 2026-06-01 | Gram への名前の変更の発表 | +10.5% (-3.1%)。日中の高値は +20.4%。翌日 -5.8% (-6.5%) | The Block (上) |
| 2026-06-04 | 理由は未確認 | -12.9% (-0.4%) | |
| 2026-12-03・04 | 市場全体の急落 | -6.9% (-10.3%)、-20.5% (-13.9%)。12-04 の日中の安値は前日比 -27.6% | |

- **拘束のあと。** Durov は 2025-03 に一時の出国を認められ、2025-11-10 付の決定で出国の禁止が解かれた。捜査そのものは続いていると報じられている (二次情報。[Cointelegraph](https://cointelegraph.com/news/telegram-founder-pavel-durov-leaves-france)、[Bloomberg Law](https://news.bloomberglaw.com/bankruptcy-law/telegram-ceos-french-travel-ban-fully-lifted-by-investigators))。これらの日の値動きは測っていない。
- **急落のときの下ひげが深い。** 2025-10-10 は終値で -25% だが、日中は一時 -80% まで付けた。
- 直近 90 日の平均の動き (終値どうしの騰落率の絶対値) は、平日 3.2%、土日 2.7%。

チェーンの停止の履歴:

| 日付 (UTC) | 何が起きたか | 長さ | その日の値動き | 出典 |
|---|---|---|---|---|
| 2024-08-27〜28 | ブロックが作られなくなった。2 回。公式の説明は「異常な負荷で、一部の検証役が古い取引を消せず、合意が崩れた」。DOGS (ミームコイン) の配布の直後。Binance と Bybit が入出金を止めた | 1 回は 08-27 22:11 UTC ごろから 6 時間超 (The Block)。もう 1 回の時刻と長さは未確認 (報道で順番と長さが食い違う) | 08-27 +6.0%、08-28 +1.5% | [The Block](https://www.theblock.co/news/ecosystems/2024-08-28-ton-blockchain-now-down-six-hours-313367)、[Cointelegraph](https://cointelegraph.com/news/ton-back-online-after-outage) (二次) |
| 2025-06-01 | マスターチェーンの処理の不具合でブロックが止まった | 修正まで約 40 分 | +1.3% | [crypto.news](https://crypto.news/ton-network-recovers-from-40-minute-outage-that-halted-block-production/) (二次) |

- 2026 年の停止は見つけていない。検証役向けの公式の連絡 ([TON Status](https://t.me/s/tonstatus)) の 2026-10〜12 の投稿に、停止の報告は無かった (10-19 からブロックの生産が平均約 2.5% 落ちた、という連絡はある)。2026-01〜09 の分は読めておらず、無かったとは確かめていない (未確認)。
- 2 回とも、止まった日の値段はほとんど動いていない。止まっている間は入出金ができないので、取引所の間の値段の差は埋まらなくなる。

## 先物の資金調達率 (funding)

仕組みは [[BTC]] と [[Hyperliquid]] のページを参照 (Hyperliquid は 1 時間ごと、金利は 8 時間あたり 0.01% 固定)。**Binance と Bybit の GRAMUSDT は 4 時間ごと。**

実測 (Hyperliquid は 2026-09-14 16:00〜2026-12-13 15:00 UTC の 2,160 回、Binance と Bybit は 2026-09-14 16:00〜2026-12-13 12:00 UTC の 540 回):

| 場 | 期間 | 平均 (1 回あたり) | 年率換算 | マイナスだった回の割合 |
|---|---|---|---|---|
| Hyperliquid (1 時間ごと) | 直近 90 日 | 0.00033% | 約 2.9% | 27% |
| | 直近 30 日 | -0.00060% | 約 -5.2% | 33% |
| | 直近 7 日 | 0.00052% | 約 4.6% | 22% |
| Binance 先物 (4 時間ごと) | 直近 90 日 | 0.00075% | 約 1.6% | 31% |
| | 直近 30 日 | -0.00203% | 約 -4.5% | 49% |
| | 直近 7 日 | -0.00237% | 約 -5.2% | 60% |
| Bybit 先物 (4 時間ごと) | 直近 90 日 | -0.00094% | 約 -2.1% | 33% |
| | 直近 30 日 | -0.00437% | 約 -9.6% | 48% |
| | 直近 7 日 | -0.00562% | 約 -12.3% | 69% |

- 90 日ではどの場も 0 に近い。直近 30 日は 3 つともマイナス (売りが払う側)。
- Hyperliquid は全体の 56% の時間が、ちょうど 0.00125%/時 (金利分だけ)。最小は -0.022%/時。
- 上下限は Binance が 1 回あたり ±2%、Bybit が ±0.8% (`fundingInfo`、`instruments-info`)。90 日の最小は Binance -0.064%/回、Bybit -0.077%/回。
- 年率換算は、期間の率の合計 ÷ 日数 × 365。将来の率を約束するものではない。
- 出典: Hyperliquid `fundingHistory`、Binance `GET https://fapi.binance.com/fapi/v1/fundingRate`・`/fapi/v1/fundingInfo`、Bybit `GET https://api.bybit.com/v5/market/funding/history`

## bot で扱うときの注意

- **銘柄名が場で違う。** Binance・Bybit・OKX・Hyperliquid は GRAM、Coinbase は TON-USD。Binance の TONUSDT と Hyperliquid の TON は止まっているが、API には残っていて、古い値段 (Binance 現物の TONUSDT 1.600、先物の TONUSDT は `premiumIndex` で約 1.60、Hyperliquid TON 1.80) を返す。名前で引くと止まった銘柄を読むことがある。
- **過去の値段は 2 つの銘柄にまたがる。** Binance は 2026-06-30 まで TONUSDT、07-02 から GRAMUSDT。07-01 は足が無い。06-30 の足は 03:00 UTC ごろまで、07-02 の足は 08:00 UTC からの分しか入っていないので、この 2 本の高値・安値・出来高は 1 日ぶんではない。先物の TONUSDT は 2026-06-23 が最後の取引。
- **2027-02-21 の期限。** 止められた約 10.8 億 GRAM (今の値段で約 8.4 億ドル) が動かせるようになる。ほかに、TON Believers Fund には解けたのに引き出されていない分が約 4.3 億 GRAM ある計算 (上の「大口の保有」)。Binance 現物の 1 日の代金 (約 173 万 USDT) とは桁が違う。実際に動くかは分からない。
- **Telegram と Durov の発表で 1 日に 10〜25% 動く。** BTC とは関係が無い日に起きる。相関は 0.5〜0.6 で、BTC では隠しきれない。
- **刻みが粗い。** Binance は現物も先物も 1 刻みで約 13bp。Hyperliquid は 0.00001 ドル刻みだが、板が薄い (上位 20 段で片側 1.5 万ドルほど)。
- **funding の間隔。** Binance と Bybit は 4 時間、Hyperliquid は 1 時間。場をまたぐときは 1 時間あたりか年率にそろえる。
- **チェーンが止まると入出金も止まる。** 2024-08 は取引所が入出金を止めた。
- **価格の刻み (Hyperliquid perp)。** 有効数字 5 桁、かつ小数は 6 - szDecimals (= 6) 桁まで。数量は 1 GRAM 単位。最小注文は 1 件 10 ドル以上 ([[BTC]] 参照)。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)

## 出典

一次情報 (すべて 2026-12-14 に確認):

- https://docs.ton.org/llms/nodes/staking/overview/content.md (ステーキング。最小の預け入れ 30 万 GRAM)
- https://docs.ton.org/llms/subsecond/content.md (2026-04-09 からブロック約 400ms)
- https://docs.ton.org/llms.txt (文書の目次。Telegram Money)
- https://t.me/s/tonstatus (検証役向けの公式の連絡。ブリッジの終了、2026-10〜12 の更新)
- TON のチェーンの設定 (tonapi `https://tonapi.io/v2/blockchain/config`): 設定 15・16・17 (検証の周期、検証役の数と預け入れの上下限)、設定 44 (止められた口座と期限)

二次情報 (2026-12-14 に確認):

- https://www.theblock.co/news/ecosystems/2026-06-01-ton-revives-gram-token-brand-telegram-ceo-durov-network-returning-roots-403231 (名前の変更)
- https://www.coindesk.com/tech/2026/05/05/ton-jumps-36-as-messaging-giant-telegram-to-take-control-of-network-push (2026-05-04 の発表)
- https://cointelegraph.com/news/telegram-to-become-tons-largest-validator-durov-says (同上)
- https://blockworks.co/news/ton-governance-votes-to-freeze-20-of-its-ton-supply (2023-02 の投票。検索結果の要約で確認)
- https://crypto.news/ton-locks-up-25-of-token-supply-to-make-tokenomics-predictable/ 、https://www.bitrue.com/blog/gram-token-unlock (Believers Fund。検索結果の要約で確認)
- https://www.theblock.co/news/ecosystems/2024-08-28-ton-blockchain-now-down-six-hours-313367 (2024-08 の停止)
- https://cointelegraph.com/news/ton-back-online-after-outage (同上。検索結果の要約で確認)
- https://crypto.news/ton-network-recovers-from-40-minute-outage-that-halted-block-production/ (2025-06-01 の停止)
- https://techcrunch.com/2025/03/17/telegram-founder-pavel-durov-allowed-to-leave-france 、https://cointelegraph.com/news/telegram-founder-pavel-durov-leaves-france 、https://news.bloomberglaw.com/bankruptcy-law/telegram-ceos-french-travel-ban-fully-lifted-by-investigators (拘束とその後。検索結果の要約で確認)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (総量・流通量・時価総額・過去最高値)

実測に使った公開 API (読み取りだけ、認証なし。スクリプトは `scripts/pages8.py`):

- Binance 現物: `https://data-api.binance.vision/api/v3/klines` (TONUSDT と GRAMUSDT と BTCUSDT の日足、出来事の日の日足)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Binance 先物: `https://fapi.binance.com/fapi/v1/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`、`/openInterest`、`/fundingRate`、`/fundingInfo`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- Bybit: `https://api.bybit.com/v5/market/tickers`、`/instruments-info`、`/funding/history`
- OKX: `https://www.okx.com/api/v5/market/ticker`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/TON-USD`、`/stats`、`/ticker`
- TON: toncenter `https://toncenter.com/api/v3/masterchainInfo`、tonapi `https://tonapi.io/v2/blockchain/validators`・`/v2/blockchain/config`・`/v2/accounts/_bulk`・`/v2/accounts/{口座}` (止められた口座と TON Believers Fund の残高)、`/v2/blockchain/accounts/{口座}/methods/get_locker_data` (ロックの契約の値。検証で使った)
- DefiLlama `https://api.llama.fi/v2/chains` (預かり額)
- 国内 5 社の銘柄一覧 (bitFlyer・bitbank・GMO コイン・Coincheck・BitTrade の公開 API)

## 検証

2026-12-14 (別の担当が、数字・日付・記述を出典と公開 API で照合。取り直しは 12-13 21:19〜21:28 UTC = 12-14 06:19〜06:28 JST。スクリプトは `scripts/verify_2026_12_14.py ton`)

照合したのは約 95 件。

- **計算**: `scripts/pages8.py` を読み、ボラ (対数収益率の標準偏差 × √365)、相関とベータ (普通の騰落率)、騰落率 (普通の騰落率)、funding の年率 (率の合計 ÷ 日数 × 365) が決まりどおりなのを確かめた。別に書いたスクリプトで日足を取り直し、30 / 90 / 365 日のボラ (110.3 / 84.3 / 78.8%)、5% 超の日数 (7 / 17 / 53)、相関 (0.63 / 0.57 / 0.48)、ベータ (0.80 / 0.81 / 0.79)、365 日の騰落率 -51.2%、高値 2.907 (05-07)・安値 0.626 (12-04)・高値から -73% がすべて合った。
- **つないだ日足**: TONUSDT の最後は 06-30 (終値 1.600)、GRAMUSDT の最初は 07-02 (始値 1.600) で、足が無いのは 07-01 だけ。埋めた扱いは妥当。ただし止まっていた間もほかの場は 5〜7% 動いていた (本文に足した)。扱いを変えても 365 日の値はほぼ同じ。
- **出来事の日**: 16 日ぶんの騰落率・日中の安値と高値・同じ日の BTC を取り直して全部合った。2024-08-23 → 08-26 は 6.700 → 5.132 で **-23.4%** (BTC -1.9%)。2026-05-03 → 05-07 は 1.353 → 2.714 で 2.01 倍、4 日の騰落率 (+22.2 / +18.1 / +25.7 / +10.6%) も合った。2025-10-10 の日中の安値 -79.8%、2026-12-04 の -20.5% (安値 -27.6%) も合った。
- **funding**: 書いた人と同じ時刻 (12-13 15:41 UTC) で切って計算し直すと、Hyperliquid・Binance・Bybit の 90 / 30 / 7 日の平均・年率・マイナスの割合・最小・回数 (2,160 / 540 / 540) がすべて合った。5 時間半あとの時刻で切ると 30 日と 7 日が 0.5〜1 ポイントほど動く (Hyperliquid 30 日 -4.6%、Binance 7 日 -5.9%、Bybit 7 日 -11.2%)。時刻の違いで説明がつく。間隔 (Binance・Bybit 4 時間) と上下限 (±2%、±0.8%) も合った。
- **銘柄名 (公開 API)**: Binance 現物 TONUSDT は `BREAK`・GRAMUSDT は `TRADING`、Binance 先物 TONUSDT は `SETTLING` (受け渡し日 2026-06-23)・GRAMUSDT は 2026-07-02 から、Bybit は現物・先物とも GRAMUSDT (先物の TONUSDT は `Closed`)、OKX は GRAM-USDT と GRAM-USDT-SWAP、Hyperliquid は GRAM (TON は `isDelisted`)、Coinbase は `TON-USD` のまま (`GRAM-USD` は 404)、BitTrade は `gram/jpy` が動いていて `ton/jpy` は停止。CoinGecko の名前も「Gram (prev. Toncoin)」。本文どおり。
- **チェーンの値**: 設定 44 は **180 口座・残高 1,081,402,572・期限 1803189600 = 2027-02-21 06:00:00 UTC** (171 が `uninit`)。TON Believers Fund の残高は 1,238,504,047。検証役 384、上限 1,000 万、上位 10 で 4.3%。総量 53.0 億・流通 29.25 億・過去最高値 8.25 (2024-06-14)。合った。預け入れの合計は 6.91 億で本文 (6.93 億) より少し減った (周期で動く値)。
- **チェーンの停止**: 2024-08-27 は 22:11 UTC ごろから 6 時間超 (The Block の本文)、08-28 にもう 1 回 (Cointelegraph)。2025-06-01 は 12:51 UTC の告知から約 40 分で修正、原因はマスターチェーンの処理 (Cointelegraph・crypto.news の本文)。日付は合った。2 回目 (08-28) の長さは記事によって違い、未確認のまま。
- **記述**: 名前の変更 (The Block、約 3 週間、7 段階の 4 つ目)、Catchain 2.0 (TON docs、2026-04-09、2.5 秒 → 400ms、10 秒 → 1 秒)、最小の預け入れ 30 万 GRAM、2026-05 の発表 (Cointelegraph、手数料 6 分の 1・最大の検証役)、拘束 2024-08-24 (TechCrunch)、ブリッジの終了 (TON Status)、ブロックの生産 約 2.5% 減 (TON Status、10-31 の投稿) を原文で照合して一致。
- **流動性の表**: 刻みと最小 (Binance・Bybit・Coinbase・Hyperliquid) は同じ。出来高と建玉は 5 時間半あとで 1〜2 割動いていた (Binance 先物 618 万 GRAM、現物 274 万 GRAM、価格 0.779)。時刻の違いで説明がつく。
- **直した点・埋めた未確認**
  - TON Believers Fund: 契約の値を読み、「解けても引き出されていない」ほうだと分かった (預け入れ + 報酬 13.17 億、2025-10-12 から 30 日ごと 36 回、解けたのに残っている分が約 4.3 億の計算)。
  - ブリッジの終了の投稿の日付 (2026-12-12)、OKX の刻みと最小を埋めた。
  - 止まった先物 TONUSDT の値段「1.59」は約 1.60 (`premiumIndex` 1.5997。`ticker/price` は空を返す)。
  - つなぎ目: Binance が止まっていたのは 1 日ではなく約 53 時間。その間の値動きと、365 日の値への影響を足した。
- **合わなかった点**: 止められた口座の数と期限の時刻は、報道 (171 口座、09:00 UTC) とチェーン (180 口座、06:00 UTC) で違うまま。チェーンの値を採る本文の扱いでよい。
- **残った未確認**: Believers Fund の契約のコード (解除の式)、止められた口座の期限を延ばす提案の有無、新規発行の率と手数料の burn、Telegram の預け入れの量と TON Foundation の役割、7 段階の計画の残り、2024-08-28 の停止の時刻と長さ、2026-01〜09 の停止の有無、2026-06-04 の下げの理由、2023-02 の投票の記事 (Blockworks は 403 で読めず)、拘束のあとの経過 (2025-11 の決定。Bloomberg Law は読んでいない)、CoinDesk の記事 (429 で読めず。同じ内容を Cointelegraph で確認)。
