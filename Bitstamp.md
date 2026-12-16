# Bitstamp

確認日: 2026-12-16 (数字は公開 API・公式の API 文書・公式の PDF で確かめたもの。公式サイトの料率表などはボット対策で中身を読めず、検索結果の抜粋や報道で補った箇所はそう書いてある。確かめられなかったものは「未確認」。実測は 2026-12-16 03:25〜03:31 UTC。そのとき BTC は約 44,650 ドルで、24 時間で −1.5%)

## ひとことで

- 2011 年からある老舗の中央集権型の取引所 (CEX)。**2025-06-02 に Robinhood が買収を終え** (現金 2 億ドル)、いまは「Bitstamp by Robinhood」。
- 公開 API の市場は **278**: 現物 254 (USD 建て 115・EUR 建て 111・GBP 建て 4 など) と **無期限先物 24** (全部 USD 建て。暗号資産 17 と、金・銀・原油・QQQ・EWY・EUR/USD)。先物は EU 向け (スロベニアの MiFID の会社)。
- 現物の最小注文額は **どのペアも 10** (USD・EUR・GBP)。BTC/USD の価格の刻みは 0.01 ドル。先物 BTC/USD-PERP は 1 ドル刻み・最大 10 倍。
- 先物の funding は **8 時間ごと** (00・08・16 時 UTC)。先物の手数料は maker −0.005% (払い戻し)・taker 0.015% (公式ページの検索抜粋)。現物の手数料の段は **未確認** (最初の段の taker は 0.40% という二次情報が多い)。
- **足は 2011-08 まで鍵なしで遡れる** (1 分足も)。長い期間の米ドル建ての値を取るのに向く。レート制限は **1 秒 400 回・10 分 10,000 回**。
- **米ドル建て BTC の指数の材料として広く使われる**: CME CF の BRR (CME の BTC 先物の清算値) に 2016 年から入っており、OKX の BTC-USD 指数・Binance のコイン建て BTCUSD の指数・KuCoin の XBTUSDM にも入っている (下の「指数の材料としての使われ方」)。

## 仕組み

- 板方式の CEX。資産は取引所が預かる。現物は「Pro」(板に注文を出す) と「Basic」(スプレッド込みの値段で売買) の 2 つの画面がある (公式 FAQ の検索抜粋)。
- **公開 API:** `https://www.bitstamp.net/api/v2/...` (鍵なし)。銘柄の一覧は `/markets/` (`/trading-pairs-info/` は 2024-10 に古いものとされ、2024 年末で保証が切れた。実測ではまだ返る)。WebSocket もある。
- **会社は住所で分かれる** (公式 API 文書の末尾の表記): EU は Bitstamp Europe S.A. (ルクセンブルク。CSSF の MiCA の CASP の免許 N00000003)、英国は Bitstamp UK Ltd (FCA に登録)、米国は Bitstamp USA, Inc. (ニューヨーク州の BitLicense と送金業の免許)、シンガポールは Bitstamp Asia (MAS の主要決済機関)、それ以外は Bitstamp Global Ltd (英領バージン諸島)。
- **無期限先物** は Bitstamp Financial Services Ltd. (スロベニア・リュブリャナ、証券市場庁 ATVP の MiFID の投資会社。公式 API 文書の末尾の表記で確認) が出す。EU 向け。暗号資産の perp は 2025 年に始まり (API の変更履歴で 2025-06-16 に先物の API を追加)、**2026-07-01 に金・銀・WTI・Brent・QQQ・EWY・EUR/USD の perp を足した** (報道。API の変更履歴でも 2026-07-01 に `asset_class`・`has_market_hours` の欄と「市場時間」の API を追加)。参照する指数は Kaiko の指数 (報道。公式の文面では「独立したベンチマークの指数」としか読めず、Kaiko の名前は **未確認**)。
- Robinhood の EU のアプリの perp は、Bitstamp の取引所に注文を回している (報道)。

## 手数料

公式の料率表 (https://www.bitstamp.net/fee-schedule/) はボット対策の画面が返り、中身を読めなかった (2026-12-16)。以下は検索結果の抜粋と二次情報。

| | maker | taker | 出どころ |
|---|---|---|---|
| 現物 (いちばん下の段、30 日の取引額 1 万ドル未満) | 0.30% | 0.40% | レビュー記事など複数 (二次情報) |
| 現物 (いちばん上の段) | 0% | 0.03% | 料率表の検索抜粋に「taker は 0.03%〜0.40%」 |
| 無期限先物 | **−0.005%** (払い戻し) | **0.015%** | 公式の perp のページの検索抜粋。maker の段は無い |

- 段の途中の値は二次情報どうしで食い違う (例: 1 万ドルで 0.20% / 0.30%、10 万ドルで 0.10% / 0.20% とする記事がある一方、最初の段を 0.50% とする記事もある)。**段の細部は未確認。** 料率表の抜粋には「通常・USDT・RLUSD のペアで表が分かれる」とある。
- 公式 FAQ の抜粋に「maker 0.02%・taker 0.04%」という数字も出てくるが、どの条件の値かは読めず **未確認**。
- 自分の料率は鍵の要る API (`POST /api/v2/fees/trading/`) で市場ごとに読める (公式 API 文書)。
- ほかの場との比較は [[手数料の比較]]。

## 最小注文単位と刻み

公開 API `/markets/` の実値 (2026-12-16 03:25 UTC)。

| | 価格の小数 | 数量の小数 | 最小注文額 | その他 |
|---|---|---|---|---|
| 現物 BTC/USD (`btcusd`) | 2 (0.01 USD) | 8 | 10 USD | |
| 現物 BTC/EUR・BTC/GBP | 2 | 8 | 10 EUR・10 GBP | |
| 現物 ETH/USD | 2 | 6 | 10 USD | |
| 現物 USDT/USD・USDC/USD・EUR/USD | 5 | 5 | 10 USD | |
| 先物 BTC/USD-PERP | 0 (1 USD) | 5 | 10 USD | 数量 0.00001〜20 BTC、1 回の注文は 100 万ドルまで、最大 10 倍 |

- 最小注文額は **USD・EUR・GBP 建ての 254 市場すべてで 10**。BTC 建ては 0.00005 BTC、ETH 建ては 0.002 ETH。
- **成行注文ができない市場が 65 ある** (`instant_and_market_orders` が `Disabled`。指値だけ)。新しく載った銘柄 (ASTER・WLFI・MEGA・MON など) と、EUR 建ての小さい銘柄に多い。売買そのものが止まっているのが 2 (PNUT/USD・PNUT/EUR)、板が止まっているのが 1 (ZK/EUR)。
- 現物 254 の建て通貨: USD 115・EUR 111・USDT 7・USDC 6・GBP 4・BTC 3・RLUSD 3・EURC 2・EURCV 2・ETH 1。GBP 建ては BTC・ETH・XRP・LINK の 4 つだけ。
- 先物 24 の最大レバレッジ: 暗号資産と QQQ・EUR/USD は 10 倍、金・銀・WTI・Brent・EWY は 5 倍。株・商品・為替の 7 つは `has_market_hours` が `True` で、売買は 24 時間 7 日だが、元の指数が出ない時間がある (`/derivatives/market_hours/` に 30 日先までの予定。GOLD は毎日 22:00〜23:00 UTC が止まる時間)。

## API のレート制限

公式 API 文書 (https://www.bitstamp.net/api/ 、2026-12-16 に読んだ) による。

- **すべての利用者が 1 秒 400 回まで、既定で 10 分 10,000 回まで。** 個別の契約で上げられる。リアルタイムの値は WebSocket を使うように、とある。
- 超えると `400.067` (利用者の上限)・`400.068` (市場ごとの上限) などのエラー。市場ごとの上限の値は文書に無く **未確認**。
- 応答のヘッダーに残りの回数は出ていなかった (実測)。
- Bitstamp のデータを商用に使う (配る・指数を作るなど) ときは、データの使用契約を結ぶように、と文書にある。

### 足と過去のデータ (実測)

- `/ohlc/{市場}/?step=&limit=&start=&end=`。`step` は 60・180・300・900・1,800・3,600・7,200・14,400・21,600・43,200・86,400・259,200 秒、`limit` は 1〜1,000。
- **`start` を付けると、その時刻から `limit` 本ぶんの窓の中の足を返す。** `start=0` は空で返る (窓の中に足が無いため)。遡るときは古い時刻から順にずらして取る。
- **どこまで遡れるか** (2026-12-16 実測):

| 市場 | 最初の足 |
|---|---|
| BTC/USD | **2011-08-18** (日足)。1 分足も 2011-08-22 から返る |
| BTC/EUR | 2016-04-16 |
| ETH/USD | 2017-08-16 |
| BTC/GBP | 2020-05-28 |
| USDC/USD | 2023-03-10 の 1 時間足は返る ([[USDC]] で使った) |
| BTC/USD-PERP | 2024-09-27 (値 60,000・出来高 0.001 の試しの約定と思われる足から。出来高が月 100 万ドルを超えたのは 2025-07、1 億ドルを超えたのは 2025-10) |

- 約定の無い時間も、前の値で埋めた出来高 0 の足が返る (2011 年の 1 分足で確認)。
- 足以外の過去のデータは短い: 約定の一覧 `/transactions/` は「直近 1 分・1 時間・1 日」のどれか。funding の履歴は 30 日まで (下)。

## funding (無期限先物)

- **8 時間ごと。** 履歴の間隔は 28,800 秒 (00:00・08:00・16:00 UTC)。現在の値は `GET /api/v2/funding_rate/{市場}/` (次の時刻 `next_funding_time` も出る)、履歴は `/funding_rate_history/{市場}/`。
- **履歴は直近 100 回 (約 33 日) しか返らない。** 文書には「30 日まで」とある。`limit=1000` を付けたらエラーが返った。長い期間の分析には、自分でためる必要がある。
- 実測 (2026-11-13 00:00〜12-16 00:00 UTC の 100 回):

| | 1 回の平均 | 年率にすると | マイナスの回 | ちょうど 0 の回 | 最大 / 最小 |
|---|---|---|---|---|---|
| BTC/USD-PERP | +0.0062% | +6.8% | 4% | 26% | +0.047% / −0.009% |
| ETH/USD-PERP | +0.0015% | +1.7% | 11% | 49% | +0.012% / −0.014% |
| SOL/USD-PERP | −0.0036% | −4.0% | 48% | 39% | +0.034% / −0.048% |

- API の値 (例: `0.000053`) は **割合** と読んで % にした (年率 +6.8% は [[Kraken]] の BTC の実測 +7.9% と同じくらいで、割合と読むのが自然)。単位は文書に書いておらず **推測**。
- **ちょうど 0 の回が多い** (ETH は半分)。小さいずれを 0 に切る幅があるように見えるが、計算式は公式の文面を読めず **未確認**。
- ほかの場との比較は [[fundingの比較]]。

## 清算 (無期限先物)

- **証拠金の段は鍵なしの API で読める** (`GET /api/v2/margin_tiers/`、2026-12-16 03:30 UTC)。BTC/USD-PERP (ETH も同じ):

| 建玉 (USD) | 最大レバレッジ | 当初証拠金 | 維持証拠金 | 手仕舞い (close out) |
|---|---|---|---|---|
| 0〜100 万 | 10 倍 | 10% | 5% | 2.5% |
| 100 万〜150 万 | 7 倍 | 14.29% | 7.15% | 3.58% |
| 150 万〜250 万 | 5 倍 | 20% | 10% | 5% |
| 250 万〜500 万 | 4 倍 | 25% | 12.5% | 6.25% |
| 500 万〜1,000 万 | 3 倍 | 33.34% | 16.67% | 8.34% |
| 1,000 万〜2,000 万 | 2 倍 | 50% | 25% | 12.5% |
| 2,000 万〜 | 1 倍 | 100% | 50% | 25% |

- 維持証拠金は当初の半分、手仕舞いの水準はさらにその半分。GOLD/USD-PERP は 250 万ドルまで 5 倍から始まる。
- 証拠金は分離 (`ISOLATED`) の例が文書に出てくる。全体 (cross) があるか、保険基金・自動デレバレッジがあるかは **未確認**。
- 実測 (同じ時刻) の BTC/USD-PERP の建玉は 449 BTC (約 2,000 万ドル)。指数 44,691.8・マーク 44,689.8。

## 実測 (公開 API、2026-12-16 03:25〜03:31 UTC)

スクリプト `scripts/bitstamp_spec.py`。

- 24h 出来高 (出来高 × 24h の加重平均価格、USD 換算): **現物の合計 約 3.9 億ドル、先物の合計 約 3.3 億ドル。**
  - 上位: BTC/USD-PERP 2.26 億 / BTC/USD 1.55 億 / ETH/USD-PERP 0.47 億 / USDT/EUR 0.43 億 / ETH/USD 0.38 億 / USDT/USD 0.26 億 / SOL/USD-PERP 0.23 億 / BTC/EUR 0.18 億 / SOL/USD 0.18 億 / XRP/USD 0.14 億。
  - **先物の BTC の出来高が現物を上回る。** 先物の BTC の月の出来高 (日足の出来高 × 終値の合計) は 2026-10 に約 5.1 億ドル、11 月に約 17 億、12 月は 16 日までで約 29 億ドルと、ここ 2 か月で急に増えた。
  - 現物 254 のうち 79 は 24h の出来高が 1,000 ドル未満。
  - 先物の株・商品・為替は小さい (SILVER 90 万・QQQ 77 万・GOLD 26 万・EUR/USD 2 万ドル)。
- BTC の最良気配: 現物 BTC/USD 44,644.21 / 44,644.22 (幅 0.01 ドル、刻みいっぱい)。BTC/USD-PERP 44,658 / 44,659 (幅 1 ドル = 0.22 bp、刻みいっぱい)。2026-12-16 03:33 UTC に取り直すと先物は 44,728 / 44,731 (幅 3 ドル = 0.67 bp) で、先物の幅はいつも刻みいっぱいではない (現物は 0.01 ドルのままだった)。
- 通貨 (`/currencies/`) は 174。

## 指数の材料としての使われ方

[[オラクルの比較]] には Bitstamp は出てこない (あのページの表は USDT 建ての先物と DEX が中心で、Bitstamp を材料にする所が無い)。確かめると、**米ドル建ての指数** に多く入っている。

| 指数 | Bitstamp の扱い | 出どころ・確認日 |
|---|---|---|
| CME CF Bitcoin Reference Rate (BRR、BRRNY、BRRAP) と Real Time Index (BRTI) | **2016-11-14 の最初から構成員**。停止の記録なし。ほかは Coinbase・Kraken・Gemini・LMAX Digital・Bullish・Crypto.com (itBit は 2026-07-27 に停止) | CF Benchmarks の構成員の一覧 v13.7 (2026-08-24) |
| CME CF Ether-Dollar (ETHUSD_RR・RTI) | 2018-05-14 から構成員 | 同上 |
| CME CF の LTC・ADA・AVAX・SUI・DOT・POL・ARB・ONDO・UNI・CHZ など | 構成員 (2025-08・2026-02・2026-06 に足された分を含む)。CHZ・CRV・SNX では 2024-11-25 に一度停止された | 同上の変更履歴 |
| OKX の指数 BTC-USD | 重み 18.2% (Kraken・Crypto.com・Coinbase 各 27.3%) | 公開 API `index-components`、2026-12-16 03:29 UTC |
| OKX の指数 USDT-USD | 重み 20% (Kraken・Coinbase 各 30%、OKX の BTC/USD から出す値 20%) | 同上 |
| OKX の BTC-USDT・ETH-USD・XRP-USD | 入っていない | 同上 |
| Binance のコイン建て先物の指数 | 20 銘柄のうち 9 に入る: BTCUSD 16.7%・ETHUSD 14.3%・XRPUSD 50%・BCH・LTC・XLM 各 40%・ADA・LINK・UNI 各 33.3% | 公開 API `dapi/v1/constituents`、同じ時刻 |
| Binance の USDT 建て BTCUSDT の指数 | 入っていない | `fapi/v1/constituents`、同じ時刻 |
| KuCoin のコイン建て先物 | 733 銘柄のうち 4 (XBTUSDM・XBTMZ26・ETHUSDM・XRPUSDM) の材料に入る | 公開 API の `sourceExchanges`、同じ時刻。[[KuCoin]] の記述と合う |
| Bybit の BTCUSDT の指数 | 入っていない | 公開 API `index-price-components`、同じ時刻 |

- **意味:** Bitstamp の BTC/USD・XRP/USD・USDT/USD の板が一時的に外れると、CME の BTC 先物の清算値や、Binance・OKX・KuCoin のコイン建て先物のマーク価格に (重みの分だけ) 響く。逆に USDT 建ての先物の指数にはほとんど入っていない。
- Deribit の指数に入っているかは **未確認** (公開 API で構成を読めなかった)。

## 既知の障害・事故

- **2014-02:** DoS 攻撃を理由に出金を一時止めた (報道)。
- **2015-01-04〜09:** 運用用の財布 (ホットウォレット) が破られ、**19,000 BTC 未満 (当時 約 500 万ドル)** を盗まれた。01-05 にサービスを止め、01-09 に再開。止める前に預かっていた客の BTC は全額守ると発表 (報道)。
- **2023-08:** 米国の利用者向けに AXS・CHZ・MANA・MATIC・NEAR・SAND・SOL の売買を止めた (SEC がこれらを証券と主張したのを受けて)。保有と出金はできた。2023-09-25 で米国の ETH のステーキングをやめた (報道)。
- **2024-07-25:** Mt. Gox の弁済の配布を始めた (受け取り先の取引所の 1 つ。英国の客は別の日程) (報道)。
- **2024-11-25:** CF Benchmarks が CHZ・CRV・SNX の指数で Bitstamp を構成員から一時停止 (上の一覧の変更履歴)。理由は書かれていない。
- **2026-03-19:** 現物の板と気配のデータが約 33 分途切れた (データ会社の状態ページの記録。二次情報)。
- 2024 年以降に罰金・資金の流出の確かな報道は、探した範囲では見つからなかった。過去の事故の一覧は [[障害と事故の年表]]。

## 使える国

- 米国 (ニューヨーク州の BitLicense あり)・英国・EU (MiCA)・シンガポール、その他は英領バージン諸島の会社 (上の「仕組み」)。
- **無期限先物は EU の対象の客だけ** (スロベニアの MiFID の会社。Robinhood の告知で「EU で順に」)。英国・米国では使えないと読めるが、国ごとの一覧は **未確認**。
- **日本:** 金融庁の暗号資産交換業者の登録一覧 (2026-10-31 現在、27 社) に Bitstamp も Robinhood も載っていない。日本の居住者の口座を受け付けるかは、公式の国の一覧を読めず **未確認** (二次情報のサイトどうしで食い違う)。ほかの国との比較は [[国の違い]]。

## bot で使うときの注意

- **日本の居住者は日本の登録業者ではない。** このページの範囲では公開 API を読むところまで。
- **長い期間の米ドル建ての足が鍵なしで取れる** (BTC/USD は 2011 年から、1 分足も)。USD 建ての板が USDT 建てより早く・深く外れた例 ([[USDC]] の 2023-03、[[USDT]] の 2022-05) を確かめるのに使える。ただし古い時期の板は薄く、出来高 0 の埋めた足も混ざる。
- **`start` だけで遡ると、その時刻から 1,000 本ぶんしか返らない。** 窓をずらしながら取る。`start=0` は空。
- **funding の履歴は約 33 日 (100 回) しか取れない。** 比べるなら自分でためる。8 時間ごとで、1 時間ごとの場と比べるときは 8 で割る。値の単位は **推測** (割合)。
- **成行ができない市場が 65 ある** (`instant_and_market_orders`)。新しい銘柄は指値だけのことが多い。
- **最小注文額は 10 ドル (10 ユーロ・10 ポンド) と大きめ。** Kraken の 0.5 ドルより 20 倍大きい。
- **先物は分離証拠金の段が建玉 100 万ドルから下がる** (10 倍 → 7 倍)。株・商品の perp は元の指数が止まる時間があり、`/derivatives/market_hours/` を読む。
- **指数の材料になっている板** なので、ここの値の外れはほかの場のマーク価格にも響く (上の表)。ここだけの値の外れを「歪み」と見る前に、ほかの USD 建ての場 ([[Coinbase]]・[[Kraken]]) と比べる。
- 公式サイトの料率表・FAQ はボット対策で、スクリプトから読めない。手数料は鍵の要る API で読む。

## 出典

すべて 2026-12-16 に確認。

- 公開 API (実測): https://www.bitstamp.net/api/v2/markets/ 、 https://www.bitstamp.net/api/v2/ticker/ 、 https://www.bitstamp.net/api/v2/currencies/ 、 https://www.bitstamp.net/api/v2/order_book/btcusd/ 、 https://www.bitstamp.net/api/v2/order_book/btcusd-perp/ 、 https://www.bitstamp.net/api/v2/ohlc/btcusd/?step=86400&limit=1000&start=1293840000 、 https://www.bitstamp.net/api/v2/funding_rate/btcusd-perp/ 、 https://www.bitstamp.net/api/v2/funding_rate_history/btcusd-perp/ 、 https://www.bitstamp.net/api/v2/margin_tiers/ 、 https://www.bitstamp.net/api/v2/derivatives/market_hours/goldusd-perp/
- API 文書 (レート制限・足の引数・funding の履歴の期間・変更履歴・会社と免許の表記): https://www.bitstamp.net/api/
- 手数料 (検索結果の抜粋。ページ本体はボット対策で読めず): https://www.bitstamp.net/fee-schedule/ 、 https://www.bitstamp.net/perpetual-futures/ 、 https://www.bitstamp.net/faq/what-is-the-difference-between-maker-and-taker-fees/ 、 https://www.bitstamp.net/faq/does-the-fee-structure-change-depending-on-the-app-dashboard-view-simple-pro/ 。二次情報: https://university.cex.io/bitstamp-review/
- Robinhood の買収: https://robinhood.com/us/en/newsroom/robinhood-completes-acquisition-of-bitstamp/ (2025-06-02 付けで完了の発表。額は書いていない)、 https://www.theblock.co/post/356701/robinhood-bitstamp-acquisition (2 億ドル)。現金での支払いは 2024-06 の合意の報道 (例: https://fortune.com/crypto/2024/06/06/robinhood-bitstamp-crypto-deal-200million/ 。検索結果の抜粋で確認)
- 先物 (報道): https://www.banklesstimes.com/?p=88136 (2026-07-01 の株・商品・為替の perp、Kaiko)、 https://cryptonews.com/news/bitstamps-mifid-mtf-license-opens-the-door-to-eu-crypto-derivatives/ (MiFID の免許)、 https://decrypt.co/327523/robinhood-launches-tokenized-stock-perpetual-futures-trading-europe
- 指数: CF Benchmarks の構成員の一覧 https://docs.cfbenchmarks.com/CME%20CF%20Constituent%20Exchanges.pdf (v13.7、2026-08-24)。 公開 API: https://www.okx.com/api/v5/market/index-components?index=BTC-USD 、 https://dapi.binance.com/dapi/v1/constituents?symbol=BTCUSD 、 https://fapi.binance.com/fapi/v1/constituents?symbol=BTCUSDT 、 https://api-futures.kucoin.com/api/v1/contracts/active 、 https://api.bybit.com/v5/market/index-price-components?indexName=BTCUSDT
- 事故 (報道): https://techcrunch.com/2015/01/05/bitstamp-bitcoin-exchange-hack/ 、 https://thenextweb.com/news/5-million-stolen-bitcoin-exchange-bitstamp-hack-attack (2015-01)、 https://blockworks.co/news/bitstamp-delists-tokens 、 https://blockworks.co/news/bitstamp-eth-staking (2023)、 https://www.theblock.co/news/markets/2024-07-24-mt-gox-creditors-to-start-receiving-bitcoin-and-bitcoin-cash-from-bitstamp-on-thursday-307240 (Mt. Gox)、 https://isdown.app/status/coin-metrics/incidents/557171-data-outage-at-bitstamp (2026-03、二次情報)
- 日本の登録一覧: https://www.fsa.go.jp/menkyo/menkyoj/kasoutuka.pdf (2026-10-31 現在)

## 検証

検証日: 2026-12-16。書いた担当とは別の担当が、公開 API を取り直し (`scripts/bitstamp_spec.py` を 03:33 UTC に流し直し、OKX・Binance (dapi の 20 銘柄すべて と fapi)・KuCoin・Bybit の指数の構成を 03:34 UTC に取り直し)、出典を開き直して約 70 点を照合した。

- 同じだったもの: 市場 278 とその内訳 (現物 USD 115・EUR 111・USDT 7・USDC 6・GBP 4・BTC 3・RLUSD 3・EURC 2・EURCV 2・ETH 1、先物 USD 24)、状態 (成行不可 65・売買停止 2・板停止 1)、最小注文額 10 が 254 市場、BTC/USD・BTC/EUR・BTC/GBP・ETH/USD・BTC/USD-PERP の小数と上下限、先物 24 の種類と最大レバレッジ (暗号資産 17)、24h 出来高の合計 (現物 3.9 億・先物 3.3 億) と上位 10、証拠金の 7 段、funding の 100 回 (2026-11-13〜12-16) の平均・年率・マイナスとゼロの割合・最大 / 最小 (3 銘柄)、足の最初の日 (BTC/USD 2011-08-18、1 分足 2011-08-22、BTC/EUR・BTC/GBP・BTC/USD-PERP)、OKX の BTC-USD 18.2%・USDT-USD 20% と BTC-USDT・ETH-USD・XRP-USD に無いこと、Binance のコイン建て 20 のうち 9 と各重み、fapi の BTCUSDT と Bybit の BTCUSDT に無いこと、KuCoin の 733 のうち 4。
- 公式 API 文書 (原文の HTML) で確かめたもの: 会社と免許の表記 (Europe S.A. の N00000003、UK Ltd の FCA 登録、USA の NYDFS、Asia の MAS、Global の BVI)、先物の会社 (Bitstamp Financial Services Ltd.、ATVP の MiFID の投資会社)、1 秒 400 回・10 分 10,000 回、エラー 400.067 / 400.068、funding の履歴の「30 日まで」、変更履歴の 2024-10-15 (`/trading-pairs-info/`)・2025-06-16 (先物の API)・2026-07-01 (`asset_class` などと市場時間の API)。
- CF Benchmarks の構成員の一覧 (v13.7、2026-08-24) の PDF を読み直し: BRR / BRTI に 2016-11-14 から (停止なし)、ETHUSD に 2018-05-14 から、itBit の 2026-07-27 の停止、CHZ・CRV・SNX の 2024-11-25 の停止 (CHZ は 2026-06-08 に戻った)。
- Robinhood の買収: 完了は 2025-06-02 (Robinhood の発表の日付)、2 億ドルは The Block。現金での支払いは 2024 年の合意の報道 (検索結果の抜粋) で、原文は開いていない。
- 2015-01 の流出: TechCrunch で「19,000 BTC 未満・約 500 万ドル、01-04 に財布が破られ 01-05 09:00 UTC に停止、01-09 に再開、停止前の残高は全額守る」を確認。The Next Web も 19,000 BTC 未満・約 500 万ドル。
- 直したもの: (1) 先物の板の幅に、取り直したら 3 ドル (0.67 bp) だったことを書き足した (いつも刻みいっぱいではない)、(2) 先物の会社の名前と、公式 API 文書でも確かめられることを書き足した、(3) 買収の出典に、どの出典が何を言っているかを書き足した。
- 既存のページとの突き合わせ: [[KuCoin]] (XBTUSDM の材料)、[[USDC]] (2023-03 の Bitstamp の安値)、[[USDT]] (2022-05)、[[Kraken]] (funding 年率 +7.9%・最小金額 0.5 USD) と食い違いは無かった。[[障害と事故の年表]] には 2015-01 の流出が載っていない (食い違いではない)。
- 残った未確認: 手数料の段 (料率表はボット対策で読めず、今回も開いていない)、先物の手数料 (公式ページの検索抜粋のまま)、先物の参照指数が Kaiko であること、cross 証拠金・保険基金・自動デレバレッジ、先物を使える国の一覧、日本の居住者の扱い、funding の値の単位 (割合と読むのは推測)、2026-03-19 の 33 分の途切れ (二次情報)、2014-02・2023・2024-07 の報道の各記事 (今回は開いていない)、MiFID の免許の報道 (cryptonews は 403 で読めず、ほかの報道の検索結果で同じ内容)。
