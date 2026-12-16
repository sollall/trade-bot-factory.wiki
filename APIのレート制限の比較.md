# APIのレート制限の比較

確認日: 2026-12-16 (各取引所・DEX のページの「API のレート制限」の節 (確認日 2026-12-06〜12-16) を並べ、食い違いと抜けを公式文書と公開 API で確かめ直したもの。公開 API は鍵なし・1 つの URL につき 1〜数回だけ叩き、枠を超える連打はしていない。実測は 2026-12-16 03:25〜03:31 UTC。そのとき BTCUSDT (Binance) は約 44,670 で、直前 24 時間に −1.2%、30 日前 (約 65,000) からは約 −31% の下げの途中だった。確かめられなかったものは「未確認」と書いてある)

取引所・DEX の API に「どれだけの速さで問い合わせてよいか」と「過去の足をどこまで取れるか」を横に並べたページです。各場の細かい数字 (エンドポイントごとの重みなど) はそれぞれのページにあり、ここでは比べるのに要るものだけを書きます。手数料は [[手数料の比較]]、funding は [[fundingの比較]]。

## ひとことで

- **鍵なしの枠の数え方は 3 通り。** ① 1 分あたりの「重み」(Binance 6,000・Binance 先物 2,400・Aster 2,400・Hyperliquid 1,200)、② エンドポイントやグループごとの回数 (OKX・Gate・Upbit・Bithumb・Bitget・GRVT・Polymarket)、③ クレジット (Deribit)。どれも **IP ごと**。一番きついのは bitFlyer (5 分 500 回 = 1 秒 1.7 回)、Lighter (標準で 1 分 60 回)、Deribit の板・ticker (1 秒 1 回)。
- **超えたときの応答は多くが HTTP 429。** 例外は Bybit (403 で最低 10 分待ち)、Binance・Aster (429 を無視すると 418 で 2 分〜3 日締め出し)、MEXC (同じく 2 分〜3 日締め出し。そのときの番号は文書に無い)、Deribit (接続ごと切る)、Polymarket (弾かずに遅らせる)、国内勢 (独自のエラーコード)。
- **残り回数のヘッダが付くのは半分ほど。** 付く: Binance・Aster (`X-MBX-USED-WEIGHT-1M`)、Gate・KuCoin・Upbit・Bithumb・bitFlyer・Bitget・GRVT・Paradex。付かない (自分で数えるしかない): Bybit の公開・OKX・Coinbase・Kraken・MEXC・bitbank・GMO コイン・Coincheck・Hyperliquid・Lighter・Extended・edgeX・Deribit。
- **過去の足の深さはばらばら。** 上場からずっと取れる場 (Binance・Bybit・OKX の `history-candles`・Coinbase・Upbit・Bithumb・Deribit など) と、直近だけの場 (Kraken 720 本、Hyperliquid 5,000 本、OKX の `candles` 1,440 本、Gate 10,000 本、MEXC の 1 分足は約 30 日) がある。長い検証に使うなら、後者は自分でためるしかない。
- 新しく見つけた食い違い: [[Bitget]] のヘッダの意味、[[OKX]] の HTTP の番号 (未確認 → 429 と確認)、[[bitFlyer]] と [[Paradex]] のヘッダ、[[MEXC]] の足の本数。「食い違いと注記」の節。

## 鍵なしの公開の枠

| 場 | 枠 | 窓 | 数え方 | 超えたとき | 残りのヘッダ (12-16 実測) |
|---|---|---|---|---|---|
| [[Binance]] 現物 | 重み 6,000 (足 1,000 本で 2、全銘柄の 24 時間統計で 80) | 1 分 | IP | 429 → 続けると 418。締め出し 2 分〜3 日、`Retry-After` あり | `x-mbx-used-weight-1m` |
| Binance USDⓈ-M 先物 | 重み 2,400。`fundingRate` (`limit` 200 以下)・`fundingInfo` は別枠で合わせて 5 分 500 回 (`limit` が 200 超は 5 分 100 回) | 1 分 | IP | 同上 | `x-mbx-used-weight-1m` |
| [[Bybit]] | 600 回 | 5 秒 | IP | **HTTP 403** "access too frequent"。最低 10 分待つ | 公開には無し (鍵つきは `X-Bapi-Limit-Status` など) |
| [[OKX]] | エンドポイントごと (足 40 回・古い足 20 回・ticker 20 回 / 2 秒) | 2 秒 | IP | コード 50011。HTTP は 429 (下の注記) | 無し |
| [[Coinbase]] Exchange | 10 回 (瞬間 15 回) | 1 秒 | IP | 429 | 無し |
| [[Kraken]] 現物 | 「1 秒 1 回くらいなら大丈夫」(数字の公表なし) | — | IP (約定・足は IP + ペア) | 数秒止められる。続けるともっと長く (エラーの文言は未確認) | 無し |
| [[Bitget]] | 全体 8,000 回 / 分、その中でエンドポイントごとに多くは 20 回 / 秒 | 1 分・1 秒 | IP | 429。当たると 5 分で戻る | `x-mbx-used-remain-limit` (その秒の残り。下の注記) |
| [[Gate]] | エンドポイントごとに 200 回 | 10 秒 | IP | 429。締め出しの長さは未確認 | `X-Gate-RateLimit-Limit`・`-Requests-Remain`・`-Reset-Timestamp` |
| [[KuCoin]] | 2,000 (重み。現物と先物で 1 つの枠) | 30 秒 | IP | 429 (コード 429000) | `gw-ratelimit-limit`・`-remaining`・`-reset` (ミリ秒) |
| [[MEXC]] 現物 | エンドポイントごとに重み 500 | 10 秒 | IP | 429 → 続けると締め出し 2 分〜3 日 | 無し |
| MEXC 先物 | 多くは 20 回、銘柄一覧は 5 秒 1 回 | 2 秒 | 未確認 | コード 510 | 無し |
| [[Upbit]] | グループ (market・candle・trade・ticker・orderbook) ごとに 10 回 | 1 秒 | IP | 429。418 の締め出しは未確認 | `Remaining-Req: group=…; sec=…` |
| [[Bithumb]] | 分類 (足・板・現在値・約定・その他) ごとに 150 回 | 1 秒 | IP | 429 (実測)。FAQ は「公開 API は 1 分止める」と書く (実際の長さは未確認) | `x-ratelimit-remaining`・`-burst-capacity`・`-replenish-rate` |
| [[bitFlyer]] | 500 回 | 5 分 | IP | 一定時間ブロック、解除後も上限が下がる (長さは未確認) | `X-RateLimit-Remaining`・`-Reset`・`-Period` (下の注記) |
| [[bitbank]] | 公表なし (未確認) | — | — | — | 無し |
| [[GMOコイン]] | 公表なし (未確認) | — | — | — | 無し |
| [[Coincheck]] | 公表なし (未確認) | — | — | — | 無し |
| [[Hyperliquid]] | 重み 1,200 (`allMids`・`l2Book` 2、足・funding の履歴 20 + 件数分) | 1 分 | IP | 429 (公式の制限のページには応答の番号が無く、未確認) | 無し |
| [[Lighter]] | 標準で 60 回 (重みなし)。上の口座の種類は重み 24,000〜240,000 | 直近 60 秒 | **IP と L1 アドレスの両方** | 429 か 405。ファイアウォールの冷却 60 秒 | 無し |
| [[Aster]] | 重み 2,400 | 1 分 | IP | 429 → 続けると 418、2 分〜3 日 | `X-MBX-USED-WEIGHT-1M` |
| [[Extended]] | 1,000 回 (申し込みで 4,000 回以上) | 1 分 | IP | 429 | 無し。`User-Agent` が無いと弾かれる |
| [[GRVT]] | 銘柄・ticker 1,500 回、そのほか 500 回 | 1 分 | 未確認 | 未確認 | `x-ratelimit-limit`・`-remaining` |
| [[Paradex]] | 1,500 回 | 1 分 | IP | 待てば戻る (トークンバケット) | `X-Ratelimit-Limit: 50`・`-Window: 1` (下の注記) |
| [[edgeX]] | 数字の公表なし (未確認) | — | — | 429 とだけ書いてある | 無し |
| [[Deribit]] | 鍵なしの数字は非公開 (鍵ありの既定はサブアカウントごとに 1 秒 20 回・瞬間 100 回)。板・ticker は 3 つ合わせて 1 秒 1 回 (瞬間 5 回) | 1 秒 (クレジット) | IP (鍵なし) | `too_many_requests` (10028)、接続を切る。鍵なしは IP を締め出されやすい | 無し |
| [[Polymarket]] | 入口ごと (clob 全体 9,000、`/book` 1,500、gamma `/markets` 300、data の価格履歴 200) | 10 秒 | IP (Cloudflare) | 弾かずに遅らせる | 公開には無し (注文の枠は `Poly-RateLimit-Remaining`) |

- 「残りのヘッダ」は 12-16 の実測で付いていたもの (`scripts/rate_limit_headers.py headers`)。Binance・bitFlyer では、1 回目の呼び出しで既に枠が使われていた (同じ IP からほかの通信も出ていた)。ヘッダは「その IP 全体の残り」で、自分の bot だけの数ではない。
- 1 秒あたりに直すと、鍵なしで一番ゆるいのは Binance 現物 (重み 1 なら 1 秒 100 回)、一番きついのは Lighter の標準 (1 秒 1 回)、bitFlyer (1 秒 1.7 回)、Deribit の板 (1 秒 1 回)。

## 注文 (鍵つき) の枠

| 場 | 注文の枠 | 数え方 | 超えたとき |
|---|---|---|---|
| Binance 現物 | 100 / 10 秒、200,000 / 日 (未約定の注文を数える) | 口座 | 429 |
| Binance 先物 | 1,200 / 分、300 / 10 秒 | 口座 | 429 |
| Bybit | 発注は先物 10 / 秒、現物 20 / 秒 | UID・エンドポイント | `retCode 10006` |
| OKX | 発注 60 / 2 秒、まとめ発注 300 注文 / 2 秒。サブアカウントごとに発注と変更で 1,000 / 2 秒 | ユーザー + 銘柄 | 50011・50061 |
| Coinbase Exchange | 15 / 秒 (瞬間 30) | プロファイル | 429 |
| Kraken 現物 | カウンター方式。発注 +1、5 秒未満の取り消し +8。上限 60〜180 | ペア | `EOrder:Rate limit exceeded` |
| Bitget | 先物の発注 10 / 秒 | 口座 | 429 |
| Gate | 現物の発注 10 / 秒、先物 100 / 秒。乱用と判定されると 1 時間絞られる | 口座 + 銘柄 | 429 |
| KuCoin | 現物 4,000 / 30 秒・先物 2,000 / 30 秒 (重み、VIP0) | uid | 429 |
| MEXC 先物 | 多くは 20 / 2 秒、まとめ発注 2 秒 1 回 | 未確認 | 510 |
| Upbit | 注文 12 / 秒 (英語版は 8) | ポケット | 429 |
| Bithumb | 分類ごとに 140 / 秒、まとめ 20 / 秒 | 口座 | 429 |
| bitFlyer | 新規・親注文・全取り消しで 300 / 5 分 | 口座 | ブロック |
| bitbank | 更新系 6 / 秒 | ユーザー | 429 |
| GMO コイン | POST 20 / 秒 (先週の取引高で 30・50) | 口座 | `ERR-5003` |
| Coincheck | 新規注文 4 / 秒 (取引説明書は 5) | 口座 | 429 |
| Hyperliquid | 累計取引高 1 USDC につき 1 回 (最初に 10,000)。使い切ると 10 秒 1 回 | アドレス | 429 |
| Lighter | 標準 60 / 分 (読み取りと共通)、送信の種類ごとに 40 / 分 | L1 アドレス | 429 / 23000 |
| Aster | 1,200 / 分、300 / 10 秒 | 口座 | 429 |
| Extended | 1,000 / 分 (読み取りと共通)、RFQ は 60 / 分 | IP | 429 |
| GRVT | 260 / 10 秒 (銘柄ごと)、取り消し 2,600 / 10 秒 | 親口座 | 未確認 |
| Paradex | 個人 3 / 秒・30 / 分・500 / 時・2,000 / 日。プロ 800 / 秒 | 口座 | `42901` |
| Deribit | 取引高で 5〜30 / 秒 (Tier 4 は 5 / 秒) | サブアカウント | 10028、接続を切る |
| Polymarket | 鍵ごとに 40 / 秒 (Standard、60 までためられる)。ほかに IP ごと 5,000 / 10 秒 | 署名の鍵 | 429 + `Retry-After` (本番適用は未確認) |

- 「出しても約定しない注文」を数える場がある: Binance (未約定の注文数)、Kraken (早い取り消しほど重い)、Gate (約定の割合で乱用判定)、OKX (VIP5 以上の枠は約定の割合で決まる)、Deribit (板の変更 ÷ 約定の比)。
- Hyperliquid と Lighter の上の段は「取引高に応じて枠が増える」。始めたばかりの口座は枠が小さい。

## WebSocket

| 場 | 接続の数 | 1 接続の購読 | 送信・そのほか |
|---|---|---|---|
| Binance 現物 | 新しい接続は IP ごとに 5 分 300 回 | 1,024 ストリーム | 1 秒 5 メッセージ。24 時間で切れる |
| Bybit | 同じドメインに 5 分 500 本、相場データは IP ごとに 1,000 本 | 未確認 | 20 秒ごとに ping |
| OKX | 新しい接続は IP ごとに 1 秒 3 回。同じチャンネルはサブアカウントごとに 30 本 | 1 回の subscribe は 64 KB まで | subscribe 等は 1 時間 480 回。30 秒無通信で切れる |
| Coinbase Exchange | 新しい接続は IP ごとに 1 秒 8 回 (瞬間 20) | 未確認 | 5 秒以内に subscribe しないと切られる |
| Kraken 先物 | 100 本 | 未確認 | 1 秒 100 回 |
| Bitget | IP ごとに 100 本 (新しい接続 5 分 300 回) | 1,000 (50 未満を推奨) | 購読の要求 1 時間 240 回。30 秒ごとに ping |
| MEXC 現物 | 未確認 | **30** | 1 秒 100 回。24 時間で切れる |
| Upbit | 新しい接続 1 秒 5 回。鍵つきは同時 5 本 | 未確認 | 1 秒 5 回・1 分 100 回。120 秒無通信で切れる |
| Bithumb | 新しい接続 IP ごとに 1 秒 10 回 (続けると 10 分締め出し) | 2026-12-29 から銘柄 250 まで | 120 秒無通信で切れる |
| bitFlyer・bitbank・Coincheck | 未確認 | 未確認 | bitbank は socket.io |
| GMO コイン | 未確認 | 未確認 | subscribe は IP ごとに 1 秒 1 回 |
| Hyperliquid | IP ごとに 10 本 (新しい接続 1 分 30 回) | IP で 1,000 | 全接続で 1 分 2,000 メッセージ |
| Lighter | IP ごとに 50 本 | 1,000 (IP 全体でも 1,000) | 1 分 200 メッセージ |
| Aster | 未確認 | 200 ストリーム | 1 秒 10 メッセージ。24 時間で切れる |
| Extended | 未確認 | 未確認 | 15 秒ごとの ping に 10 秒以内に pong |
| GRVT | 公開 同時 150 本 | 購読 1 分 300 回 | — |
| Paradex | 新しい接続 IP ごとに 1 秒 20 本 | 200 | 1 秒 10 件 (超えたぶんは遅らされる) |
| Deribit | 未確認 | 1 回の subscribe に 500 チャネル | subscribe 約 3.3 回 / 秒 |
| Polymarket | 未確認 | 未確認 | 1 本は最長 24 時間 |

- 板と ticker は WebSocket で受けるよう勧めている場が多い (Deribit・Aster・Coinbase)。REST で板を回し続けると、Deribit では 1 秒 1 回の枠にすぐ当たる。
- 「つなぎ直したら抜けた分は戻らない」(bitFlyer) のように、切れている間の分は REST で埋め直す前提で作る。

## 過去の足

| 場 | 1 回の本数 | 遡れる深さ (1 分足、BTC) | 確かめ方 |
|---|---|---|---|
| Binance 現物 / 先物 | 1,000 / 1,500 | 上場から (現物 2017-08-17、先物 2019-09-08) | 実測 (`startTime=0`) |
| Bybit | 1,000 | 上場から (linear 2020-03-25、現物 2021-07-05) | 実測 |
| OKX `candles` | 300 | **直近 1,440 本だけ** (24 時間前は返り、25 時間前は空) | 公式文書と実測 |
| OKX `history-candles` | 300 | 数年分 (2020-09 の 1 分足が返った。1 秒足は 3 か月) | 公式文書と実測 |
| Coinbase Exchange | 300 | 2016 の 1 時間足が取れた | [[Coinbase]] |
| Kraken | 720 + 1 | **直近 720 本だけ** | [[Kraken]] |
| Bitget | `candles` 1,000、`history-candles` 200 | 2020-09 の 1 分足が返った (現物・先物とも) | 実測 |
| Gate | 1,000 | **直近 10,000 本だけ** (超えると "Candlestick too long ago")。1 時間足なら約 416 日 | 実測 (エラーの文言) |
| KuCoin | 1,500 | 2020-09 の 1 分足が返った | 実測 |
| MEXC 現物 | 文書は 1,000、`limit=1000` でも返ったのは **500** | **1 分足は約 30 日だけ** (30 日前は返り、31 日前は空)。1 時間足は 1,000 日前も返った | 実測 |
| MEXC 先物 | 2,000 (10 日分を頼んだとき) | 1 分足は約 30 日 (同上) | 実測 |
| Upbit / Bithumb | 200 | 2017-12-31 の 1 分足が返った。約定の無い分は抜ける | 実測 |
| bitFlyer | 足の公開 API は無い | 約定履歴は過去 31 日分だけ | [[bitFlyer]] |
| bitbank | 1 日分 (1 時間足まで) / 1 年分 | 2017-06 の 1 分足が返った (約定の無い分は出来高 0 の足で埋まる) | 実測 |
| GMO コイン | 1 日分 / 1 年分 | 2021-04-15 から (14 日は `ERR-5207`) | 実測 |
| Coincheck | 公開 API の一覧に足が無い | — | [[Coincheck]] |
| Hyperliquid | 5,000 | **直近 5,000 本だけ** (1 分足で約 3.5 日) | 公式文書と実測 |
| Lighter | 500 | 400 日前は返り、800 日前は空 (上場から、と見られる) | 実測 |
| Aster | 1,500 | 上場から (2021-09-01) | 実測 |
| Extended | 2,800 (公式文書。10 日分を頼んでも 2,800 本) | 800 日前も返った | 実測 |
| GRVT | 1,000 | `end_time` をずらして遡る | [[GRVT]] |
| Paradex | 範囲の上限あり (1,000 分の範囲は通り、2,000 分は "time range exceeds maximum allowed bars") | 800 日前も返った | 実測 |
| edgeX (V2) | 1,000 | 200 日前は返り、300 日前は空 (V2 の開始 2026-03 頃からと見られる) | 実測 (`contractId=30000001` = BTCUSDC) |
| Deribit | 5,000 | 2020-09 の 1 分足が返った | 実測 |
| Polymarket | data API の `/v2/prices-history` (clob のは 2026-12-11 から 410) | 未確認 | [[Polymarket]] |

- 実測は 2026-12-16 03:27〜03:30 UTC、1 つの URL につき 1 回。「上場から」は、`startTime=0` などで一番古い足を頼み、返ってきた最初の足の日付。
- 足が抜ける場 (Upbit・Bithumb・Coinbase) と、出来高 0 の足で埋める場 (bitbank) がある。等間隔と思って並べない。

## 食い違いと注記

- **[[Bitget]]**: ページでは `x-mbx-used-remain-limit` を「全体 (1 分 8,000 回) の残り」と読める書き方をしているが、公式 FAQ (https://www.bitget.com/docs/uta/faq.md) では「**1 秒あたりの** 残りはどう分かるか」という問いの答えとしてこのヘッダを挙げている (答えの本文には「1 秒」と書いていない)。実測でも、時刻の API を 1 回呼んだ直後の値は `19` (エンドポイントごとの 1 秒 20 回の残り) だった。
- **[[OKX]]**: ページでは「制限で弾かれたときの HTTP の状態コードは未確認」とあるが、公式文書のエラーコード表 (https://www.okx.com/docs-v5/en/) には `50011` が **HTTP 200 と HTTP 429 の 2 行** で載っている (どちらで返るかは場合による)。bot は 429 と、本文の `code: 50011` の両方を見る。また、`candles` は「直近 1,440 本だけ」と同じ文書にあり、ページには書かれていない (12-16 の実測でも 25 時間前は空)。
- **[[bitFlyer]]**: ページに残り回数のヘッダの話は無いが、公開 API の応答に `X-RateLimit-Remaining`・`X-RateLimit-Reset` (UNIX 秒)・`X-RateLimit-Period` が付いた (3 回の呼び出しで Remaining は 418・399・480。同じ IP のほかの通信も入っている)。`Period` の意味は公式文書に無く **未確認**。
- **[[Paradex]]**: 文書の「公開は 1 分 1,500 回」に対し、応答ヘッダは `X-Ratelimit-Limit: 50`・`X-Ratelimit-Window: 1` (1 秒 50 回の窓) だった。両方がかかっているのか、ヘッダが瞬間の枠なのかは **未確認**。1 秒 25 回 (1,500 ÷ 60) を超えない作りにしておけば、どちらでも当たらない。
- **[[MEXC]]**: 公式文書の `klines` は「1 回最大 1,000 本」だが、`limit=1000` で返ったのは 500 本 (12-16 の検証でも 500 本)。1 分足は 30 日より前が空で返る (エラーではなく空の配列なので、気づきにくい)。[[MEXC]] のページには 12-16 に同じことが追記されていて、今は食い違っていない。
- **[[Lighter]]**: ページでは「鍵なしで公開の値だけを読むときもこの枠 (1 分 60 回) と思われる (推測)」とあるが、公式文書 (https://docs.lighter.xyz/developers/reference/rate-limits.md) は「REST と WebSocket の制限は IP ごとと L1 アドレスごとにかかる。リクエストに認証を付ければ IP の制限は外れ、L1 の制限だけになる」と書いている。鍵なしの読み取りは IP ごとに標準の 1 分 60 回、と見てよい。
- **[[Gate]]**: ページに無いが、足は「直近 10,000 本まで」(エラー "Candlestick too long ago. Maximum 10000 points ago are allowed")。
- ページの中で既に書かれている食い違い (直していない): [[Upbit]] の注文の枠 (韓国語版 12 / 秒・英語版 8 / 秒)、[[Coincheck]] の新規注文 (API 文書 4 回・取引説明書 5 回)、[[KuCoin]] の窓 (表は 30 秒・説明は 1 秒。実測で 30 秒)、[[Coinbase]] の WebSocket の受信の数字、[[Bithumb]] の「超えると 1 分止める」(実際の長さは未確認)。
- [[手数料の比較]] のレート制限の表 (Binance・Coinbase・GMO・bitbank・Hyperliquid) は、ここの値と食い違いは無かった。
- [[edgeX]] のページの足の確かめ方は書かれていないが、BTC の `contractId` は V2 では `30000001` (`getMetaData` で確認)。`10000001` だと空の配列が返る。

## bot で気をつけること

- **枠は IP 全体で 1 つ。** 同じサーバーで bot・バックテスト・調べもののスクリプトを動かすと枠を分け合う。12-16 の実測でも、Binance と bitFlyer は呼ぶ前から枠が減っていた。
- **ヘッダがある場はヘッダを読んで止まる。** 無い場は自分で数える (トークンバケットを手元に持つ)。429 が来たら `Retry-After` があればそれに従い、無ければ間を倍々に空ける。Binance・Aster で 429 を無視すると 418 で最長 3 日 (MEXC も最長 3 日の締め出し)、Bybit は 403 で最低 10 分止まる。
- **HTTP の番号だけで判断しない。** OKX は 200 でも本文に 50011、Bybit は 403、Deribit は接続を切る、Polymarket は弾かずに遅らせる、国内は独自のエラーコード (`ERR-5003`・`10009` など)。
- **板・ticker は WebSocket で受ける。** REST で回すと Deribit (1 秒 1 回)・bitFlyer (5 分 500 回)・Lighter (1 分 60 回) はすぐ当たる。切れている間の分は REST で埋める。
- **「空の配列」は「データが無い」とは限らない。** MEXC の 30 日より前、OKX `candles` の 1,440 本より前、Kraken の 720 本より前、Hyperliquid の 5,000 本より前は、エラーではなく空か直近だけが返る。長い期間の検証には、深く遡れる場の足を使うか、自分でためる。
- 枠の数字は変わる (GMO コインの Tier 3 追加、Bitget の 6,000 → 8,000、Polymarket の新しい枠など)。コードに固定で書かず、使う前に公式文書かヘッダで見直す。

## 出典

公式の文書 (2026-12-16 に確認したもの):

- https://www.bitget.com/docs/uta/faq.md (全体 8,000 回 / 分、429、5 分で戻る、`x-mbx-used-remain-limit` は 1 秒あたりの残り)
- https://www.okx.com/docs-v5/en/ (エラーコード表の 50011 の HTTP 200 / 429、`candles` の直近 1,440 本、`history-candles` の「直近数年」と 1 秒足 3 か月)
- https://docs.lighter.xyz/developers/reference/rate-limits.md (IP と L1 アドレスの両方、標準 60 回 / 分、WebSocket の上限)
- https://docs.paradex.trade/api/general-information/rate-limits/api (公開 1,500 回 / 分、IP ごと。ヘッダの説明は無い)
- https://support.kraken.com/articles/206548367 (Kraken の公開 API: 1 秒 1 回なら大丈夫、約定と足は IP + ペア、超えると数秒止められる。12-16 の検証で追加)
- https://docs.deribit.com/articles/rate-limits (鍵なしは IP ごとでクレジットの枠を使わない、板・ticker 1 秒 1 回・瞬間 5 回。12-16 の検証で追加)
- https://api.docs.extended.exchange/ (足は 1 回 2,800 件まで。12-16 の検証で追加)
- https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Get-Funding-Rate-History (`limit` 200 以下で 5 分 500 回、200 超で 5 分 100 回。12-16 の検証で追加)
- そのほかの数字は各ページの「API のレート制限」の節と、そこに書かれた出典による: [[Binance]]・[[Bybit]]・[[OKX]]・[[Coinbase]]・[[Kraken]]・[[Bitget]]・[[Gate]]・[[KuCoin]]・[[MEXC]]・[[Upbit]]・[[Bithumb]]・[[bitFlyer]]・[[bitbank]]・[[GMOコイン]]・[[Coincheck]]・[[Hyperliquid]]・[[Lighter]]・[[Aster]]・[[Extended]]・[[GRVT]]・[[Paradex]]・[[edgeX]]・[[Deribit]]・[[Polymarket]]

公開 API (鍵なし・読み取りだけ、2026-12-16 03:25〜03:31 UTC):

- 応答ヘッダ: 各場の時刻・状態の API を 1〜3 回 (`scripts/rate_limit_headers.py headers`)
- 足の深さ: 各場の足の API に、古い時刻の 5 分間か `startTime=0` を 1 回ずつ (`scripts/rate_limit_headers.py depth` と、同じ形の curl)
- 1 回の本数: 大きな `limit` を 1 回だけ付けて、返った本数かエラーの文言を見た

## 検証

- 2026-12-16: 別の目で確認。各取引所・DEX の公式の API 文書 (Binance の制限のページと先物の funding 履歴の欄、Bybit・Coinbase・Kraken (API 文書とサポート記事)・Bitget の FAQ・Gate・KuCoin (Classic の表)・MEXC (現物 v3・先物 v1)・Upbit (韓国語版)・Bithumb (「API 요청 수 제한 안내」と FAQ の Markdown)・bitFlyer・Hyperliquid・Lighter・Aster (GitHub の文書)・Extended・GRVT のヘルプ・Paradex (制限の表とよくある質問)・Deribit・Polymarket・OKX (全文を取り込んで検索)) を開き、公開 API (`exchangeInfo` の `rateLimits`、`scripts/rate_limit_headers.py headers` と `depth`、足の API を 1 回ずつ) を 03:33〜03:40 UTC に叩き直して照合した。枠を超える連打はしていない。照合したのは約 170 件: 鍵なしの公開の枠・超えたときの応答・締め出しの長さを全 25 行 (約 80 件) と残りのヘッダの実測 25 場、WebSocket の数字を 10 場ぶん 26 件 (抜き取り)、足の深さと 1 回の本数を 20 行 (抜き取り、API 41 回)、注文の枠を 15 件 (抜き取り)、食い違いの注記 7 件。
- 合っていたもの: Binance 現物 6,000・先物と Aster 2,400 (`rateLimits` の実値)、429 → 418・2 分〜3 日・`Retry-After`、Bybit 600 / 5 秒・403・10 分、OKX の各枠と 50011 の HTTP 200 / 429 の 2 行・`candles` の直近 1,440 本・`history-candles` の 1 秒足 3 か月、Coinbase 10 / 15・429、Bitget 8,000 / 分・429・5 分、Gate 200 / 10 秒・ヘッダ 3 つ・乱用で 1 時間、KuCoin 2,000 / 30 秒・IP・429000、MEXC 現物 500 / 10 秒・2 分〜3 日・WebSocket 30 購読、MEXC 先物 20 / 2 秒・5 秒 1 回・510・足 2,000、Upbit のグループ 5 つと 1 秒 10 回・`min` は使われない・418 の記述なし、Bithumb の 5 分類 1 秒 150 回 (2026-10-27 更新)・FAQ の 1 分、bitFlyer 5 分 500 回・ブロックの長さの記述なし・`X-RateLimit-*` の記述なし、Hyperliquid 1,200・重み 2 / 20・WebSocket 10 本 / 30 回 / 1,000 / 2,000・アドレスの枠、Lighter 60 / 分・IP と L1・429 か 405・冷却 60 秒・WebSocket 50 / 1,000 / 200、Extended 1,000 / 分・429・`User-Agent`、GRVT 1,500 / 500 (IP ごとか・超えたときの応答は文書に無い)、Paradex 1,500 / 分・待ち時間の決まりなし (トークンバケット)、Deribit の板・ticker 1 秒 1 回・瞬間 5 回・10028 で接続を切る・subscribe 約 3.3 回 / 秒、Polymarket の 9,000・1,500・300・200・Cloudflare で遅らせる。残りのヘッダは 12-16 03:33 UTC の実測でも同じ場に同じ名前で付いた (Bitget の残りは今回も `19`、Paradex は今回も `Limit: 50`・`Window: 1`、GRVT の `mini` は `limit: 1500`)。足は Binance 2017-08-17・先物 2019-09-08・Aster 2021-09-01 から、OKX `candles` は 30 日前から空・`history-candles` は 2020-09 が返る、Gate は "Maximum 10000 points ago"、MEXC は `limit=1000` で 500 本・200 日前は空、Hyperliquid 5,000 本、Kraken 721 本、Lighter は 400 日前は返り 800 日前は空、GMO コインは 2021-04-14 が `ERR-5207`、Upbit 2017-12-31・Bitget・KuCoin・Deribit の 2020-09 が返る、で合った。
- 直したところ: ① Deribit の公開の枠 — 「既定 1 秒 20 回・瞬間 100 回」は鍵つきのサブアカウントごとのクレジットの数字で、鍵なしの IP ごとの数字は公表されていない (公式の Rate Limits) ので書き分けた。② Hyperliquid の「超えたら 429」は公式の制限のページに無いので「未確認」を添えた。③ MEXC の締め出しを 418 とまとめていたのを直した (文書は 2 分〜3 日の締め出しを書くが、そのときの番号は書いていない)。「ひとことで」と「bot で気をつけること」の 2 か所。④ Kraken の「超えたとき 未確認」を、公式サポート記事の「数秒止められ、続けるともっと長く」に直し、約定と足は IP + ペアで数えることを足した。⑤ Extended の足の 1 回の上限を「未確認」から公式の 2,800 本に直した。⑥ Binance 先物の `fundingRate` の別枠に「`limit` 200 以下のとき (200 超は 5 分 100 回)」を足した。⑦ Bitget の注記を、FAQ の書き方 (「1 秒あたりの残り」は問いの見出しで、答えの本文はヘッダを挙げるだけ) に合わせた。⑧ MEXC の注記 — [[MEXC]] のページは 12-16 に 500 本・30 日を追記済みで、もう食い違っていないことを書いた。⑨ Bithumb の「実測では 5 秒で戻った」を外し「実際の長さは未確認」にした ([[Bithumb]] のページが、上限を試す話として 12-16 の検証で削り「未確認」としているのに合わせた)。
- 食い違いの注記のうち OKX (文書に 50011 の HTTP 429 の行がある、`candles` の 1,440 本がページに無い)、bitFlyer (文書にヘッダの記述が無い、応答には付く)、Paradex (文書は 1 分 1,500 回、ヘッダは 1 秒 50 回)、Lighter (認証すれば IP の制限が外れる、の原文)、Gate (足の 10,000 本がページに無い) は、文書と既存ページを読み直して正しかった。
- 残った未確認: bitFlyer の `X-RateLimit-Period` の意味 (今回の値は 34 で、`Reset` までの秒数とも合わない) とブロックの長さ。Paradex のヘッダの 1 秒 50 回と 1 分 1,500 回の関係。Gate・Upbit・KuCoin の締め出しの決まり。Hyperliquid・Bithumb の超えたときの番号 (Bithumb は 429 が返ったという [[Bithumb]] の実測だけ)。Deribit の「鍵なしは締め出されやすい」(API Usage Policy は今回開いていない)。Coinbase の WebSocket の「5 秒以内に subscribe」(制限のページには無く、[[Coinbase]] のページの記述による)。Polymarket の鍵ごとの枠と本番の適用。Bitget・Binance の WebSocket の数字、Bitget・Coinbase・Bybit の足の深さ、Bitget の 1 回の本数、残りの注文の枠 (Kraken・Bybit・Coincheck・GMO コインなど) は今回は確かめていない。
