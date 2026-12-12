# BTC (ビットコイン)

確認日: 2026-12-06 (実測値はすべて 2026-12-06 10:47 UTC ごろに取得)

## ひとことで

- 暗号資産の基準になる通貨。いちばん売買が多く、板が厚い。ほかの通貨の値動きは BTC に引っぱられやすい。
- それでも株や為替よりずっと荒い。直近 1 年で、1 日に約 14% 下げた日が 2 回ある (実測)。
- Hyperliquid の無期限先物 (perp) の funding は、平常時は「買い持ちが 1 時間に 0.00125% 払う」に張り付く。荒れると逆転する。

## 何のための通貨か

- 金融機関を通さずに当事者どうしで直接送れる電子的なお金として、論文 "Bitcoin: A Peer-to-Peer Electronic Cash System" で提案された。[論文 PDF](https://bitcoin.org/bitcoin.pdf) (発表年は一次情報の文面では未確認)
- 発行は 2,100 万枚まで。新規発行は時間とともに半分になっていく。[bitcoin.org FAQ](https://bitcoin.org/en/faq)
- 最小単位は 0.00000001 BTC (1 satoshi、小数 8 桁)。[bitcoin.org FAQ](https://bitcoin.org/en/faq)
- ブロックは平均で約 10 分に 1 つ。個々の承認はそれより早いことも遅いこともある。[bitcoin.org FAQ](https://bitcoin.org/en/faq)
- 難易度は 2,016 ブロックごと (理想は 2 週間) に調整。採掘報酬は 100 ブロックたつまで使えない。[Bitcoin 開発者ガイド](https://developer.bitcoin.org/devguide/block_chain.html)
- 半減期は 210,000 ブロックごと (約 4 年)。直近は 2024-04-20 (ブロック 840,000、報酬 3.125 BTC)。次はブロック 1,050,000 で 1.5625 BTC、時期は 2028 年 4 月ごろの見込み (2026-12-12 のブロック高 約 979,800 から 10 分 1 ブロックで計算。採掘の速さで前後する)。[Bitcoin Wiki: Controlled supply](https://en.bitcoin.it/wiki/Controlled_supply) (コミュニティ運営の wiki。bitcoin.org の FAQ には日付の記載なし)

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
- 国内の現物は海外の主要な場よりかなり薄く、気配の幅も広い。上の表は bitFlyer の 1 回の取得だけで、ほかの国内業者は未確認。
- 出典 (公開 API): Binance `GET /api/v3/ticker/24hr`・`/api/v3/exchangeInfo`・`/api/v3/klines` (`https://data-api.binance.vision`)、Coinbase Exchange `GET /products/BTC-USD`・`/stats`・`/ticker` (`https://api.exchange.coinbase.com`)、Hyperliquid `POST https://api.hyperliquid.xyz/info` (`metaAndAssetCtxs`・`l2Book`)、bitFlyer `GET https://api.bitflyer.com/v1/ticker?product_code=BTC_JPY`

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

## bot で扱うときの注意

- **場ごとに建値が違う。** Binance は USDT 建て、Coinbase は USD 建て、Hyperliquid は証拠金が USDC でオラクル価格は USDT 建て、国内は円建て。場をまたいで比べるときは、USDT と USD の差や為替の分を混ぜない。[Hyperliquid Docs: Contract specifications](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/contract-specifications)
- **Hyperliquid の価格の刻みは固定ではない。** 有効数字 5 桁まで、かつ小数は「6 - szDecimals」桁まで (perp)。BTC は szDecimals が 5 なので規則上は小数 1 桁までだが、有効数字 5 桁の制限で、1 万ドル以上では 1 ドル刻みになる。整数の価格は有効数字に関係なく常に通る (公式の例: `123456` は有効) ので、10 万ドルを超えても 1 ドル刻みのまま (実際の注文では試していない)。[Hyperliquid Docs: Tick and lot size](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/tick-and-lot-size)
- **最小注文は場ごとに違う。** Binance は数量 0.00001 BTC かつ代金 5 USDT 以上。Hyperliquid は注文 1 件の代金が 10 ドル以上 (公式のエラー一覧に "Order must have minimum value of $10")。[Hyperliquid Docs: Error responses](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/error-responses)
- **手数料 (Hyperliquid の最下位の段)。** perp は taker 0.045%、maker 0.015%。段は 14 日間の出来高で決まる。[Hyperliquid Docs: Fees](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees) Binance と Coinbase の手数料はそれぞれのページで扱う (このページでは未確認)。
- **funding は毎時かかる。** 平常時の買い持ちは年率 11% 前後の持ち越し費用になる。長く持つ戦略は成績に必ず入れる。
- **証拠金の維持率。** Hyperliquid の維持証拠金は、最大レバレッジでの必要証拠金の半分。BTC は最大 40 倍 (公開 API `meta` の値。建玉が 1.5 億ドル以上の部分は 20 倍) なので、40 倍の段では 1.25%。[Hyperliquid Docs: Contract specifications](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/contract-specifications)
- **週末と荒れた日。** 週末は出来高が約 3 割落ちる。1 日で 10% を超える動きが年に数回あるので、損切りの幅と注文の大きさはそれを前提にする。
- **日足の区切り。** ここでの日足は UTC 0 時区切り。場や API で区切りが違うと数字がずれる。
- **入出金は遅い。** ブロックは平均 10 分に 1 つで、場ごとに必要な承認数がある (各取引所の承認数は未確認)。場の間で資金を素早く動かす前提にしない。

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

## 検証

検証日: 2026-12-06。書いた担当とは別の担当が、出典の URL を開き直し、公開 API を取り直して数字を再計算した。「ひとことで」の「いちばん売買が多い」「ほかの通貨は BTC に引っぱられやすい」は一般論で、このページでは実測していない。
