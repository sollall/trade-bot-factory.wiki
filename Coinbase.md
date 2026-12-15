# Coinbase

確認日: 2026-12-06、2026-12-15 に追記 (公開 API の値と docs.cdp.coinbase.com の数字はこの日に確かめたもの。coinbase.com と help.coinbase.com のページは自動の取得を拒否 (HTTP 403) され、原文を読めていない。そこにしか無い数字は「未確認」か「報道による」と書いてある。「2026-12-15 追記」と書いた箇所は 12-15 に確かめた分で、実測は 2026-12-15 02:49〜02:56 UTC。BTC-USD は約 45,260 で、直前 24 時間の高値 47,658・安値 45,000 と下げていた。追記分は末尾の「検証」の対象にまだ入っていない)

## ひとことで

- 米国の上場企業が運営する中央集権型の取引所 (CEX)。**板方式**で、約定は取引所の中で行われる。
- このリポジトリのコードでは、**現物 `BTC-USD` / `ETH-USD` の価格と足の取得元** (Coinbase Exchange の公開 API `https://api.exchange.coinbase.com`)。発注先ではない。
- 建値は **米ドル (USD)**。Binance の USDT 建てとは水準が少しずれる (確認時は約 −5〜−10 bps)。
- 足は **1 回 300 本まで**、粒度は **1 分・5 分・15 分・1 時間・6 時間・1 日の 6 種類だけ** (30 分足と 4 時間足は無い)。
- 公開 API の制限は **IP ごとに 1 秒 10 回 (瞬間的に 15 回まで)**。足の応答は **最大 5 分キャッシュされる** ので、最新の足が古いことがある。
- 2026 年に売買が長く止まる障害が 2 回あった (5 月 7 日に数時間、7 月 14 日に約 50 分)。
- **海外向けの無期限先物 (旧 INTX) は 2026-10-01 に Deribit へ移り、旧 INTX での売買は終わった** (公式の開発者文書)。Advanced Trade の公開 API には旧 INTX の 131 銘柄が残っているが、値と funding は 10-01 で止まったまま (2026-12-15 追記)。
- 現物の上場廃止は、**告知と同時にその板を指値だけ (`limit_only`) にし、約 1 か月後に売買を止める** 形。告知は公式のステータスページに出る (2026-12-15 追記)。

## 仕組み

- 板方式の CEX。資産は取引所が預かる。
- 入口が複数あり、API も別々。

| 名前 | 相手 | API の場所 | このリポジトリとの関係 |
|---|---|---|---|
| Coinbase Exchange | 主に機関・プロ向けの現物 | `https://api.exchange.coinbase.com` (REST)、`wss://ws-feed.exchange.coinbase.com` (WebSocket)、ほかに FIX | **価格と足を読んでいる** |
| Advanced Trade (Coinbase Advanced) | 個人向けアプリの上級者画面。現物と米国のデリバティブ | `https://api.coinbase.com/api/v3/brokerage` | 使っていない |
| Coinbase Derivatives (米国の先物取引所) | 先物・無期限風先物 | 専用の REST / FIX | 使っていない |
| 海外向けデリバティブ (旧 Coinbase International Exchange、いまは Deribit と統合の途中) | 米国外の無期限先物 | `https://drb.coinbase.com/api/v2` (JSON-RPC) など | 使っていない |

- Exchange の API は 2 種類: 鍵の要る売買用と、**鍵の要らない公開のマーケットデータ用**。公式は REST を「低頻度の売買と一般の問い合わせ」、FIX を「高頻度の売買」、WebSocket を「マーケットデータ」向けとしている。
- Exchange と Advanced Trade が同じ板を共有しているかは、公式の記述を見つけられず **未確認**。
- 確認時、Exchange の `/products` には 847 件が載り、うち `online` は 499 件。BTC には `BTC-USD` のほかに `BTC-USDT`・`BTC-USDC` の板もある (別の板で、値も少し違う)。
- 2026-12-15 追記: **板の数** (公開 API、02:55 UTC)。Exchange の `/products` は **847 件で、`online` 498・`delisted` 349** (12-06 は online 499)。online の建て通貨は USD 398・EUR 32・GBP 20・USDT 18・BTC 14・USDC 5・INR 4 など。online のうち **28 件が指値だけ (`limit_only`)** で、その多くは廃止が決まった板 (MOG・AERGO・GFI など、下の「上場廃止と告知」) とステーブルコインどうしの板。`/currencies` は 517 件 (online 418)。
- 2026-12-15 追記: Advanced Trade の公開 API (`/api/v3/brokerage/market/products?product_type=SPOT`) の現物は 901 件 (online 895、止まっている 6)。Exchange より多い。BTC-USD は `alias_to` に `BTC-USDC` が入っていて、**Advanced Trade では USD の板と USDC の板が 1 つにまとめられている** と読める (`alias` の意味は公式の説明を読めておらず **未確認**)。12-06 に「Exchange と Advanced Trade が同じ板か未確認」と書いた点は、12-15 も公式の記述は見つけられず **未確認のまま**。ただし両方の現物の `product_venue` は `CBE` (Coinbase Exchange) だった。
- 2026-12-15 追記: **海外向けデリバティブの Deribit への移行は 2026-10-01 に済んだ** (公式の開発者文書)。並行の期間は無く、残っていた注文は取り消し、建玉はマーク価格で精算して Deribit 側で同じ値段で建て直した。銘柄名は `BTC-PERP-INTX` → `BTC_USDC-PERPETUAL` の形に変わった。売買は `https://drb.coinbase.com/api/v2` の JSON-RPC (Deribit の API と同じ形) で、鍵は Coinbase の CDP の鍵をそのまま使える。12-06 の「移行が済んだかは未確認」はこれで確認できた。
  - `drb.coinbase.com` の `public/get_instruments?currency=USDC&kind=future` は 196 件で、うち無期限 151 (最大レバレッジ 10 倍 81・25 倍 40・50 倍 22 など)。BTC 建ての先物は Deribit 本体 (`www.deribit.com`) と同じ 12 件が返った。
  - Advanced Trade の公開 API の `contract_expiry_type=PERPETUAL` には **旧 INTX の 131 件がまだ載っていて、`funding_time` は全部 2026-10-01 09:00 UTC、BTC-PERP-INTX の値は 84,000 のまま** (いまの BTC は約 45,000)。古い値なので読まない。
- 2026-12-15 追記: 米国の無期限風先物 (Coinbase Derivatives、`product_venue` は `FCM`) は Advanced Trade の公開 API の `product_type=FUTURE` に出る。102 件のうち funding があるもの (無期限風) が **29**、期限付きが 73。無期限風は銘柄名が満期 2030-12 の形 (例 `BIP-20DEC30-CDE`) の長い先物として作ってある (API の満期の欄は 22 件が 2089-12-30、7 件が 2030-12-19 / 20 で、名前と合わない理由は **未確認**)。中身は BTC (`BIP-20DEC30-CDE`、1 枚 0.01 BTC)・ETH・SOL・XRP・DOGE などの暗号資産のほか、米国株の指数 (US 500)・業種の指数 (TECH・AI・DFNSE・CHINA)・PAXG もある。
- 板には特別な状態がある: `post_only` (指値で板に置くだけ)、`limit_only`、`cancel_only` (取り消しだけ)、`auction_mode` (受け付けるが約定させない)。障害からの再開のときにこの順で戻すことがある (下の「既知の障害・事故」)。`/products/<id>` で読める。

## 手数料

**料率表の原文は読めていない** (help.coinbase.com が自動の取得を拒否)。以下は検索結果に出た抜粋と報道によるもので、原文との照合は **未確認**。自分の料率は鍵つきの `GET /fees` (Exchange) か `GET /transaction_summary` (Advanced Trade) で読める。

Coinbase Exchange (現物、直近 30 日の取引高で決まる。検索結果に出た公式ヘルプの抜粋)

| 直近 30 日の取引高 | taker | maker |
|---|---|---|
| 0〜1 万ドル | 0.60% | 0.40% |
| 1 万〜5 万ドル | 0.40% | 0.25% |
| 5 万〜10 万ドル | 0.25% | 0.15% |
| 10 万〜100 万ドル | 0.20% | 0.10% |
| 100 万ドル超 | 未確認 | 未確認 |

- 上の段は、抜粋によって「7,500 万〜2.5 億ドルで taker 0.12% / maker 0.03%」と「4 億ドル超で maker 0%」の 2 通りがあり、どちらが今の表かは **未確認**。
- 米ドルとステーブルコインなどの「ステーブルペア」は別の料率 (抜粋では taker 0.001〜0.0045%)。細部は **未確認**。
- API の文書の応答例は maker・taker とも `0.0050` (0.5%) だが、これは例であり料率表ではない。

Advanced Trade (個人向け)

- Exchange とは別の料率表。段はアプリにログインしないと全部は見えない (検索結果の抜粋による)。
- **2026-09-16 に改定** (報道による)。最初の段に上がるのに要る取引高が 2.5 万ドルから 1 万ドルに下がった。入口の料率は米国で maker 0.50% / taker 0.90%、EU・英国で 0.25% / 0.50%、ブラジル・インドなどで 0.09% / 0.10% と報じられている。公式ページでの照合は **未確認**。
- 段は「直近 30 日の現物の取引高」「対象のデリバティブの取引高」「USDC の残高」のうち一番有利なもので決まる (報道による)。

違いのまとめ: 同じ BTC-USD でも、どちらの入口から注文するかで料率が違う。小口では Binance の現物 (0.1%) より数倍高い。

- 2026-12-15 追記: 手数料表の原文 (help.coinbase.com) は 12-15 も HTTP 403 で読めなかった。上の表は **未照合のまま**。ほかの場の料率は [[手数料の比較]]。
- 2026-12-15 追記: Deribit への移行後の海外向けの無期限は、`drb.coinbase.com` の銘柄情報の欄に maker 0.015%・taker 0.035% とある (BTC・ETH・SOL の USDC 建て無期限)。これは Deribit の銘柄の既定値で、Coinbase の利用者に実際にかかる料率かは **未確認**。

## 最小注文単位と刻み (現物)

公開 API `GET /products/BTC-USD`・`/products/ETH-USD` の実値 (2026-12-06)。

| | BTC-USD | ETH-USD |
|---|---|---|
| 価格の刻み (`quote_increment`) | 0.01 USD | 0.01 USD |
| 数量の刻み (`base_increment`) | 0.00000001 BTC | 0.00000001 ETH |
| 成行の最小金額 (`min_market_funds`) | 1 USD | 1 USD |
| `max_slippage_percentage` | 0.02 | 0.02 |
| 状態 | `online` (`post_only`・`limit_only`・`cancel_only`・`trading_disabled`・`auction_mode` はどれも false) | 同じ |

- 指値の最小数量を示す項目は、この応答には無い。指値の最小は **未確認**。
- `max_slippage_percentage` の意味 (成行が何 % まで滑ってよいか、と読めるが) は公式の説明を確かめておらず **未確認**。
- 値は変わることがある。コードに固定で書かず、API から読む。

### 主要銘柄の刻みと最小 (2026-12-15 追記)

公開 API の実値 (2026-12-15 02:55 UTC)。BTC・ETH の値は 12-06 と同じだった。

| | 価格の刻み | 数量の刻み | 成行の最小金額 (Exchange) | `max_slippage_percentage` (Exchange) | 1 注文の最大金額 (Advanced Trade の `quote_max_size`) |
|---|---|---|---|---|---|
| BTC-USD | 0.01 | 0.00000001 BTC | 1 USD | 0.02 | 1.5 億 USD |
| ETH-USD | 0.01 | 0.00000001 ETH | 1 USD | 0.02 | 1.5 億 USD |
| SOL-USD | 0.01 | 0.00000001 SOL | 1 USD | 0.03 | 2,500 万 USD |
| XRP-USD | 0.0001 | 0.000001 XRP | 1 USD | 0.03 | 1,000 万 USD |
| DOGE-USD | 0.00001 | 0.1 DOGE | 1 USD | 0.03 | 1,000 万 USD |
| USDT-USD | 0.00001 | 0.01 USDT | 1 USD | 0.01 | 1,000 万 USD |

- Advanced Trade の公開 API では、最小の数量 (`base_min_size`) が数量の刻みと同じ値、最小の金額 (`quote_min_size`) が 1 USD だった。12-06 に「指値の最小は未確認」と書いた点は、Advanced Trade 側ではこの 2 つの欄で読める。Exchange の指値に同じ下限が効くかは **未確認のまま**。
- 米国の無期限風先物 (Advanced Trade の `product_type=FUTURE`) は枚数で注文する。最小は 1 枚。BTC は 1 枚 0.01 BTC・刻み 5 USD、ETH は 1 枚 0.1 ETH・刻み 0.5 USD、SOL は 1 枚 5 SOL・刻み 0.01、XRP は 1 枚 500 XRP、DOGE は 1 枚 5,000 DOGE。
- Deribit 側の海外向けの無期限は、BTC_USDC-PERPETUAL が刻み 0.1・最小 0.0001 BTC、ETH_USDC-PERPETUAL が刻み 0.01・最小 0.0001 ETH、SOL_USDC-PERPETUAL が刻み 0.001・最小 0.001 SOL (`drb.coinbase.com` の銘柄情報)。

## API のレート制限

Exchange REST (公式文書)

| 種類 | 上限 | 単位 |
|---|---|---|
| 公開のエンドポイント | 1 秒 10 回、瞬間的に 15 回まで | **IP ごと** |
| 鍵つきのエンドポイント | 1 秒 15 回、瞬間的に 30 回まで | プロファイルごと |
| 鍵つきの `/fills` | 1 秒 10 回、瞬間的に 20 回まで | プロファイルごと |
| 鍵つきの `/loans` | 1 秒 10 回 | プロファイルごと |

- 超えると **HTTP 429** (Too Many Requests)。
- 確認時、公開の応答に残り回数を示すヘッダは無かった。どれだけ使ったかは自分で数えるしかない。

Exchange WebSocket (公式文書)

- 接続先: `wss://ws-feed.exchange.coinbase.com` (鍵なし)。鍵つきの `wss://ws-direct.exchange.coinbase.com` もある。
- 接続は IP ごとに 1 秒 8 回、瞬間的に 20 回まで。こちらから送るメッセージは IP ごとに 1 秒 100 件まで (同じページに「受信メッセージは 1 秒 10 件・瞬間 1,000 件」という別の記述もあり、どちらが効くかは **未確認**)。
- つないで **5 秒以内に `subscribe` を送らないと切られる**。
- メッセージには銘柄ごとの連番がある。飛んだら取りこぼし。公式は、取りこぼしと順序の入れ替わりに耐える作りにするよう書いている。

足 (candles) — `GET /products/<id>/candles`

| 項目 | 値 | 確かめ方 |
|---|---|---|
| 粒度 (`granularity`、秒) | 60 / 300 / 900 / 3600 / 21600 / 86400 だけ | 公式文書と実測。1800 (30 分) と 14400 (4 時間) は `Unsupported granularity` で弾かれた |
| 1 回の上限 | **300 本** | 公式文書と実測。範囲を指定して 300 本ちょうどは通り、それより 2 時間長い範囲は HTTP 400 |
| 範囲を省いたとき | 直近の **350 本** が返った | 実測。公式文書の「最大 300」と合わない。当てにしない |
| 並び | 新しい順。1 行は `[時刻 (秒、足の始まり), 安値, 高値, 始値, 終値, 出来高]` | 公式文書と実測 |
| 一番新しい行 | **まだ確定していない足** (いまの足) | 実測 |
| 取引の無い区間 | 足が無い (行が抜ける) | 公式文書 |
| 遡れる深さ | 2016-01-01 の 1 時間足が取れた | 実測 |

- `start` と `end` は両方そろえて渡す。片方だけだと両方とも無視される (公式文書)。
- 公式は「足を頻繁にポーリングしない。リアルタイムの値は約定・板のエンドポイントと WebSocket を使う」と書いている。
- **足の応答は CDN に最大 5 分キャッシュされる。** 確認時、応答ヘッダは `cache-control: public, max-age=300` で、`age: 185` (3 分以上前の応答) が返ってきた。1 回目の実測では、1 分足の一番新しい行が 5 分前のものだった。同じ URL を叩き直しても、キャッシュが切れるまで同じ中身が返る。ティッカー (`/products/<id>/ticker`) は `max-age=1`。

Advanced Trade (簡潔に)

- 公開の足は `GET /api/v3/brokerage/market/products/<id>/candles`。**1 回 350 本まで**、粒度に 30 分・2 時間・4 時間もある (公式文書)。
- WebSocket は接続が IP ごとに 1 秒 750 回、鍵なしのメッセージが IP ごとに 1 秒 8 件 (公式文書)。
- REST の上限の公式ページは見つけられず **未確認** (第三者の資料には「公開 1 秒 10 回・鍵つき 1 秒 30 回」とある)。

応答のキャッシュ (2026-12-15 追記、02:51〜02:56 UTC に実測)

| 呼び出し | `cache-control` | 実際の中身 |
|---|---|---|
| Exchange の足 `/products/BTC-USD/candles` | `max-age=300` | 12-06 と同じく **古いことがある**。12-15 も `age: 225` (3 分 45 秒前の応答) が返った |
| Exchange のティッカー `/products/BTC-USD/ticker` | `max-age=1` | 新しい |
| Exchange の板 `/products/BTC-USD/book?level=2` | `max-age=2` | 新しい |
| Advanced Trade の公開の口 (`/market/products/...`、ticker、product_book、candles) | `max-age=14400` (4 時間) | **ヘッダは 4 時間だが、中身は新しかった**。20 秒おきに 3 回読み、最新の約定の時刻は取得の 1 秒以内、1 分足もその分の足が更新されていた |

- **推測**: Advanced Trade の公開の口はヘッダどおりにはキャッシュされていない。ただしヘッダを信じる途中の仕組み (自前のキャッシュやプロキシ) を挟むと 4 時間古い値を掴みうる。
- 残り回数を示すヘッダは、12-15 も Exchange の公開の応答には無かった。

## funding

- **現物に funding は無い。** このリポジトリが読んでいる `BTC-USD`・`ETH-USD` には関係しない。以下はデリバティブ側の話で、どれも説明ページの原文を読めていない。
- 米国の無期限風先物 (Coinbase Derivatives。Advanced Trade から売買する): funding は 1 時間ごとに決まり、「いまの 1 時間のプレミアム 75% + 前の 1 時間の料率 25%」で計算する、という説明が検索結果の要約にあった。原文との照合、上限、受け払いのタイミングは **未確認**。公式の API に funding の履歴を返す `GET /rest/funding-rate` があることは文書で確かめた (応答例の時刻は毎時ちょうど)。
- 2026-12-15 追記: **米国の無期限風先物の funding を公開 API で読んだ** (Advanced Trade の `/market/products?product_type=FUTURE`、02:55 UTC)。funding がある 29 件はすべて `funding_interval` が `3600s` (**1 時間ごと**) で、`funding_time` はそろって 02:00 UTC (毎時ちょうど)。率は BTC +0.0008%・ETH −0.0001%・SOL −0.0001%・XRP 0%・DOGE −0.0009% (1 時間あたり)。29 件のうちいちばん大きいのは CHINA (中国株の指数) の −0.0527%。
- 2026-12-15 追記: 計算の説明 (公式ヘルプ。原文は 403 で読めず、**検索結果に出た抜粋**): 前の 1 時間に 3 分おき 20 回測った「先物 − 現物」の差からプレミアムを出し、24 で割る。いまの 1 時間のプレミアム × 0.75 + 前回の率 × 0.25。市場が 1 時間まるごと閉じていればその時間の率は出さない。計算は 1 時間ごとだが、**お金の受け払いは清算機関 (Nodal Clear) で 1 日 2 回、昼と終わりの証拠金の計算のときにまとめて**行う。上限・下限は見つからず **未確認**。12-06 の「75% と 25%」の記述と合う。
- 海外向けの無期限先物 (旧 Coinbase International Exchange): 以前は 1 時間ごとの受け払い。Deribit への統合 (2026-09-09 に移行の予定と告知) のあとは「常時積み上げて 1 日 1 回 08:00 UTC に精算」「指数との差が ±0.025% 以内なら 0」に変わる、という説明が検索結果の要約にあった。移行が済んだかどうかと原文は **未確認**。
  - 2026-12-15 追記: 移行は 2026-10-01 に済んだ (公式の開発者文書。上の「仕組み」)。Deribit 側の funding の履歴は `drb.coinbase.com/api/v2/public/get_funding_rate_history` で鍵なしで読め、1 時間ごとの行 (`interest_1h`・`interest_8h`) が返る。「1 日 1 回 08:00 UTC に精算」「±0.025% 以内なら 0」の原文は 12-15 も **未確認のまま**。旧 INTX の値は Advanced Trade の公開 API に 10-01 のまま残っている。

## 清算

- **現物だけなら清算は無い** (借りていないので)。
- デリバティブ側 (海外向け): 証拠金が決められた水準を割ると建玉が強制的に閉じられ、引き取り手がいないときは保険基金が引き取る、という説明が検索結果の要約にあった。水準の数字、清算手数料、米国の先物側の仕組みは **未確認**。
- 2026-12-15 追記: **米国の無期限風先物の証拠金率は公開 API で読める** (Advanced Trade の `future_product_details` の `intraday_margin_rate` と `overnight_margin_rate`、02:55 UTC)。買い (ロング) の側で、BTC は日中 10.0%・夜間 21.0%、ETH は 10.0%・24.1%、SOL は 20.0%・36.6%、DOGE は 25.0%・52.0%、US 500 は 5.0%・6.6%。売り (ショート) の側は少し違う (BTC の夜間は 25.7%)。**夜間は日中の 2 倍前後の証拠金が要る** ので、日中に目いっぱい建てると夜間の切り替えで足りなくなる。切り替えの時刻と、足りないときに何が起きるか (清算か追加の請求か) は **未確認**。この率の決め方も **未確認**。
- 2026-12-15 追記: Deribit 側 (海外向け) の銘柄情報には `max_liquidation_commission` 0.01 (1%) の欄がある (BTC の先物)。清算の手数料の上限と読めるが、説明は読んでおらず **未確認**。

## 既知の障害・事故

- **2026-07-14: 約 50 分の全面停止。** 米東部時間 12:37〜13:25 ごろ。個人・機関の売買、入出金、カード決済などが止まった。原因は Kubernetes の設定変更で名前がぶつかり、社内のネットワークが通らなくなったこと。7 月 21 日に公式の事後報告が出た (報道による。公式の報告は読めていない)。
- **2026-05-07〜08: 売買が数時間止まった。** AWS の米東部 (US-EAST-1) の 1 区画で冷却が故障し、サーバーが落ちた。約定エンジンは 5 台のうち 3 台を失って動けなくなり、別の区画への自動の切り替えが無かった。再開は「取り消しだけ」→「オークション (注文は受けるが 10 分以上は約定させない)」→ 通常、の順。報道では「米東部時間 19:48 にほぼ全ての売買が止まった」「約 8 時間」とあるが、正確な時刻は公式の事後報告を読めておらず **未確認**。
- **2025-10-20: AWS の米東部の広域障害で大きく乱れた。** 公式の振り返りがある (題名だけ確認。中身と、売買が止まったかどうかは **未確認**)。
- **2025-05-15 公表: 顧客情報の流出。** 海外の委託先のサポート担当者が買収され、顧客の氏名・住所・電話番号・メール・本人確認書類の画像・下 4 桁だけの社会保障番号や口座番号などが持ち出された。会社は 2,000 万ドルの要求を拒み、同額を犯人の情報への懸賞金にした。影響は「月間の取引ユーザーの 1% 未満」。費用の見積もりは 1.8 億〜4 億ドル。**パスワード・秘密鍵・資金には届いていない** と会社は説明 (報道による。米証券取引委員会への届け出の原文は読めていない)。API キーが漏れたという話は見つからなかった。流出した情報を使った「なりすましの連絡」に注意、と会社が呼びかけた。
- **2024-03-04〜05: ビットコインが最高値を付けた前後に不調。** 一部の利用者で売買・入出金にエラー。原因の説明は無し。継続時間は **未確認** (報道)。
- **2021-05-19: 急落の日に断続的に落ちた。** ビットコインが一時 31% 下げた日。同じ日のうちに復旧 (報道。止まった機能と長さは **未確認**)。
- **2017 年・2020 年にも、値が大きく動いた日に落ちた記録がある** (2017-06、2017-12-22、2020-04-30、2020-06 など。報道の見出しで確かめただけで、細部は **未確認**)。
- 2026-12-15 追記: **公式のステータスページで時刻を確かめた** (Statuspage の公開 JSON。個人向けは status.coinbase.com、機関向けの Exchange は status.exchange.coinbase.com。時刻は UTC に直した)。
  - 2026-05-07〜08 (Exchange のページ): 05-08 01:06 UTC に「Exchange で取引できない」と最初の投稿 → 01:53 に AWS の障害が原因と特定 → 06:24 に全部の板を「取り消しだけ」に → 06:39 にオークション (指値を受けるだけで最低 10 分は約定させない) → **07:49 に全部の板で売買を再開** → 21:27 に解決。個人向けのページは 00:56〜09:28 UTC で、「AWS の該当サービスの温度上昇」と書いている。報道の「米東部時間 19:48 (= 05-07 23:48 UTC) に停止」が正しければ、**停止から再開まで約 8 時間**で、報道と合う。最初の投稿は停止から 1 時間以上あと。
  - 2026-07-14 (個人向けのページ): 17:02〜18:01 UTC に「複数の商品で売買が不調」、17:33 に回復が始まったと投稿。影響の区分は `none`。報道の時刻 (米東部 12:37〜13:25 = 16:37〜17:25 UTC) より **25 分遅れて投稿** されていた。Exchange のページにこの日の投稿は無かった。
  - 2025-10-20 (個人向け): 07:28 UTC〜翌 00:57 UTC の約 17.5 時間、区分 `major`。17:25 UTC に「AWS の障害で売買と送金など主な機能が使えない」、18:19 UTC に「売買は一部戻った」。Exchange のページは同じ時間帯に `minor`。12-06 に **未確認** とした「売買が止まったか」は、個人向けでは止まった (公式の投稿による)。
  - **2026-04-15: 個人向けで区分 `critical`** (21:25〜22:16 UTC、約 50 分)。対象はサイト・アプリ・Advanced Trade・米国のデリバティブなど。原因は書いていない。12-06 の一覧に無かった件。
  - API と Advanced Trade に絞った小さな不調: 2026-03-18 03:28〜04:38 UTC (Advanced Trade の API)、2026-05-08 22:36〜23:06 UTC (API の売買)、2026-06-19 16:34〜17:45 UTC (Advanced Trade の成行)。
  - 海外向け (Deribit への移行後) の不調: 2026-10-22 04:52〜05:45 UTC (デリバティブの口座への振替)、**2026-11-20 16:30〜22:32 UTC** (デリバティブの売買が遅い)、2026-12-12 19:50〜19:58 UTC (海外向けの口座からの現物の売買)。
  - 直近 50 件 (個人向け 2026-10-14〜12-14) の区分は `none` 31・`minor` 18・`major` 1 (12-01 の ATOM の送受金の停止)。ほとんどは個別のチェーンの送受金の遅れ。
- まとめ: **値が大きく動く日と、AWS の米東部が不調の日に止まりやすい。** 2020-03-12 と 2021-01 の障害は探したが出典を見つけられなかった。
- 2026-12-15 追記 (推測): ステータスページの影響の区分は実際の重さと合わないことがある (07-14 は全面停止と報じられたのに `none`)。区分で絞らず、題に Trading・API・Advanced が入るものを見るほうがよい。

## 上場廃止と告知 (2026-12-15 追記)

公式のステータスページ (status.exchange.coinbase.com) の公開 JSON による (2026-12-15 に確認)。

- **廃止の告知は Exchange のステータスページに「Upcoming Trading Suspension: <板>」の題で出る。** 鍵なしで `https://status.exchange.coinbase.com/api/v2/incidents.json` (直近 50 件) と `https://status.exchange.coinbase.com/history.json?page=N` (月ごと) で読める。部品の名前は `Asset / Book Listings`。
- **流れ**: 告知と同時にその板を **指値だけ (`limit_only`)** にする (指値は出せて約定もするが、成行は出せない) → **約 1 か月後の米東部 14 時ごろ** (= 19:00 UTC ごろ) に売買を止める → 資金はそのまま引き出せる。止める先は coinbase.com (個人向けと Advanced Trade)・Exchange・Prime のすべて。
  - 例: MOG-USD は告知 2026-12-11 17:07 UTC → 停止予定 2027-01-11 (31 日後)。GFI・AERGO・VOXEL・00・INV は告知 12-08 → 2027-01-07 (30 日後)。AXIS・AST・NOICE・SHDW・HONEY は告知 12-03 → 2027-01-04 (32 日後)。
  - 実際に止めた例: BAL・TNSR は告知 10-08 → 11-09 19:06 UTC に停止。PYR・STG は告知 10-07 → 11-20 19:34 UTC (44 日後)。FORTH は告知 10-22 → 11-23 19:09 UTC。
  - 理由は「上場の基準を満たさなくなった」とだけ書き、数字の基準は無い。CFG のように発行元がトークンをやめる例もある (告知 11-18 → 停止予定 12-18)。
  - トークンは残してペアだけ減らす告知もある。11-12 の告知で APE-USDT・ATOM-USDT・ALGO-BTC など USD 以外の 12 板を 11-25 に止めた (13 日後)。
- **2026-12-15 02:55 UTC の時点で `limit_only` の板が 28 あり**、廃止が予告された板 (MOG・GFI・AERGO・VOXEL・00・INV・AXIS・AST・NOICE・SHDW・HONEY・CFG など) が入っていた。**`limit_only` は廃止の前ぶれとして使える** (ただしステーブルコインの板など、ずっと `limit_only` のものもある)。
- **上場の流れ**: 「Markets Open」の題で予告 → その日に **オークション (最低 10 分、約定なし)** → 指値だけ → 全部の注文 (指値・成行・逆指値) が使える、の順。例: PEARL-USD は 2026-11-13 の 17:20 UTC にオークション、17:22 に指値だけ、17:27 に全部。CARD-USD は 11-06 の 18:10 → 18:34 → 18:41 UTC。AXIS-USD は 10-21 に上場して、12-03 にもう廃止が告知された (約 6 週間)。
- 月ごとの告知の数 (Exchange のページ、2025-07〜2026-12-14。題で数えたもの。1 つの告知に複数の板が入ることがある):

| | 廃止の予告 | 上場 |
|---|---|---|
| 2025-07〜12 | 6 | 61 |
| 2026-01〜06 | 8 | 46 |
| 2026-07〜12-14 | 16 | 25 |

  2026 年の後半は上場が減り、廃止の予告が増えた。
- ほかの場の廃止のルールは [[Binance]]・[[OKX]]・[[Bybit]]。

## bot で使うときの注意

- **板の状態の `limit_only` を廃止の前ぶれとして見る** (2026-12-15 追記)。廃止は告知と同時に指値だけになり、約 1 か月後の 19:00 UTC ごろに止まる。告知はステータスページの JSON で鍵なしで読める。`/products` から `delisted` に変わっても落ちない作りにする。
- **成行が通らない板がある** (2026-12-15 追記)。`limit_only` の板 (12-15 に 28) では成行は弾かれる。上場の直後もオークション → 指値だけ → 全部、と段階を踏む。
- **旧 INTX の銘柄 (`*-PERP-INTX`) を読まない** (2026-12-15 追記)。Advanced Trade の公開 API に残っているが、値は 2026-10-01 で止まっている。海外向けの無期限は `drb.coinbase.com` (Deribit の形の API) で読む。
- **米国の無期限風先物は夜間に証拠金が約 2 倍になる** (2026-12-15 追記)。funding の計算は 1 時間ごとだが、お金の受け払いは 1 日 2 回 (公式ヘルプの抜粋による)。
- **障害の知らせは遅れて出ることがある** (2026-12-15 追記)。05-07 は停止から 1 時間以上、07-14 は 25 分遅れて最初の投稿が出た。ステータスページを待たずに、bot 側で値の更新が止まったことを検出する。

- **足は 300 本ずつ区切って取る。** 範囲を指定しないと 350 本返ることがあるが、文書と合わないので当てにしない。
- **30 分足と 4 時間足は無い。** 要るなら短い足から自分で作る。
- **一番新しい行は確定前の足。** 確定した足だけを使うなら、先頭の行を捨てるか、時刻で判定する。
- **足はキャッシュで最大 5 分遅れる。** 足が確定した直後に取りに行くと、新しい足がまだ無い応答が返ることがある。「最新の足が何時のものか」を必ず確かめ、古ければ取り直す。いまの値はティッカーか WebSocket で読む。
- **取引の無い分は足が抜ける。** BTC・ETH の 1 時間足ではまず起きないが、停止中は起きる。本数が足りない前提で扱う。
- **制限は IP ごと。** 同じ出口の IP を他人と共有する環境 (クラウドの共用の出口など) では、自分が少ししか叩いていなくても 429 が返ることがある。回数を減らす (同じ足を何度も取らない) のと、429 のあと間を空けて取り直すのを両方入れる。このリポジトリでの経緯は `docs/market-data.md` にある。
- **USD 建てと USDT 建ては別の値。** 実測 (どれも 1 時点の値。直前 24 時間に BTC が 42,200 → 45,900 ドル、高値 47,268・安値 41,939 と大きく動いた日):

| 時刻 (日本時間 2026-12-06) | Coinbase BTC-USD | Binance BTCUSDT | 差 | Coinbase USDT-USD |
|---|---|---|---|---|
| 20:30 | 45,035.32 (気配の中値) | 45,082.50 | −10.5 bps | 0.99895 (1 ドルより −10.5 bps) |
| 22:45 | 45,888.52 | 45,912.62 | −5.2 bps | 0.99898 (−10.2 bps) |

  - 20:30 の差は USDT がドルより少し安いことでほぼ説明できた。22:45 は半分しか説明できない (数秒ずれた取得で、値動きも速かった)。
  - 22:45 の ETH は Coinbase ETH-USD 1,413.98 に対し Binance ETHUSDT 1,414.82 (−5.9 bps)。Binance の BTCUSDC は 45,876.88 で、Coinbase の BTC-USD より 2.5 bps 安かった。
  - つまり **Coinbase の値で判断して USDT 建ての場所で発注すると、建値が数 bps〜十数 bps ずれる。** USDT がドルから外れれば、この差がそのまま広がる。
- **板の状態を見る。** `/products/<id>` の `status`・`cancel_only`・`auction_mode` などが普段と違うときは、値を信じない。障害からの再開の途中は、約定の無い気配だけの値が出る。
- **止まる前提で作る。** 上のとおり、売買の停止は実際に起きている。価格が取れないときに古い値で動き続けないようにする。
- **ここで発注するなら** (このリポジトリではしていない): 料率が入口ごとに違い、小口では高い。API キーは出金の権限を付けず、接続元の IP を絞る。
- 日本の居住者が Coinbase で売買できるかどうかなど、規制の扱いはここでは調べていない (**未確認**)。公開のマーケットデータを読むだけなら口座は要らない。

## 出典

すべて 2026-12-06 に確認。docs.cdp.coinbase.com と報道のページは要約ツール経由で読んでおり、原文を一字ずつ照合してはいない。公開 API は直接取った。

- 製品の仕様 (公開 API): https://api.exchange.coinbase.com/products/BTC-USD 、 https://api.exchange.coinbase.com/products/ETH-USD 、 https://api.exchange.coinbase.com/products
- 足・ティッカー・板 (公開 API): https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=3600 、 https://api.exchange.coinbase.com/products/BTC-USD/ticker 、 https://api.exchange.coinbase.com/products/USDT-USD/ticker 、 https://api.exchange.coinbase.com/products/BTC-USD/stats
- 比較に使った Binance の気配 (公開 API): https://api.binance.com/api/v3/ticker/bookTicker?symbol=BTCUSDT
- Exchange の概要: https://docs.cdp.coinbase.com/exchange/introduction/welcome
- Exchange REST のレート制限: https://docs.cdp.coinbase.com/exchange/rest-api/rate-limits
- Exchange WebSocket の概要とレート制限: https://docs.cdp.coinbase.com/exchange/websocket-feed/overview 、 https://docs.cdp.coinbase.com/exchange/websocket-feed/rate-limits
- 足の説明: https://docs.cdp.coinbase.com/api-reference/exchange-api/rest-api/products/get-product-candles
- 自分の料率を返す API: https://docs.cdp.coinbase.com/api-reference/exchange-api/rest-api/fees/get-fee
- Exchange の手数料表 (**読めなかった**。HTTP 403): https://help.coinbase.com/en/exchange/trading-and-funding/exchange-fees
- Advanced Trade の手数料 (**読めなかった**。HTTP 403): https://help.coinbase.com/en/coinbase/trading-and-funding/advanced-trade/advanced-trade-fees
- Advanced Trade の手数料の改定 (報道): https://cryptodaily.co.uk/2026/09/coinbase-advanced-fees-usdc-vip-tiers
- Advanced Trade の REST の場所: https://docs.cdp.coinbase.com/coinbase-app/advanced-trade-apis/rest-api
- Advanced Trade の公開の足: https://docs.cdp.coinbase.com/api-reference/advanced-trade-api/rest-api/public/get-public-product-candles
- Advanced Trade WebSocket のレート制限: https://docs.cdp.coinbase.com/coinbase-business/advanced-trade-apis/websocket/websocket-rate-limits
- 米国の先物の funding の履歴 API: https://docs.cdp.coinbase.com/api-reference/derivatives-api/rest-api/funding-rate/get-historical-funding-rates
- 米国の無期限風先物の説明 (**読めなかった**。HTTP 403): https://help.coinbase.com/en/coinbase/derivatives/us-perpetual-futures-overview
- 海外向けデリバティブと Deribit の統合の FAQ (**読めなかった**。HTTP 403): https://help.coinbase.com/en/international-exchange/deribit/coinbase-faqs
- 2026-07-14 の障害 (報道): https://www.theblock.co/news/business/2026-07-21-coinbase-says-low-risk-config-change-behind-50-minute-july-14-outage-impacting-trading-card-transactions-409105 (公式の事後報告、**読めなかった**: https://www.coinbase.com/blog/a-postmortem-of-our-july-14-2026-incident )
- 2026-05-07 の障害 (報道): https://www.theblock.co/news/markets/2026-05-08-coinbase-resumes-trading-after-aws-linked-disruption-400536 、 https://infoq.com/news/2026/06/coinbase-aws-failure-postmortem (公式の事後報告、**読めなかった**: https://www.coinbase.com/en-gb/blog/a-postmortem-of-our-may-7-2026-outage )
- 2025-10-20 の障害 (公式、**読めなかった**): https://www.coinbase.com/blog/Retrospective-AWS-Outage-Impact-and-Coinbase-Next-Steps
- 2025-05 の情報流出 (報道): https://www.theblock.co/news/markets/2025-05-15-coinbase-estimates-180m-to-400m-in-costs-tied-to-customer-data-breach-filing-354479 、 https://fortune.com/2025/05/16/coinbase-data-breach-ransom-sec-investigation/ (Fortune は検索結果の要約だけ)
- 2024-03 の不調 (報道): https://decrypt.co/220294/coinbase-crash-bitcoin-all-time-high-march-2024
- 2021-05-19 の不調 (報道): https://fortune.com/2021/05/19/coinbase-binance-outage-crypto-bitcoin-crash/
- 2017 年の停止 (報道、見出しだけ確認): https://fortune.com/2017/12/22/coinbase-bitcoin-crash/ 、 https://fortune.com/2017/06/15/bitcoin-ethereum-price-coinbase-down/
- 2026-12-15 に確認 (追記分。計算は `scripts/coinbase_spec.py`):
  - Exchange の板の数・刻み・状態 (公開 API): https://api.exchange.coinbase.com/products 、 https://api.exchange.coinbase.com/currencies 、 足のヘッダ: https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=60
  - Advanced Trade の公開の口 (現物・先物・旧 INTX): https://api.coinbase.com/api/v3/brokerage/market/products?product_type=SPOT 、 https://api.coinbase.com/api/v3/brokerage/market/products?product_type=FUTURE 、 https://api.coinbase.com/api/v3/brokerage/market/products?product_type=FUTURE&contract_expiry_type=PERPETUAL 、 https://api.coinbase.com/api/v3/brokerage/market/products/BTC-USD/ticker?limit=1
  - Deribit への移行 (公式の開発者文書): https://docs.cdp.coinbase.com/coinbase-app/advanced-trade-apis/guides/derivatives/overview
  - 海外向けの銘柄と funding の履歴 (公開 API): https://drb.coinbase.com/api/v2/public/get_instruments?currency=USDC&kind=future 、 https://drb.coinbase.com/api/v2/public/get_funding_rate_history?instrument_name=BTC_USDC-PERPETUAL&start_timestamp=1797200000000&end_timestamp=1797300000000
  - 米国の無期限風先物の funding の説明 (**読めなかった**。HTTP 403。検索結果の抜粋だけ): https://help.coinbase.com/en/derivatives/perpetual-style-futures/funding-rate
  - ステータスページ (公開 JSON): https://status.coinbase.com/api/v2/incidents.json 、 https://status.coinbase.com/history.json?page=1 、 https://status.exchange.coinbase.com/api/v2/incidents.json 、 https://status.exchange.coinbase.com/history.json?page=1 (page=6 まで)
  - 個別の投稿: 2026-05-07 (Exchange) https://status.exchange.coinbase.com/incidents/gf7ycjyh6mzv 、 (個人向け) https://status.coinbase.com/incidents/frg5wqm113dh 、 2026-07-14 https://status.coinbase.com/incidents/m977ctylxfbf 、 2025-10-20 https://status.coinbase.com/incidents/phj8gcxz6z6s 、 2026-04-15 https://status.coinbase.com/incidents/9w17mp897s1j 、 2026-11-20 https://stspg.io/qbzn0syvk818
  - 廃止の告知の例: https://stspg.io/8xst250kl0l1 (MOG)、 https://stspg.io/9sct0s5xxx7d (GFI ほか)、 https://stspg.io/7kck3g3rc2j8 (BAL・TNSR)、 https://stspg.io/rm9fgg2z5vnj (USD 以外の 12 板)、 上場の例: https://stspg.io/pswzrpp0w2lf (PEARL)
  - Exchange の手数料表 (12-15 も **読めなかった**。HTTP 403): https://help.coinbase.com/en/exchange/trading-and-funding/exchange-fees

## 検証

- 2026-12-15: 別の目で確認。公開 API (`/products`・`/products/BTC-USD`・`/products/ETH-USD`・足) と、docs.cdp.coinbase.com の原文の Markdown (REST と WebSocket のレート制限、WebSocket の概要、Exchange と Advanced Trade の足、Advanced Trade の WebSocket の制限、Deribit への移行の文書)、ステータスページの公開 JSON (個別の投稿 4 件) を読んで突き合わせた。BTC-USD・ETH-USD の刻み (0.01 USD・0.00000001)・成行の最小 1 USD・`max_slippage_percentage` 0.02、`/products` の 847 件 (online 498・delisted 349、`limit_only` 28)、REST の上限 (公開 10/秒・瞬間 15、鍵つき 15/秒・瞬間 30、`/fills` 10/20、`/loans` 10)、WebSocket (接続 8/秒・瞬間 20、送信 100 件/秒、5 秒以内に `subscribe`)、足の粒度 6 種類 (1800 は今回も `Unsupported granularity`)・1 回 300 本、Advanced Trade の足 350 本・WebSocket 750 接続/秒・鍵なし 8 件/秒、Deribit への移行が 2026-10-01 に並行の期間なしで済んだこと、障害の時刻 (2026-05-07〜08 の Exchange の投稿の各時刻、2026-04-15 の `critical`、2026-07-14 の 17:02〜18:01 UTC と区分 `none`、2025-10-20 の `major` 07:28〜翌 00:57 UTC) は、どれも同じだった。直したところは無い。補足: Exchange の足の文書の冒頭は形を `[時刻, 安値, 高値, 始値, 終値]` と 5 つで書いているが、実際の応答は 6 つ目に出来高が付いている (ページの書き方は実測どおりで正しい)。手数料表 (help.coinbase.com・coinbase.com は 12-15 も HTTP 403)、米国の無期限風先物の funding の説明、報道だけが出典の障害・情報流出の細部は、今回も原文を読めず **未確認のまま**。
