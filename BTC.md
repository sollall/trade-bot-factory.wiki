# BTC (ビットコイン)

確認日: 2026-12-06 (実測値はすべて 2026-12-06 10:47 UTC ごろに取得)。2026-12-15 に追記 (「2026-12-15 追記」と書いた箇所。その実測値は 2026-12-14 22:17〜22:24 UTC ごろ、日本時間 12-15 07:17〜07:24 に取得)

## ひとことで

- 暗号資産の基準になる通貨。いちばん売買が多く、板が厚い。ほかの通貨の値動きは BTC に引っぱられやすい。
- それでも株や為替よりずっと荒い。直近 1 年で、1 日に約 14% 下げた日が 2 回ある (実測)。
- Hyperliquid の無期限先物 (perp) の funding は、平常時は「買い持ちが 1 時間に 0.00125% 払う」に張り付く。荒れると逆転する。
- **2026-12-15 追記:** 採掘済みは約 2,012.6 万 BTC (上限の 95.8%)。売買の中心は先物で、Binance の先物は現物の約 10 倍。Binance の日足 (2017-08 から) でいちばん下げた日は 2020-03-12 の −39.5%。高値は 126,199 USDT (2025-10-06) で、いまはそこから −63% (実測)。

## 何のための通貨か

- 金融機関を通さずに当事者どうしで直接送れる電子的なお金として、論文 "Bitcoin: A Peer-to-Peer Electronic Cash System" で提案された。[論文 PDF](https://bitcoin.org/bitcoin.pdf) (発表年は一次情報の文面では未確認)
- 発行は 2,100 万枚まで。新規発行は時間とともに半分になっていく。[bitcoin.org FAQ](https://bitcoin.org/en/faq)
- 最小単位は 0.00000001 BTC (1 satoshi、小数 8 桁)。[bitcoin.org FAQ](https://bitcoin.org/en/faq)
- ブロックは平均で約 10 分に 1 つ。個々の承認はそれより早いことも遅いこともある。[bitcoin.org FAQ](https://bitcoin.org/en/faq)
- 難易度は 2,016 ブロックごと (理想は 2 週間) に調整。採掘報酬は 100 ブロックたつまで使えない。[Bitcoin 開発者ガイド](https://developer.bitcoin.org/devguide/block_chain.html)
- 半減期は 210,000 ブロックごと (約 4 年)。直近は 2024-04-20 (ブロック 840,000、報酬 3.125 BTC)。次はブロック 1,050,000 で 1.5625 BTC、時期は 2028 年 4 月ごろの見込み (2026-12-12 のブロック高 約 979,800 から 10 分 1 ブロックで計算。採掘の速さで前後する)。[Bitcoin Wiki: Controlled supply](https://en.bitcoin.it/wiki/Controlled_supply) (コミュニティ運営の wiki。bitcoin.org の FAQ には日付の記載なし)

### 供給とチェーンのいま (2026-12-15 追記)

取得は 2026-12-14 22:17〜22:24 UTC (日本時間 12-15 07:17〜07:24)。BTC は約 46,300 ドル (24 時間で約 −3%)。12-03・12-04 の急落の 10 日後。

- **採掘済みは約 2,012.6 万 BTC、上限 2,100 万の 95.8%** (ブロック高 980,194 から計算。Blockchair の値 20,125,580 BTC と合う)。残りは約 87.4 万 BTC。
- **新規発行は 1 日 約 450 BTC** (1 ブロック 3.125 BTC × 144 ブロック)。取得時の値段で約 2,080 万ドル。直近 24 時間はブロックが 154 個出ていて、約 481 BTC だった (Blockchair)。Binance 現物 BTCUSDT の 24h の代金 (約 9.9 億 USDT) の約 2% に当たる。
- **次の半減期まであと 69,806 ブロック** (ブロック 1,050,000)。10 分に 1 つなら 2028 年 4 月ごろ (上の見込みと同じ)。
- **採掘の難しさ。** 直前の調整 (ブロック 979,776) は −7.2%、次の調整 (ブロック 981,792、12-25 ごろ) は +7.3% の見込み。ハッシュレートは約 990 EH/s (mempool.space)。値段の急落のあとに計算力がいったん減って戻った形に見える (推測)。
- **送金の手数料は最低の水準。** mempool.space の推奨手数料は、急ぎでも 1 sat/vB (取得時)。直近 24 時間の手数料は中央値で約 0.01 ドル、平均で約 0.17 ドル (Blockchair)。待っている取引は約 8.3 万件あるが、ほとんどが 1 sat/vB 未満のもの。
- 時価総額は約 9,315 億ドル (CoinGecko、二次情報)。
- ほかのチェーンで使う包んだ BTC (WBTC・cbBTC など) は [[ラップトークンの比較]]。

## 流動性と主な取引の場 (実測)

| 場 | 24h 出来高 | 最良気配の幅 | 刻み・最小 |
|---|---|---|---|
| Binance 現物 BTCUSDT | 約 83,700 BTC (約 36 億 USDT) | 0.01 USDT | 価格 0.01 / 数量 0.00001 BTC / 最小約定代金 5 USDT |
| Coinbase 現物 BTC-USD | 約 44,300 BTC | 0.01 USD | 価格 0.01 / 数量 0.00000001 BTC / 成行の最小 1 USD |
| Hyperliquid BTC perp | 約 131,200 BTC (約 57 億 USD) | 1 USD | 価格 1 USD / 数量 0.00001 BTC / 最小の注文代金 10 USD / 最大レバレッジ 40 倍 |
| bitFlyer 現物 BTC_JPY (国内の一例) | 約 1,180 BTC | 約 4,500〜9,000 円 (約 6〜13bp、数回の取得) | 未確認 |

- 取得時の価格は約 44,800 ドル。24h の安値が約 40,800 ドルで、荒れた直後の数字。出来高は普段より多い可能性が高い。
- Binance BTCUSDT の直近 30 日の平均は 1 日あたり約 18.8 億 USDT。直近 90 日では平日が平均 15.9 億、土日が 10.9 億 USDT で、週末は約 3 割薄い。
- Hyperliquid BTC perp の建玉は約 52,980 BTC。板の上位 20 段の合計は買い約 569 万ドル、売り約 102 万ドル (1 回の取得での値。偏りは常に動く)。
- 国内の現物は海外の主要な場よりかなり薄く、気配の幅も広い。上の表は bitFlyer の 1 回の取得だけで、ほかの国内業者は未確認。 (2026-12-15 追記: bitbank と GMO コインの現物は気配の幅が 1 円だった。下の「ほかの場を足した表」)
- 出典 (公開 API): Binance `GET /api/v3/ticker/24hr`・`/api/v3/exchangeInfo`・`/api/v3/klines` (`https://data-api.binance.vision`)、Coinbase Exchange `GET /products/BTC-USD`・`/stats`・`/ticker` (`https://api.exchange.coinbase.com`)、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`l2Book`)、bitFlyer `GET https://api.bitflyer.com/v1/ticker?product_code=BTC_JPY`

### ほかの場を足した表 (2026-12-15 追記)

取得は 2026-12-14 22:17〜22:24 UTC。価格は約 46,300 ドル。上の表 (12-06) は急落の直後で、出来高が多い日だった。

| 場 | 24h の代金 | 建玉 | 刻み・最小・そのほか |
|---|---|---|---|
| Binance 先物 BTCUSDT | 約 99.1 億 USDT (約 21.1 万 BTC) | 約 10.66 万 BTC (約 49.3 億ドル) | 最良気配の幅 0.1 USDT |
| OKX 先物 BTC-USDT-SWAP | 約 12.6 万 BTC (約 58.4 億ドル) | 約 14.7 億ドル | 価格 0.1 / 1 枚 = 0.01 BTC、最小 0.01 枚 / 最大 100 倍 |
| Bybit 先物 BTCUSDT | 約 34.0 億 USDT | 約 32.2 億ドル | 価格 0.1 / 数量 0.001 BTC / 最小 5 USDT / 最大 150 倍 |
| Hyperliquid BTC perp | 約 24.9 億ドル (約 5.3 万 BTC) | 約 4.62 万 BTC (約 21.4 億ドル) | (上の表) |
| Binance 現物 BTCUSDT | 約 9.9 億 USDT (約 2.1 万 BTC) | — | (上の表) |
| Bybit 現物 BTCUSDT | 約 6.1 億 USDT | — | 価格 0.1 / 数量 0.000001 BTC / 最小 5 USDT |
| Coinbase BTC-USD | 約 1.01 万 BTC (約 4.7 億ドル) | — | (上の表) |
| OKX 現物 BTC-USDT | 約 4.0 億 USDT | — | 最良気配の幅 0.1 USDT |
| Kraken BTC/USD | 約 4,380 BTC (約 2.0 億ドル) | — | 最良気配の幅 0.1 USD |
| GMO コイン (レバレッジ) BTC_JPY | 約 1,274 BTC (約 95 億円、約 5,900 万ドル) | — | 最良気配 7,490,406 / 7,492,015 円 (約 2bp) |
| bitFlyer BTC_JPY | 約 328 BTC | — | 最良気配 7,491,527 / 7,494,007 円 (約 3.3bp) |
| GMO コイン (現物) BTC | 約 308 BTC | — | 最良気配 7,491,443 / 7,491,444 円 (幅 1 円) |
| bitbank BTC/JPY | 約 172 BTC (約 12.9 億円) | — | 最良気配 7,501,501 / 7,501,502 円 (幅 1 円) |

- **先物が現物の約 10 倍。** Binance では先物 約 99 億に対し現物 約 9.9 億 USDT。4 つの先物 (Binance・OKX・Bybit・Hyperliquid) の建玉の合計は約 118 億ドル。
- **Hyperliquid は建玉で 3 番目。** 24h の代金は Binance 先物の約 4 分の 1、建玉は約 4 割。
- **中値から ±0.1% の中にある指値の合計 (1 回の取得):** Binance 先物は買い 約 560 万 / 売り 約 990 万ドル、Hyperliquid は 約 730 万 / 約 610 万ドル (API が返す片側 20 段の中での値)、Binance 現物は 約 270 万 / 約 250 万ドル。Hyperliquid の板は Binance 先物と同じ桁の厚さがある。
- **国内は場で様子が違う。** 上では bitFlyer だけを見て「気配の幅も広い」と書いたが、bitbank と GMO コインの現物は幅 1 円 (0.001bp ほど) だった。ただし 1 日の売買は 170〜330 BTC で、Binance 現物の 100 分の 1 前後。最良気配の 1 段目に乗っている量は取っていない (**未確認**)。
- 円建てをドルに直すと、bitbank は約 46,340 ドル (ECB の参考レート 1 ドル = 161.87 円、2026-12-14)。Binance の約 46,310 USDT との差は 0.1% 未満だが、為替のレートが 1 日 1 回の値なので目安。
- 出典 (公開 API): Binance 先物 `/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/openInterest`・`/depth`、Bybit `/v5/market/tickers`・`/instruments-info`、OKX `/api/v5/market/ticker`・`/public/open-interest`・`/public/instruments`、Kraken `/0/public/Ticker`、bitbank `https://public.bitbank.cc/btc_jpy/ticker`、GMO コイン `/public/v1/ticker`、bitFlyer `/v1/ticker`、為替 `https://api.frankfurter.app/latest`

## 値動きの癖 (実測)

Binance BTCUSDT の日足終値 (UTC 0 時区切り、2026-12-05 まで) から計算。ボラティリティは対数収益率の標準偏差を 365 日換算。日数は終値どうしの騰落率で数えた。

| 期間 | 実現ボラティリティ (年率) | 1 日で 5% 超動いた日数 |
|---|---|---|
| 直近 30 日 | 約 70% | 4 日 |
| 直近 90 日 | 約 53% | 7 日 |
| 直近 365 日 | 約 47% | 19 日 |

- 直近 365 日の高値は 97,924 USDT (2026-01-14)、安値は 40,833 USDT (2026-12-05)。高値から半値以下になっている。
- 大きく動いた日: 2026-02-05 に -14.0%、翌 02-06 に +12.2%。2026-12-03 に -10.3%、12-04 に -13.9% (終値どうしの騰落率)。大きな下げは連日で来て、直後に大きな戻りが来ることがある。
- 時間帯: 直近約 41 日の 1 時間足では、UTC 13 時から 15 時台 (日本時間 22 時から 0 時台、米国の取引時間の始まり) がいちばん動き、UTC 19 時台と 10 時台が静か。期間が短いので目安。
- BTC はほかの通貨の基準側なので「BTC との連動」は該当しない。ほかの通貨のページでは BTC との連動を見る。
- 株式など暗号資産以外との連動は未確認 (計算していない)。
- bitcoin.org 自身も、価格はまだとても変動しやすいと説明している。[bitcoin.org FAQ](https://bitcoin.org/en/faq)

### 長い目で見た値動きと過去の出来事 (2026-12-15 追記)

Binance 現物 BTCUSDT の日足 (最初の足は 2017-08-17、UTC 0 時区切り、2026-12-13 まで)。騰落率は終値どうし、「日中」は前日の終値から見たその日の安値。

- **高値は 126,199.63 USDT (2025-10-06)。いまはそこから −63%。** 年ごとの騰落率は 2018 年 −73%、2019 年 +94%、2020 年 +302%、2021 年 +60%、2022 年 −64%、2023 年 +156%、2024 年 +121%、2025 年 −6%、2026 年は 12-14 まで −47%。年の途中で始まる 2017 年は省いた。
- **下げた日の上位 10** (約 9 年 4 か月、3,400 日あまりの中で):

| 順 | 日付 (UTC) | 騰落率 | 日中の安値 | きっかけ (報道) |
|---|---|---|---|---|
| 1 | 2020-03-12 | **−39.5%** | −44.4% | 新型コロナの世界的流行の宣言の翌日。あらゆる資産が売られた |
| 2 | 2018-01-16 | −19.5% | −33.3% | 確かめていない |
| 3 | 2017-09-14 | −19.2% | −19.8% | 中国の ICO 禁止と国内取引所の閉鎖 |
| 4 | 2022-06-13 | −15.4% | −17.5% | 貸付業者 Celsius が出金を止めた |
| 5 | 2018-02-05 | −15.2% | −19.1% | 確かめていない |
| 6 | 2021-05-19 | −14.4% | −30.0% | 中国の採掘と取引への取り締まり |
| 7 | 2022-11-09 | −14.1% | −16.0% | FTX の破綻 (前日 11-08 も −9.9%) |
| 8 | 2026-02-05 | −14.0% | −14.8% | 確かめていない ([Axios](https://www.axios.com/2026/02/05/btc-price-bitcoin-crypto) に当日の記事。本文は読んでいない) |
| 9 | 2017-12-22 | −14.0% | −29.3% | 先物の上場のあとの過熱の巻き戻し |
| 10 | 2026-12-04 | −13.9% | −20.5% | 下の注 |

- きっかけの出典は [Decrypt: 9 Biggest Bitcoin Crashes](https://decrypt.co/344676/9-biggest-bitcoin-crashes-history) (2025-10-17 の記事、二次情報。本文を読んだ)。記事は場と測り方が違うので、騰落率の数字はこの表 (Binance の終値) と合わないものがある。
- **2026-12-03・04 (−10.3%、−13.9%)** は、報道では、レバレッジをかけた買いの清算の連鎖に、量子計算機が暗号を破る心配 (12-02 に米国の当局が耐量子暗号への移行を急ぐよう勧告)、大手銀行の目標値の引き下げ、保有企業の売却の話が重なったとされる (二次情報。検索結果の要約で確認し、本文は読んでいない。[crypto.news](https://crypto.news/bitcoin-22-percent-selloff-dwf-labs/)、[Crypto Briefing](https://cryptobriefing.com/bitcoin-down-47-percent-quantum-ai-fears/))。1 つのきっかけには絞れていない。
- **終値より日中のほうがずっと深い日がある。** 2021-05-19 は終値 −14.4% に対し日中 −30.0%、2017-12-22 は −14.0% に対し −29.3%。上位 10 に入らない日でも、2024-08-05 は終値 −7.1% で日中 −15.8%、2025-10-10 は終値 −7.3% で日中 −16.2% (約 190 億ドルの清算の日、[[Hyperliquid]])。
- **上げた日の上位:** 2017-12-07 に +22.5%、2021-02-08 に +19.5%、2019-04-02 に +17.2%、2019-10-25 に +16.8%、2020-03-13 に +16.2% (−39.5% の翌日)。
- **2020-03-12 より後、終値で −16% より大きく下げた日は無い。** 上位 3 つは 2017〜2020 年。ただし −14% 前後の日は 2021 年・2022 年 (2 回)・2026 年 (2 回) と続いていて、無くなってはいない。
- **米国の現物 ETF。** SEC は 2024-01-10 に 11 本の現物ビットコイン ETF の上場を認め、翌 01-11 に取引が始まった (報道。[CoinDesk](https://www.coindesk.com/policy/2024/01/10/gary-genslers-statement-on-bitcoin-etf-approvals/)、[Bloomberg](https://www.bloomberg.com/news/articles/2024-01-10/spot-bitcoin-etfs-approved-to-launch-in-us-by-gensler-s-sec)。検索結果の要約で確認)。その 2 日の BTC は +1.2%、−0.7% で、大きくは動いていない (実測)。ETF の資金の出入りと値段の関係は測っていない (**未確認**)。

## 先物の資金調達率 (funding)

仕組み (Hyperliquid 公式):

- 1 時間ごとに受け払い。8 時間分の率を 8 分の 1 ずつ毎時払う形。
- 式: `F = 平均プレミアム + clamp(金利 - プレミアム, -0.0005, 0.0005)`。金利は 8 時間あたり 0.01% で固定。
- プレミアムは 5 秒ごとに測って 1 時間で平均する。板のインパクト価格とオラクル価格の差をオラクル価格で割ったもの。
- 上限は 1 時間あたり 0.5%。
- 支払額の計算にはマーク価格ではなくオラクル価格を使う。
- 出典: [Hyperliquid Docs: Funding](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding)

BTC perp の傾向 (実測。`fundingHistory`、2026-09-07 11:00 から 2026-12-06 10:00 UTC の 2,160 時間分):

| 期間 | 平均 (1 時間あたり) | 年率換算 | マイナスだった時間の割合 |
|---|---|---|---|
| 直近 90 日 | 0.00092% | 約 8.1% | 11% |
| 直近 30 日 | 0.00076% | 約 6.6% | 18% |
| 直近 7 日 | 0.00099% | 約 8.7% | 8% |

- 全体の 63% の時間が、ちょうど 0.00125%/時 (金利分だけ。年率で約 11%)。平常時は買い持ちがこの額を払い続ける。
- 90 日の最大は +0.0090%/時、最小は -0.0029%/時。上限の 0.5%/時にはまったく届いていない。
- 直近 30 日は最大でも 0.00125%/時で、上に振れた時間がない。下げ局面でマイナス (売り持ちが払う) の時間が増えた。
- 年率換算は単純に 24 × 365 を掛けただけ。将来の率を約束するものではない。

### Binance・Bybit との比較 (2026-12-15 追記)

実測 (2026-09-15〜2026-12-14 の 90 日。Hyperliquid は 2,160 回、Binance と Bybit は 8 時間ごとで 270 回)。年率は「期間の率の合計 ÷ 日数 × 365」。

| 場 | 直近 90 日 (年率 / マイナスの割合) | 直近 30 日 | 直近 7 日 |
|---|---|---|---|
| Hyperliquid (1 時間ごと) | +8.1% / 11% | +6.0% / 22% | +6.2% / 18% |
| Binance 先物 (8 時間ごと) | +4.8% / 14% | +3.2% / 22% | +0.9% / 43% |
| Bybit 先物 (8 時間ごと) | +4.3% / 17% | +2.1% / 29% | +1.4% / 33% |

- **Hyperliquid は Binance・Bybit より年率で 3〜5 ポイント高い。** どの期間でも同じ順。買い持ちの持ち越し費用は Hyperliquid のほうが高く、売り持ちの受け取りも Hyperliquid のほうが多い。
- Hyperliquid が金利分ちょうど (0.00125%/時) だった時間は、この 90 日でも 63% (上と同じ)。
- 上下限は Binance ±0.3%、Bybit ±0.333%、OKX ±0.375% (どれも 8 時間ごとの 1 回あたり)。90 日の実績は Binance が −0.0091〜+0.01%、Bybit が −0.0086〜+0.01% で、上限から遠い。
- 場どうしの差が続くか、差を取りに行けるかは [[fundingの比較]]。
- 出典: Hyperliquid `fundingHistory`、Binance `/fapi/v1/fundingRate`・`/fundingInfo`、Bybit `/v5/market/funding/history`・`/instruments-info`、OKX `/api/v5/public/funding-rate`

## bot で扱うときの注意

- **場ごとに建値が違う。** Binance は USDT 建て、Coinbase は USD 建て、Hyperliquid は証拠金が USDC でオラクル価格は USDT 建て、国内は円建て。場をまたいで比べるときは、USDT と USD の差や為替の分を混ぜない。[Hyperliquid Docs: Contract specifications](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/contract-specifications)
- **Hyperliquid の価格の刻みは固定ではない。** 有効数字 5 桁まで、かつ小数は「6 - szDecimals」桁まで (perp)。BTC は szDecimals が 5 なので規則上は小数 1 桁までだが、有効数字 5 桁の制限で、1 万ドル以上では 1 ドル刻みになる。整数の価格は有効数字に関係なく常に通る (公式の例: `123456` は有効) ので、10 万ドルを超えても 1 ドル刻みのまま (実際の注文では試していない)。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最小注文は場ごとに違う。** Binance は数量 0.00001 BTC かつ代金 5 USDT 以上。Hyperliquid は注文 1 件の代金が 10 ドル以上 (公式のエラー一覧に "Order must have minimum value of $10")。[Hyperliquid Docs: Error responses](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/error-responses)
- **手数料 (Hyperliquid の最下位の段)。** perp は taker 0.045%、maker 0.015%。段は 14 日間の出来高で決まる。[Hyperliquid Docs: Fees](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees) Binance と Coinbase の手数料はそれぞれのページで扱う (このページでは未確認)。
- **funding は毎時かかる。** 平常時の買い持ちは年率 11% 前後の持ち越し費用になる。長く持つ戦略は成績に必ず入れる。
- **証拠金の維持率。** Hyperliquid の維持証拠金は、最大レバレッジでの必要証拠金の半分。BTC は最大 40 倍 (公開 API `meta` の値。建玉が 1.5 億ドル以上の部分は 20 倍) なので、40 倍の段では 1.25%。[Hyperliquid Docs: Contract specifications](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/contract-specifications)
- **週末と荒れた日。** 週末は出来高が約 3 割落ちる。1 日で 10% を超える動きが年に数回あるので、損切りの幅と注文の大きさはそれを前提にする。
- **日足の区切り。** ここでの日足は UTC 0 時区切り。場や API で区切りが違うと数字がずれる。
- **入出金は遅い。** ブロックは平均 10 分に 1 つで、場ごとに必要な承認数がある (各取引所の承認数は未確認)。 (2026-12-15 追記: Bitget と KuCoin の値を下に足した)場の間で資金を素早く動かす前提にしない。

### 2026-12-15 追記

- **承認の数は場で違う (上で未確認だった点)。** Bitget は入金 1 承認・出金の手数料 0.00002 BTC、KuCoin は入金 3 承認 (1 承認で先に反映)・手数料 0.00008 BTC (公開 API、2026-12-14)。10 分に 1 ブロックなので、入金は 10〜30 分が目安。Binance・Bybit・OKX・Coinbase の値は鍵が要るので見ていない。
- **「BTC」という名前で別のチェーンの口がある。** Bitget と KuCoin の出金の一覧には、ビットコインのチェーンのほかに BEP-20 (BSC の上の包んだ BTC) などが並ぶ。手数料は安いが、届くのは本物の BTC ではない ([[ラップトークンの比較]])。受ける側が同じチェーンに対応していないと届かない。
- **いまは送金の手数料がほぼ下限** (1 sat/vB)。混むと上がるので、急ぐ送金の費用は固定で見積もらない (過去の高い時期の水準はこのページでは調べていない)。
- **終値で見た値幅と、日中の値幅は別に持つ。** 終値で −14% の日に日中は −30% まで付いたことがある (2021-05-19)。逆指値と清算は日中の値で起きる。
- **funding の水準は場で違う。** 同じ 90 日で Hyperliquid は年 約 8%、Binance と Bybit は 4〜5%。Hyperliquid の買い持ちを長く持つと、ほかの場より年に 3〜5 ポイント多く払う。
- **国内の板は場を選ぶ。** bitbank と GMO コインの現物は気配の幅が 1 円、bitFlyer は約 3bp (1 回の取得)。売買の量は海外の 100 分の 1 前後なので、注文の大きさは別に見積もる。

## 出典

一次情報 (すべて 2026-12-06 に確認):

- https://bitcoin.org/en/faq
- https://bitcoin.org/bitcoin.pdf
- https://developer.bitcoin.org/devguide/block_chain.html
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees
- https://hyperliquid.gitbook.io/hyperliquid-docs/trading/contract-specifications
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size
- https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/error-responses

二次情報:

- https://en.bitcoin.it/wiki/Controlled_supply (半減期の日付とブロック番号)

実測に使った公開 API (読み取りだけ、認証なし):

- Binance: `https://data-api.binance.vision/api/v3/klines` (BTCUSDT、日足 400 本と 1 時間足 1,000 本)、`/ticker/24hr`、`/ticker/bookTicker`、`/exchangeInfo`
- Coinbase Exchange: `https://api.exchange.coinbase.com/products/BTC-USD`、`/stats`、`/ticker`
- Hyperliquid: `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`fundingHistory`、`l2Book`)
- bitFlyer: `https://api.bitflyer.com/v1/ticker?product_code=BTC_JPY`

### 2026-12-15 の追記の出典

二次情報 (2026-12-15 に確認):

- https://decrypt.co/344676/9-biggest-bitcoin-crashes-history (過去の急落のきっかけ。本文を読んだ)
- https://crypto.news/bitcoin-22-percent-selloff-dwf-labs/ 、https://cryptobriefing.com/bitcoin-down-47-percent-quantum-ai-fears/ (2026-12 の急落。検索結果の要約で確認)
- https://www.axios.com/2026/02/05/btc-price-bitcoin-crypto (2026-02-05。題だけ確認)
- https://www.coindesk.com/policy/2024/01/10/gary-genslers-statement-on-bitcoin-etf-approvals/ 、https://www.bloomberg.com/news/articles/2024-01-10/spot-bitcoin-etfs-approved-to-launch-in-us-by-gensler-s-sec (2024-01 の現物 ETF。検索結果の要約で確認)
- CoinGecko `https://api.coingecko.com/api/v3/coins/markets` (時価総額)

実測に使った公開 API (読み取りだけ、認証なし、2026-12-14 22:17〜22:24 UTC。スクリプトは `scripts/` にまだ置いていない):

- チェーン: mempool.space `https://mempool.space/api/blocks/tip/height`・`/api/v1/fees/recommended`・`/api/v1/difficulty-adjustment`・`/api/mempool`・`/api/v1/mining/hashrate/3d`、Blockchair `https://api.blockchair.com/bitcoin/stats`
- Binance: 現物の日足 (2017-08-17 から全部)、先物の `/fapi/v1/ticker/24hr`・`/ticker/bookTicker`・`/openInterest`・`/depth`・`/fundingRate`・`/fundingInfo`
- Bybit `https://api.bybit.com/v5/market/tickers`・`/instruments-info`・`/funding/history`、OKX `https://www.okx.com/api/v5/market/ticker`・`/public/open-interest`・`/public/instruments`・`/public/funding-rate`、Kraken `https://api.kraken.com/0/public/Ticker`、Coinbase `https://api.exchange.coinbase.com/products/BTC-USD/stats`
- Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`、`l2Book`、`fundingHistory`)
- 入出金: Bitget `https://api.bitget.com/api/v2/spot/public/coins`、KuCoin `https://api.kucoin.com/api/v3/currencies/BTC`
- 国内: bitbank `https://public.bitbank.cc/btc_jpy/ticker`、GMO コイン `https://api.coin.z.com/public/v1/ticker`、bitFlyer `https://api.bitflyer.com/v1/ticker`。為替 `https://api.frankfurter.app/latest`

## 検証

検証日: 2026-12-06。書いた担当とは別の担当が、出典の URL を開き直し、公開 API を取り直して数字を再計算した。「ひとことで」の「いちばん売買が多い」「ほかの通貨は BTC に引っぱられやすい」は一般論で、このページでは実測していない。
