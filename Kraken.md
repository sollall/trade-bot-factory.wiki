# Kraken

確認日: 2026-12-12、追記 2026-12-15 (数字は公式ページか公開 API で確かめたもの。確かめられなかったものは「未確認」と書いてある。報道などの二次情報はそうと書いてある。「2026-12-15 追記」と書いた箇所は 12-15 に確かめた分で、実測は 2026-12-14 22:20 UTC)

## ひとことで

- 米国の古参の中央集権型の取引所 (CEX)。**現物** (`api.kraken.com`) と **Kraken Futures** (`futures.kraken.com`) で **API も口座の作りも別**。
- 現物の手数料は Kraken Pro のいちばん下の段で **maker 0.40% / taker 0.80%** と高め。先物は maker 0.02% / taker 0.05%。
- 現物の鍵の要る API は **カウンター方式**: 呼ぶたびに数が増え、時間で減る。上限を超えると数秒以上止められる。注文には別のカウンターがあり、**出してすぐ取り消すと重く数えられる**。
- **日本の居住者は使えない** (公式の利用できない国に Japan)。米国でもニューヨーク州・メイン州は対象外。EU はアイルランド中央銀行の MiCA の認可 (2025-06-25 発表) で 30 か国をまとめて扱う。
- 無期限先物 (PF_) の funding は **1 時間ごと**。
- 現物の足は公開 API で **直近 720 本しか取れない** (1 分足なら 12 時間、1 時間足なら 30 日)。予定されたメンテナンスは 72 時間前から API に出る。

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
- 2026-12-15 追記: **先物の料率の段は鍵なしの API で読める** (`GET https://futures.kraken.com/derivatives/api/v3/feeschedules`、2026-12-14 22:20 UTC)。`Linear Multi-Collateral Rebate Fees` (PF_ 向けと読める名前の表) の段。30 日の取引額 (USD) で決まる。

| 取引額 | maker | taker |
|---|---|---|
| 0〜 | 0.0200% | 0.0500% |
| 500 万〜 | 0.0175% | 0.0450% |
| 1,000 万〜 | 0.0150% | 0.0400% |
| 1,500 万〜 | 0.0125% | 0.0350% |
| 2,500 万〜 | 0.0100% | 0.0300% |
| 5,000 万〜 | 0.0050% | 0.0250% |
| 1 億〜 | 0% | 0.0200% |
| 2.5 億〜 | −0.0030% | 0.0175% |
| 5 億〜 | −0.0050% | 0.0150% |
| 10 億〜 | −0.0060% | 0.0135% |
| 50 億〜 | −0.0060% | 0.0125% |

- 2026-12-15 検証: 公式の料率表 (https://www.kraken.com/pro/fees) を読み直すと、段は **現物と先物で 1 つの表にまとまっていて、「現物の 30 日取引額・先物の 30 日取引額・資産額」のどれかで上がる** 形。先物の段は上の API の表より細かい (例: 4,000 万ドルで 0.0075% / 0.0275%、7,500 万ドルで 0.005% / 0.0225%、1.5 億ドルで 0% / 0.018%、3 億ドルで −0.003% / 0.017%)。0〜5,000 万・1 億・2.5 億・5 億・10 億ドルの段の値は API の表と同じ。料率表のページには「634 ペアは全部の段で 0.02% 引き」(Discounted pairs) の欄もある。
- 同じ API には、上の段の払い戻しが大きい表 (`Incentive Rebate …`。2.5 億ドルから −0.005%、10 億ドルから −0.010%) と、簡単な画面向けの表 (`Consumer …`。maker・taker とも 0.25%) もある。どの口座にどの表が当たるかは API からは分からない (**未確認**)。ほかの場との比較は [[手数料の比較]]。

## 最小注文単位と刻み

公開 API の実値 (2026-12-12 10:20 UTC)。

| | 価格の刻み | 最小数量 | 最小金額 | その他 |
|---|---|---|---|---|
| 現物 BTC/USD (`XXBTZUSD`) | 0.1 USD | 0.00006 BTC | 0.5 USD | 数量は小数 8 桁。信用取引は最大 10 倍 (`leverage_buy`) |
| 先物 PF_XBTUSD | 1 USD | 0.0001 BTC (数量は小数 4 桁) | — | 1 枚 = 1 BTC 単位。最初の段の証拠金は 当初 1% / 維持 0.5% (100 倍)。建玉の上限 1,600 |

- 最小金額は USD 0.5・EUR 0.45・BTC 0.00002 など (公式ヘルプ)。下回ると「Cost minimum not met」で取り消される。
- 公式ヘルプの最小数量の記事は、本文の例 (BTC 0.0001) と表 (0.00006) が食い違っている。**`/AssetPairs` の `ordermin`・`costmin`・`tick_size` を読む。**
- 2026-12-15 追記 (`/AssetPairs`、2026-12-14 22:20 UTC): ペアは 1,440。**`status` が `online` でないものが 104 ある** (`cancel_only` 84・`post_only` 18・`reduce_only` 2)。一覧に載っていても売買できるとは限らないので、`status` を見る。
- 2026-12-15 追記: 現物 BTC/USD の信用取引の欄は `margin_call` 80・`margin_stop` 40 (証拠金の水準が 80% で警告、40% で強制決済と読める。欄の説明は文書で確かめておらず **推測**)、`long_position_limit` 350・`short_position_limit` 250 (建玉の上限。単位は **未確認**)。
- 2026-12-15 追記 (先物の `/v3/instruments`): 215 銘柄 (PF_ 195・FF_ 20) の最初の段の最大レバレッジは、50 倍が 69、20 倍が 65、10 倍が 57、25 倍が 20、100 倍が 3。分類は DeFi 50・Layer 1 48・Meme 15・xStocks 15・Equities 13 など。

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
- 2026-12-15 追記 (公式の API 文書と実測):
  - **足 (`/0/public/OHLC`) は直近の 720 本 + いまの 1 本だけ。** `since` を古くしても、それより前は返らない (取り続けるための引数で、さかのぼるためのものではない)。実測でも 1 分足は 721 本 (12-14 10:20〜22:20 UTC の 12 時間)、1 時間足は `since` に 2023 年の時刻を入れても 721 本 (11-14〜12-14 の 30 日) だった。**長い期間の検証に使う足は、自分でためるか別の手段が要る。**
  - 間隔は 1・5・15・30・60・240・1,440・10,080・21,600 分。最後の 1 本はまだ確定していない足。
  - **取引所の状態** は `GET /0/public/SystemStatus`。`online` (通常)・`maintenance` (止まっていて、発注も取り消しもできない)・`cancel_only` (取り消しだけ)・`post_only` (約定しない指値だけ置ける)。
  - 同じ応答の `upcoming_maintenance` に、**72 時間以内の予定されたメンテナンス** が出る (始まりと終わりの時刻、対象のサービス、いつまでに注文を取り消すべきか)。

### Kraken Futures

公式 (https://docs.kraken.com/api/docs/guides/futures-rate-limits) による。

- `/derivatives` の鍵の要る API: **10 秒あたり 500 の「費用」**。発注・変更・取消は 10、まとめ発注は 9 + 件数、口座・建玉・注文一覧は 2、全取消は 25。
- `/history`: 100 の枠を 10 分で 100 回復。
- 鍵の要らない API は数えない。超えると `apiLimitExceeded`。WebSocket は接続 100 本・1 秒 100 回。
- 2026-12-15 追記: 先物には銘柄ごとの状態を返す API がある (`GET /derivatives/api/v3/instruments/status`)。欄は `experiencingDislocation` (値のずれが起きているか)・`priceDislocationDirection`・`experiencingExtremeVolatility` (極端な値動きか)・`extremeVolatilityInitialMarginMultiplier` (そのときの当初証拠金の倍率)。12-14 22:20 UTC の PF_XBTUSD・PF_ETHUSD はどれも通常 (`false`、倍率 1)。それぞれの状態で何が制限されるかは、説明のページを開けず **未確認**。

## funding (Kraken Futures の PF_ 無期限)

公式の契約仕様 (2026-11-13 更新) による。

- **1 時間ごと** に受け払う。
- 計算: 1 分ごとのプレミアムを 60 個取り、真ん中の 30 個を平均し、8 で割る。例: プレミアム 0.36% → 0.045%/時。
- 上限: **±0.5%/時** (コイン建ての PI_ は ±0.25%/時。公式ヘルプの抜粋)。
- tickers API には 2 つの値がある: `relativeFundingRate` (価格に対する割合。画面の「funding rate」はこれ) と `fundingRate` (1 枚あたりの USD の額)。**年率にするときは `relativeFundingRate` を使う。**
- 実測 (2026-12-12 10:20 UTC、`/derivatives/api/v4/historicalfundingrates?symbol=PF_XBTUSD` の直近 2,160 回 = 2026-09-13〜12-12): 平均 +0.00090%/時 (年率 +7.9%)、マイナスは 16.9%。
- 実測 (同じ時刻): Futures の銘柄 215 (無期限 195、期限付き 20)。
- 2026-12-15 検証 (`/v3/instruments`、10:42 UTC): 213 銘柄 (無期限 195、期限付き 18)。期限付きが 2 減った (満期と思われる)。最初の段の最大レバレッジは 50 倍 67・20 倍 65・10 倍 57・25 倍 20・100 倍 3・5 倍 1。
- 2026-12-15 追記: 上限は銘柄ごとに `/v3/instruments` の `maxRelativeFundingRate` で読める。無期限 195 のうち **186 が 0.005 (±0.5%/時)**。残りは 0.001 が 3 (為替の PF_EURUSD・PF_GBPUSD・PF_CHFUSD)、0.01 が 2 (PF_KAIAUSD・PF_KAITOUSD)、0.02 が 1 (PF_IOTXUSD)、0.000007 が 3 (PF_OPENAIXUSD・PF_OURAXUSD・PF_MOONSHOTXUSD。名前からは未上場の会社の銘柄と読める。上限が小さく、funding がほとんど付かない設定。銘柄の性質は **推測**)。8 で割る係数も `fundingRateCoefficient` (PF_XBTUSD は 8) として出る。
- 2026-12-15 追記: 2 つの値の関係を実測で確かめた (12-14 22:20 UTC の PF_XBTUSD): `relativeFundingRate` −0.0000111 (−0.00111%/時) × 価格 約 46,320 ドル = −0.514 で、`fundingRate` −0.514 と合う。**`fundingRate` は 1 BTC あたり 1 時間の USD の額**。ほかの場との比較は [[fundingの比較]]。

## 清算 (Kraken Futures)

公式ヘルプ (抜粋で確認、原文の細部は未照合)。

- 口座全体で見る。維持証拠金を割ると一部を、清算の線を割ると全部を清算する。
- 「Equity Protection Process」: 清算 → 登録した流動性の提供者への割り当て → 巻き戻し、の順。
- 「保険基金」「自動デレバレッジ (ADL)」という名前の仕組みは見つからなかった (**未確認**)。
- 最大レバレッジは銘柄の区分で 5〜100 倍 (BTC・ETH・SOL は 100 倍) (公式の契約仕様)。地域ごとの個人向けの上限は **未確認**。
- 2026-12-15 追記: **証拠金の段は公開 API で読める** (`/v3/instruments` の `marginLevels`、PF_XBTUSD、2026-12-14 22:20 UTC)。建玉の大きさ (`numNonContractUnits`。USD の金額と読める) で上がる。

| 建玉 | 当初証拠金 | 維持証拠金 | 最大レバレッジ |
|---|---|---|---|
| 0〜 | 1% | 0.5% | 100 倍 |
| 100 万〜 | 2% | 1% | 50 倍 |
| 300 万〜 | 4% | 2% | 25 倍 |
| 500 万〜 | 5% | 2.5% | 20 倍 |
| 1,000 万〜 | 10% | 5% | 10 倍 |
| 3,000 万〜 | 20% | 10% | 5 倍 |
| 5,000 万〜 | 30% | 15% | 約 3.3 倍 |
| 1.5 億〜 | 50% | 25% | 2 倍 |

- 2026-12-15 追記: 同じ応答に **提供する会社・地域ごとの別の段** (`marginSchedules`) がある。PF_XBTUSD では、`europa`・`europa_crypto` は個人もプロも最初の段が 当初 10% / 維持 5% (**10 倍**)、`dlt`・`dlt_onboarding` は個人が 当初 50% / 維持 25% (**2 倍**)、プロが 当初 2% (50 倍)。**地域によって最大レバレッジは 100 倍よりずっと低い。** それぞれの名前がどの会社・地域を指すか (`europa` が EU と思われる) は文書で確かめておらず **推測**。
- 2026-12-15 追記: 維持証拠金はどの段も当初証拠金のちょうど半分。建玉の上限は `maxPositionSize` (PF_XBTUSD は 1,600)。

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
- **予定されたメンテナンスの例 (2026-12-15 追記、公開 API `SystemStatus` の `upcoming_maintenance`、12-14 22:20 UTC に取得):** 2026-12-15 08:16〜08:31 UTC に現物のサイトと API のメンテナンス (現物の売買・REST・WebSocket・FIX が対象、15 分)。同じ時間帯 (08:15〜08:30 UTC) に **先物は「取り消しだけ」** になる。どちらも「注文は 5 分前 (08:10・08:11 UTC) までに取り消すように」と出ていた。現物のメンテナンスに先物が連動して止まる形。実際にこのとおり行われたかは、取得の時点ではまだ先の予定で **未確認**。
- 日本: 2022-12-28 に撤退を発表し、2023-01-31 に金融庁の登録を抹消 (報道。2018 年に続く 2 回目)。
- 上場 (IPO): 2025-11 に非公開で申請したと 2026-04 に共同 CEO が認めた (報道)。2026-12-12 の時点で上場は確認できなかった。

## bot で使うときの注意

- **日本の居住者は使えない。** 公開 API を読むところまで。
- **現物と先物は API も鍵も別。** BTC は `XBT`、ペア名は `XXBTZUSD` のような古い形と `XBTUSD` の短い形が混ざる。
- **出してすぐ取り消す注文はカウンターを大きく使う** (5 秒未満の取消は +8)。板に並べて頻繁に出し直す使い方は、すぐ上限に当たる。
- **先物の funding は 1 時間ごと。** 8 時間の取引所と比べるときは 8 倍する。`fundingRate` (額) と `relativeFundingRate` (割合) を取り違えない。
- **現物の手数料が高い。** 最初の段の taker 0.80% は Binance・Bybit などの数倍。
- **足は 720 本しか取れない** (2026-12-15 追記)。1 時間足で 30 日。それより長い検証には使えない。取り続けるなら、応答の `last` を次の `since` にして欠かさず取る。
- **メンテナンスは API で先に分かる** (2026-12-15 追記)。`SystemStatus` の `upcoming_maintenance` を読み、始まる前に注文を取り消す。現物のメンテナンス中は先物も「取り消しだけ」になることがある。
- **`status` が `online` でないペアが 100 以上ある** (2026-12-15 追記)。`cancel_only`・`post_only`・`reduce_only` のペアは発注が通らないか、約定しない。
- **先物の最大レバレッジは地域で違う** (2026-12-15 追記)。API の `marginSchedules` に 10 倍・2 倍から始まる段がある。清算の値段を計算するなら、自分の口座に当たる段を使う。
- **トークン化株は既定の一覧に出ない。** `aclass_base=tokenized_asset` で別に読む。実測では 356 ペアのうち 318 が `post_only` (指値を置くだけで約定しない状態) だった。

## 出典

すべて 2026-12-12 に確認。

- 公開 API (実測): https://api.kraken.com/0/public/AssetPairs 、 https://api.kraken.com/0/public/AssetPairs?aclass_base=tokenized_asset 、 https://api.kraken.com/0/public/Ticker 、 https://api.kraken.com/0/public/Depth?pair=XBTUSD&count=1 、 https://futures.kraken.com/derivatives/api/v3/tickers 、 https://futures.kraken.com/derivatives/api/v3/instruments 、 https://futures.kraken.com/derivatives/api/v4/historicalfundingrates?symbol=PF_XBTUSD
- 手数料: https://www.kraken.com/pro/fees 、 https://www.kraken.com/en-us/features/fee-schedule 、 https://support.kraken.com/ca/articles/360048917612-Fee-schedule
- API の欄の説明 (fees の廃止): https://docs.kraken.com/api/docs/rest-api/get-tradable-asset-pairs
- 2026-12-15 に確認 (追記分): 足の決まり https://docs.kraken.com/api/docs/rest-api/get-ohlc-data 、 取引所の状態 https://docs.kraken.com/api/docs/rest-api/get-system-status 、 実測 https://api.kraken.com/0/public/OHLC?pair=XBTUSD&interval=1 、 https://api.kraken.com/0/public/OHLC?pair=XBTUSD&interval=60&since=1700000000 、 https://api.kraken.com/0/public/SystemStatus 、 https://api.kraken.com/0/public/AssetPairs 、 先物の料率の段 https://futures.kraken.com/derivatives/api/v3/feeschedules 、 証拠金の段・funding の上限 https://futures.kraken.com/derivatives/api/v3/instruments 、 銘柄の状態 https://futures.kraken.com/derivatives/api/v3/instruments/status 、 funding の 2 つの値 https://futures.kraken.com/derivatives/api/v3/tickers/PF_XBTUSD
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

- 2026-12-15: 別の目で確認。公開 API (`/0/public/AssetPairs` 全体と XBTUSD、`SystemStatus`、先物の `/v3/instruments`・`/v3/feeschedules`) と、公式の文書 (spot-ratelimits・spot-rest-ratelimits・futures-rate-limits・get-ohlc-data の原文の Markdown)、料率表のページを読んで突き合わせた。現物 BTC/USD の刻み 0.1・最小 0.00006 BTC・最小金額 0.5 USD・小数 8 桁・最大 10 倍・`margin_call` 80 / `margin_stop` 40・建玉の上限 350 / 250・`fees` 欄が空、ペア 1,440 (online 1,336・cancel_only 84・post_only 18・reduce_only 2)、鍵の要る REST のカウンター (15 / −0.33、20 / −0.5、20 / −1)、注文のカウンターの取り消しの重さ (+8〜+1) と上限 60 / 125 / 180・減り方 −1 / −2.34 / −3.75、先物の 500 / 10 秒とまとめ発注 9 + 件数、足は直近 720 本 + 1、PF_XBTUSD の刻み 1 USD・小数 4 桁・建玉の上限 1,600・係数 8・funding の上限 0.005 と証拠金の 8 段、funding の上限の分布 (0.005 が 186 など)、先物の料率の API の表、料率表の最初の 3 段 (現物 0.40 / 0.80・0.30 / 0.60・0.22 / 0.38、先物 0.02 / 0.05) と現物の maker が 1,000 万ドルで 0%、は同じ値だった。直したのは 2 点: (1) 料率表のページでは先物の段が API の表より細かく、現物・先物・資産額の 1 つの表で決まることを書き足した、(2) 先物の銘柄数が 215 → 213 (期限付き 20 → 18) に変わっていたので書き足した。清算のヘルプ、先物の銘柄の状態の意味、使える国、SEC・CertiK・2026-04 の件・障害の記録は、今回は確かめていない。
