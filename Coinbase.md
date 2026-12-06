# Coinbase

確認日: 2026-12-06 (公開 API の値と docs.cdp.coinbase.com の数字はこの日に確かめたもの。coinbase.com と help.coinbase.com のページは自動の取得を拒否 (HTTP 403) され、原文を読めていない。そこにしか無い数字は「未確認」か「報道による」と書いてある)

## ひとことで

- 米国の上場企業が運営する中央集権型の取引所 (CEX)。**板方式**で、約定は取引所の中で行われる。
- このリポジトリのコードでは、**現物 `BTC-USD` / `ETH-USD` の価格と足の取得元** (Coinbase Exchange の公開 API `https://api.exchange.coinbase.com`)。発注先ではない。
- 建値は **米ドル (USD)**。Binance の USDT 建てとは水準が少しずれる (確認時は約 −5〜−10 bps)。
- 足は **1 回 300 本まで**、粒度は **1 分・5 分・15 分・1 時間・6 時間・1 日の 6 種類だけ** (30 分足と 4 時間足は無い)。
- 公開 API の制限は **IP ごとに 1 秒 10 回 (瞬間的に 15 回まで)**。足の応答は **最大 5 分キャッシュされる** ので、最新の足が古いことがある。
- 2026 年に売買が長く止まる障害が 2 回あった (5 月 7 日に数時間、7 月 14 日に約 50 分)。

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

## funding

- **現物に funding は無い。** このリポジトリが読んでいる `BTC-USD`・`ETH-USD` には関係しない。以下はデリバティブ側の話で、どれも説明ページの原文を読めていない。
- 米国の無期限風先物 (Coinbase Derivatives。Advanced Trade から売買する): funding は 1 時間ごとに決まり、「いまの 1 時間のプレミアム 75% + 前の 1 時間の料率 25%」で計算する、という説明が検索結果の要約にあった。原文との照合、上限、受け払いのタイミングは **未確認**。公式の API に funding の履歴を返す `GET /rest/funding-rate` があることは文書で確かめた (応答例の時刻は毎時ちょうど)。
- 海外向けの無期限先物 (旧 Coinbase International Exchange): 以前は 1 時間ごとの受け払い。Deribit への統合 (2026-09-09 に移行の予定と告知) のあとは「常時積み上げて 1 日 1 回 08:00 UTC に精算」「指数との差が ±0.025% 以内なら 0」に変わる、という説明が検索結果の要約にあった。移行が済んだかどうかと原文は **未確認**。

## 清算

- **現物だけなら清算は無い** (借りていないので)。
- デリバティブ側 (海外向け): 証拠金が決められた水準を割ると建玉が強制的に閉じられ、引き取り手がいないときは保険基金が引き取る、という説明が検索結果の要約にあった。水準の数字、清算手数料、米国の先物側の仕組みは **未確認**。

## 既知の障害・事故

- **2026-07-14: 約 50 分の全面停止。** 米東部時間 12:37〜13:25 ごろ。個人・機関の売買、入出金、カード決済などが止まった。原因は Kubernetes の設定変更で名前がぶつかり、社内のネットワークが通らなくなったこと。7 月 21 日に公式の事後報告が出た (報道による。公式の報告は読めていない)。
- **2026-05-07〜08: 売買が数時間止まった。** AWS の米東部 (US-EAST-1) の 1 区画で冷却が故障し、サーバーが落ちた。約定エンジンは 5 台のうち 3 台を失って動けなくなり、別の区画への自動の切り替えが無かった。再開は「取り消しだけ」→「オークション (注文は受けるが 10 分以上は約定させない)」→ 通常、の順。報道では「米東部時間 19:48 にほぼ全ての売買が止まった」「約 8 時間」とあるが、正確な時刻は公式の事後報告を読めておらず **未確認**。
- **2025-10-20: AWS の米東部の広域障害で大きく乱れた。** 公式の振り返りがある (題名だけ確認。中身と、売買が止まったかどうかは **未確認**)。
- **2025-05-15 公表: 顧客情報の流出。** 海外の委託先のサポート担当者が買収され、顧客の氏名・住所・電話番号・メール・本人確認書類の画像・下 4 桁だけの社会保障番号や口座番号などが持ち出された。会社は 2,000 万ドルの要求を拒み、同額を犯人の情報への懸賞金にした。影響は「月間の取引ユーザーの 1% 未満」。費用の見積もりは 1.8 億〜4 億ドル。**パスワード・秘密鍵・資金には届いていない** と会社は説明 (報道による。米証券取引委員会への届け出の原文は読めていない)。API キーが漏れたという話は見つからなかった。流出した情報を使った「なりすましの連絡」に注意、と会社が呼びかけた。
- **2024-03-04〜05: ビットコインが最高値を付けた前後に不調。** 一部の利用者で売買・入出金にエラー。原因の説明は無し。継続時間は **未確認** (報道)。
- **2021-05-19: 急落の日に断続的に落ちた。** ビットコインが一時 31% 下げた日。同じ日のうちに復旧 (報道。止まった機能と長さは **未確認**)。
- **2017 年・2020 年にも、値が大きく動いた日に落ちた記録がある** (2017-06、2017-12-22、2020-04-30、2020-06 など。報道の見出しで確かめただけで、細部は **未確認**)。
- まとめ: **値が大きく動く日と、AWS の米東部が不調の日に止まりやすい。** 2020-03-12 と 2021-01 の障害は探したが出典を見つけられなかった。

## bot で使うときの注意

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

## 検証

未検証
