# Kraken

確認日: 2026-12-12 (数字はこの日に公式ページか公開 API で確かめたもの。確かめられなかったものは「未確認」と書いてある。報道などの二次情報はそうと書いてある)

## ひとことで

- 米国の古参の中央集権型の取引所 (CEX)。**現物** (`api.kraken.com`) と **Kraken Futures** (`futures.kraken.com`) で **API も口座の作りも別**。
- 現物の手数料は Kraken Pro のいちばん下の段で **maker 0.40% / taker 0.80%** と高め。先物は maker 0.02% / taker 0.05%。
- 現物の鍵の要る API は **カウンター方式**: 呼ぶたびに数が増え、時間で減る。上限を超えると数秒以上止められる。注文には別のカウンターがあり、**出してすぐ取り消すと重く数えられる**。
- **日本の居住者は使えない** (公式の利用できない国に Japan)。米国でもニューヨーク州・メイン州は対象外。EU はアイルランド中央銀行の MiCA の認可 (2025-06-25 発表) で 30 か国をまとめて扱う。
- 無期限先物 (PF_) の funding は **1 時間ごと**。

## 仕組み

- 板方式の CEX。資産は取引所が預かる。
- **現物:** `https://api.kraken.com/0/public/...` (鍵なし) と `/0/private/...` (鍵あり)。BTC の記号は `XBT` (`XXBTZUSD` = BTC/USD)。建て通貨は USD (667 ペア)・EUR (531) が多い。
- **トークン化株 (xStocks など):** 現物の中にあるが、既定のペア一覧 (`/AssetPairs`) には出ず、`aclass_base=tokenized_asset` を付けて読む。扱いと値動きは [[トークン化株の比較]]。
- **Kraken Futures:** 別のドメインと別の鍵。PF_ (USD 建て、複数の通貨を証拠金にできる無期限先物)・PI_ (コイン建て)・FF_ (期限付き) など。先物を出す会社は地域で違う: EU 以外は Payward Digital Solutions Ltd (バミューダ)、EU はキプロスの MiFID の会社、米国は 2026-06 から CFTC の規制の下の先物 (Bitnomial に上場、NinjaTrader Clearing 経由) (前の 2 つは公式ページの抜粋、米国は公式ブログの抜粋と報道)。**英国の個人・カナダの居住者は先物を使えない** (公式)。

## 手数料

公式の料率表 (https://www.kraken.com/pro/fees) による。30 日の取引額で段が下がる。

| | maker | taker |
|---|---|---|
| 現物 (Kraken Pro、$0〜) | 0.40% | 0.80% |
| 現物 ($2,500〜 / $10,000〜) | 0.30% / 0.22% | 0.60% / 0.38% |
| ステーブル・法定通貨どうしのペア (USDT/USD など) | 0.20% | 0.20% |
| 先物 (暗号資産・FX の perp、いちばん下の段) | 0.02% | 0.05% |

- 現物の maker は $10M 以上で 0%。先物の maker は $250M 以上でマイナス (−0.003%)。
- 簡単な画面 (Kraken アプリ) の perp は 開く 0.25%・閉じる 0.25% (公式)。
- 古い資料の「0.25% / 0.40%」は今の数字ではない。
- **API の `fees`・`fees_maker` 欄は 2026-09-08 に廃止され、空 (`[]`) で返る** (公式文書、実測でも空)。自分の料率は鍵の要る API で読む。

## 最小注文単位と刻み

公開 API の実値 (2026-12-12 10:20 UTC)。

| | 価格の刻み | 最小数量 | 最小金額 | その他 |
|---|---|---|---|---|
| 現物 BTC/USD (`XXBTZUSD`) | 0.1 USD | 0.00006 BTC | 0.5 USD | 数量は小数 8 桁。信用取引は最大 10 倍 (`leverage_buy`) |
| 先物 PF_XBTUSD | 1 USD | 0.0001 BTC (数量は小数 4 桁) | — | 1 枚 = 1 BTC 単位。最初の段の証拠金は 当初 1% / 維持 0.5% (100 倍)。建玉の上限 1,600 |

- 最小金額は USD 0.5・EUR 0.45・BTC 0.00002 など (公式ヘルプ)。下回ると「Cost minimum not met」で取り消される。
- 公式ヘルプの最小数量の記事は、本文の例 (BTC 0.0001) と表 (0.00006) が食い違っている。**`/AssetPairs` の `ordermin`・`costmin`・`tick_size` を読む。**

## API のレート制限

### 現物

公式 (https://docs.kraken.com/api/docs/guides/spot-rest-ratelimits 、 https://docs.kraken.com/api/docs/guides/spot-ratelimits) による。

- **鍵の要る REST (API キーごと):** 呼ぶたびにカウンターが +1 (取引履歴・台帳は +2)。カウンターは時間で減る。

| 本人確認の段 | 上限 | 減り方 |
|---|---|---|
| Starter | 15 | 毎秒 −0.33 |
| Intermediate | 20 | 毎秒 −0.5 |
| Pro | 20 | 毎秒 −1 |

  超えると `EAPI:Rate limit exceeded` で「数秒、続けるともっと長く」止められる (時間は書いていない)。

- **注文のカウンター (ペアごと、REST・WebSocket・FIX 共通):** 発注 +1。**取り消しは注文の古さで重さが違う**: 5 秒未満 +8、10 秒未満 +6、15 秒未満 +5、45 秒未満 +4、90 秒未満 +2、300 秒未満 +1。上限は Starter 60 (毎秒 −1)・Intermediate 125 (−2.34)・Pro 180 (−3.75)。ペアごとの注文の数の上限 60 / 80 / 225。超えると `EOrder:Rate limit exceeded`。
- **鍵の要らない API:** 1 秒 1 回くらいなら大丈夫 (公式ヘルプの抜粋で確認)。IP ごと。

### Kraken Futures

公式 (https://docs.kraken.com/api/docs/guides/futures-rate-limits) による。

- `/derivatives` の鍵の要る API: **10 秒あたり 500 の「費用」**。発注・変更・取消は 10、まとめ発注は 9 + 件数、口座・建玉・注文一覧は 2、全取消は 25。
- `/history`: 100 の枠を 10 分で 100 回復。
- 鍵の要らない API は数えない。超えると `apiLimitExceeded`。WebSocket は接続 100 本・1 秒 100 回。

## funding (Kraken Futures の PF_ 無期限)

公式の契約仕様 (2026-11-13 更新) による。

- **1 時間ごと** に受け払う。
- 計算: 1 分ごとのプレミアムを 60 個取り、真ん中の 30 個を平均し、8 で割る。例: プレミアム 0.36% → 0.045%/時。
- 上限: **±0.5%/時** (コイン建ての PI_ は ±0.25%/時。公式ヘルプの抜粋)。
- tickers API には 2 つの値がある: `relativeFundingRate` (価格に対する割合。画面の「funding rate」はこれ) と `fundingRate` (1 枚あたりの USD の額)。**年率にするときは `relativeFundingRate` を使う。**
- 実測 (2026-12-12 10:20 UTC、`/derivatives/api/v4/historicalfundingrates?symbol=PF_XBTUSD` の直近 2,160 回 = 2026-09-13〜12-12): 平均 +0.00090%/時 (年率 +7.9%)、マイナスは 16.9%。
- 実測 (同じ時刻): Futures の銘柄 215 (無期限 195、期限付き 20)。

## 清算 (Kraken Futures)

公式ヘルプ (抜粋で確認、原文の細部は未照合)。

- 口座全体で見る。維持証拠金を割ると一部を、清算の線を割ると全部を清算する。
- 「Equity Protection Process」: 清算 → 登録した流動性の提供者への割り当て → 巻き戻し、の順。
- 「保険基金」「自動デレバレッジ (ADL)」という名前の仕組みは見つからなかった (**未確認**)。
- 最大レバレッジは銘柄の区分で 5〜100 倍 (BTC・ETH・SOL は 100 倍) (公式の契約仕様)。地域ごとの個人向けの上限は **未確認**。

## 実測 (公開 API、2026-12-12 10:20 UTC)

スクリプト `scripts/exchanges2.py kraken`。

- 現物のペア: **1,438** (online 1,336・cancel_only 84・post_only 16・reduce_only 2)。ほかにトークン化資産のペア **356** (xStocks の `…xUSD` が 178)。
- 現物 USD 建ての 24h 出来高 (出来高 × 24h 平均価格): BTC 2.39 億ドル / USDT 1.09 億 / USDC 0.59 億 / EUR 0.43 億 / ETH 0.41 億 / SOL 0.25 億 / XRP 0.22 億 / ZEC 0.21 億。
- 先物 perp の 24h 出来高: PF_XBTUSD 2.63 億ドル / PF_ETHUSD 0.88 億 / PF_SOLUSD 0.54 億 / PF_ZECUSD 0.24 億 / PF_HYPEUSD 0.16 億。株の perp (PF_NVDAXUSD など) も上位 10 に入る。
- BTC の最良気配: 現物 XBT/USD 47,659.9 / 47,660.0 (幅 0.1 ドル = 0.02 bp、刻みいっぱい)。PF_XBTUSD 47,655 / 47,656 (幅 1 ドル = 0.21 bp、刻みいっぱい)。

## 既知の障害・事故

- **2023-02-09:** 米 SEC とステーキングの件で 3,000 万ドルを払って和解し、米国でのステーキングをやめた (SEC の発表、抜粋で確認)。
- **2023-11-20:** SEC が未登録の取引所として提訴。**2025-03-27 に取り下げ** (SEC の発表、抜粋で確認)。
- **2024-06:** バグを突かれて約 300 万ドル。突いたのはセキュリティ会社の CertiK で、のちに返した。Kraken は「恐喝」と呼び、CertiK は否定した (報道)。
- **2026-04 の報道:** サポートの担当者が約 2,000 口座の情報を不正に見ていた、資金への被害は無い、Kraken は脅しに応じない、と報じられた (報道。最初の通報の時期は報道で食い違い **未確認**)。
- 障害: 2025-10-17 にアプリの売買が約 3 時間止まった、2025-07-10 に先物の接続の不調が約 2 時間、など (障害を集めるサイトの記録。二次情報)。
- 日本: 2022-12-28 に撤退を発表し、2023-01-31 に金融庁の登録を抹消 (報道。2018 年に続く 2 回目)。
- 上場 (IPO): 2025-11 に非公開で申請したと 2026-04 に共同 CEO が認めた (報道)。2026-12-12 の時点で上場は確認できなかった。

## bot で使うときの注意

- **日本の居住者は使えない。** 公開 API を読むところまで。
- **現物と先物は API も鍵も別。** BTC は `XBT`、ペア名は `XXBTZUSD` のような古い形と `XBTUSD` の短い形が混ざる。
- **出してすぐ取り消す注文はカウンターを大きく使う** (5 秒未満の取消は +8)。板に並べて頻繁に出し直す使い方は、すぐ上限に当たる。
- **先物の funding は 1 時間ごと。** 8 時間の取引所と比べるときは 8 倍する。`fundingRate` (額) と `relativeFundingRate` (割合) を取り違えない。
- **現物の手数料が高い。** 最初の段の taker 0.80% は Binance・Bybit などの数倍。
- **トークン化株は既定の一覧に出ない。** `aclass_base=tokenized_asset` で別に読む。実測では 356 ペアのうち 318 が `post_only` (指値を置くだけで約定しない状態) だった。

## 出典

すべて 2026-12-12 に確認。

- 公開 API (実測): https://api.kraken.com/0/public/AssetPairs 、 https://api.kraken.com/0/public/AssetPairs?aclass_base=tokenized_asset 、 https://api.kraken.com/0/public/Ticker 、 https://api.kraken.com/0/public/Depth?pair=XBTUSD&count=1 、 https://futures.kraken.com/derivatives/api/v3/tickers 、 https://futures.kraken.com/derivatives/api/v3/instruments 、 https://futures.kraken.com/derivatives/api/v4/historicalfundingrates?symbol=PF_XBTUSD
- 手数料: https://www.kraken.com/pro/fees 、 https://www.kraken.com/en-us/features/fee-schedule 、 https://support.kraken.com/ca/articles/360048917612-Fee-schedule
- API の欄の説明 (fees の廃止): https://docs.kraken.com/api/docs/rest-api/get-tradable-asset-pairs
- レート制限: https://docs.kraken.com/api/docs/guides/spot-rest-ratelimits 、 https://docs.kraken.com/api/docs/guides/spot-ratelimits 、 https://docs.kraken.com/api/docs/guides/futures-rate-limits 、 https://support.kraken.com/articles/206548367 (抜粋)
- 最小注文: https://support.kraken.com/in/articles/12425041458708-cost-minimum-for-trading 、 https://support.kraken.com/articles/205893708-minimum-order-size-volume-for-trading
- 先物の仕様と funding: https://support.kraken.com/gb/articles/4844359082772-linear-multi-collateral-derivatives-contract-specifications 、 https://docs.kraken.com/api/docs/futures-api/trading/get-tickers
- 清算 (抜粋): https://support.kraken.com/au/articles/4402283092244-liquidation-faq-derivatives 、 https://support.kraken.com/ca/articles/360022835671-Equity-Protection-Process
- 使える国: https://support.kraken.com/articles/360001368823-geographic-restrictions-
- 先物を出す会社 (抜粋): https://support.kraken.com/fr/articles/payward-digital-solutions-ltd 、 https://blog.kraken.com/news/eu-mifid-license 、 https://blog.kraken.com/product/kraken-derivatives-us/first-cftc-regulated-perpetual-futures-for-us-traders
- EU の MiCA の認可: https://blog.kraken.com/news/mica-license-central-bank-of-ireland
- xStocks: https://blog.kraken.com/product/xstocks/tokenized-equities-now-available 、 https://blog.kraken.com/product/xstocks/24-7-on-kraken-pro
- SEC (抜粋): https://www.sec.gov/news/press-release/2023-25 、 https://www.sec.gov/enforcement-litigation/litigation-releases/lr-26278
- 報道: https://www.theblock.co/post/300888 (CertiK)、 https://www.theblock.co/post/397260/kraken-security-says-exchange-wont-negotiate-faces-extortion-threat (2026-04)、 https://www.cnbc.com/2022/12/28/crypto-exchange-kraken-to-close-japan-operations-after-mass-job-cuts.html (日本の撤退)、 https://www.semafor.com/article/04/14/2026/kraken-has-filed-confidentially-for-ipo-co-ceo-arjun-sethi-confirms (IPO)

## 検証

未検証 (書いた担当以外による照合はまだ)。
