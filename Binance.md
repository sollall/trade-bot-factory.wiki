# Binance

確認日: 2026-12-06 (数字はすべてこの日に公式ページか公開 API で確かめたもの。確かめられなかったものは「未確認」と書いてある)

## ひとことで

- 世界最大級の中央集権型の取引所 (CEX)。**板方式 (オーダーブック)** で、約定はオンチェーンではなく取引所の中で行われる。
- このリポジトリのコードでは、**現物 (BTCUSDT / ETHUSDT など) の価格・足の取得元と、現物の発注先** の一つ。
- 現物の手数料は一般ユーザーで **maker 0.1% / taker 0.1%**。
- 公開の価格データは鍵なしで読める。制限は IP ごとに **1 分あたり重み 6,000**。
- **2026-10-29 にホットウォレットから約 63 億ドル相当が流出する事故があった。** 出金の停止は 2026-11-26 の公式告知で全面解除。資金を置く量は必要な分だけにする。

## 仕組み

- 板方式の CEX。資産は取引所が預かる (自分のウォレットにあるわけではない)。
- 現物 (Spot) と USDⓈ-M 先物 (USDT などを証拠金にする無期限・期限付き先物) は別の口座、別の API (`api.binance.com` と `fapi.binance.com`)。
- 現物 BTCUSDT で使える注文の種類: `LIMIT` / `LIMIT_MAKER` / `MARKET` / `STOP_LOSS` / `STOP_LOSS_LIMIT` / `TAKE_PROFIT` / `TAKE_PROFIT_LIMIT` (exchangeInfo の実値)。

## 手数料

現物 (一般ユーザー = VIP 0。出典: 手数料表)

| | maker | taker |
|---|---|---|
| 通常 | 0.100% | 0.100% |
| BNB で払う (25% 引き) | 0.075% | 0.075% |

- VIP 1 以上は 30 日の取引高と BNB 残高で下がる (VIP 1 で maker 0.090% / taker 0.100%、VIP 9 で 0.011% / 0.023%)。
- USDC 建てのペアは別の料率表がある。期間限定の手数料ゼロのキャンペーンもあるので、実際の料率は自分の口座で確かめる。

USDⓈ-M 先物 (一般ユーザー)

- maker 0.02% / taker 0.05%。BNB で払うと 10% 引き。手数料 = 建玉の金額 (数量 × 約定価格) × 料率。
- この数字は公式 FAQ の計算例にあるもの (FAQ 自身が例示と断っている)。料率表そのもの (`/en/fee/futureFee`) は中身が読み込めず、実際の料率は **未確認**。

## 最小注文単位と刻み (現物)

公開 API `GET /api/v3/exchangeInfo` の実値 (2026-12-06)。

| | BTCUSDT | ETHUSDT |
|---|---|---|
| 価格の刻み (tickSize) | 0.01 USDT | 0.01 USDT |
| 数量の刻み・最小数量 (stepSize / minQty) | 0.00001 BTC | 0.0001 ETH |
| 最小の注文金額 (minNotional) | 5 USDT (成行にも適用) | 5 USDT (成行にも適用) |
| 最大の注文金額 (maxNotional) | 9,000,000 USDT | 9,000,000 USDT |
| 指値の最大数量 | 9,000 BTC | 9,000 ETH |
| 同時に出せる注文数 | 200 (うち条件付き注文 5) | 200 (うち条件付き注文 5) |

- 指値の価格には範囲がある (`PERCENT_PRICE_BY_SIDE`)。直近 5 分の平均価格に対して、買いは 0.5〜1.2 倍、売りは 0.8〜2 倍。
- 成行の最大数量 (`MARKET_LOT_SIZE.maxQty`) は変動する値。確認時は BTC 約 143.9、ETH 約 5,118.5。
- これらは銘柄ごとに違い、変更されることがある。**コードに固定で書かず、exchangeInfo から読む。**

参考 (USDⓈ-M 先物の無期限、`GET /fapi/v1/exchangeInfo` の実値): BTCUSDT は刻み 0.10・数量 0.001 BTC・最小金額 50 USDT、ETHUSDT は刻み 0.01・数量 0.001 ETH・最小金額 20 USDT。現物とは違う。

## API のレート制限

現物 REST (`exchangeInfo` の `rateLimits` の実値)

| 種類 | 上限 |
|---|---|
| リクエストの重み (IP ごと) | 1 分あたり 6,000 |
| 生のリクエスト数 | 5 分あたり 300,000 |
| 注文 (口座ごと、未約定の注文数) | 10 秒あたり 100、1 日あたり 200,000 |

- リクエストごとに「重み」が決まっている。足 (`/api/v3/klines`) は重み 2、1 回で最大 1,000 本 (既定 500 本)。
- 使った重みは応答ヘッダ `X-MBX-USED-WEIGHT-1M` で分かる。
- 超えると **HTTP 429**。無視して送り続けると IP が自動で締め出され **HTTP 418** になる。締め出しは **2 分〜3 日** で、繰り返すほど長くなる。`Retry-After` ヘッダに待つ秒数が入る。
- 注文数の上限は「未約定の注文」を数える。出した注文が約定し続けていれば、出し続けられる。
- 署名つきリクエストの `recvWindow` は既定 5,000 ms、最大 60,000 ms。サーバーと時計がずれると弾かれる。

現物 WebSocket

- 接続先は `wss://stream.binance.com:9443` (または `:443`)。価格データだけなら `wss://data-stream.binance.vision`。
- 1 本の接続は **24 時間で切れる**。サーバーが 20 秒ごとに ping を送るので pong を返す。
- 送信は 1 秒に 5 メッセージまで。1 接続で 1,024 ストリームまで。接続は IP ごとに 5 分で 300 回まで。
- 足のストリームの更新間隔は 1 秒足で 1,000 ms、それ以外は 2,000 ms。

USDⓈ-M 先物 REST (`/fapi/v1/exchangeInfo` の実値): 重みは 1 分あたり 2,400、注文は 1 分あたり 1,200・10 秒あたり 300。429 / 418 の扱いは現物と同じ。

エンドポイント

- 現物: `https://api.binance.com` (ほかに `api-gcp`、`api1`〜`api4`。`api1`〜`api4` は速いが安定性は劣ると公式にある)。
- **公開の価格データだけなら `https://data-api.binance.vision`** を使うよう公式にある。確認時、`exchangeInfo` と足はどちらのホストでも同じ値が返った。
- 国やクラウドの場所によって `api.binance.com` が拒否されるという話があるが、公式の記述は見つけられず **未確認**。

## funding (USDⓈ-M 先物の無期限)

- 現物に funding は無い。以下は先物の話。
- 間隔: 既定は **8 時間ごと** (00:00 / 08:00 / 16:00 UTC)。BTCUSDT と ETHUSDT は 8 時間。銘柄によって違い、確認時は `/fapi/v1/fundingInfo` に載っている 838 件のうち 4 時間が 465、8 時間が 367、1 時間が 6 (取引中の銘柄数とは一致しない)。**銘柄ごとに API で確かめる。**
- 計算: `Funding Rate = [平均プレミアム指数 + clamp(金利 − プレミアム指数, −0.05%, +0.05%)] / (8 / N)` (N は funding の間隔の時間数)。
- 金利は既定で 1 日 0.03% (8 時間あたり 0.01%)。
- プレミアム指数 = `[max(0, インパクト買値 − 指数価格) − max(0, 指数価格 − インパクト売値)] / 指数価格`。
- 上限と下限: BTCUSDT・ETHUSDT は ±0.3% (API の実値。公式の説明では維持証拠金率 × 0.75 だが、どの維持証拠金率を使うかは **未確認**)。その他の多くは ±2%。
- 受け払い = 建玉の金額 (マーク価格 × 数量) × funding rate。プラスならロングがショートに払う。
- 直近の実績 (BTCUSDT、`/fapi/v1/fundingRate` の 500 回分、2026-06-23〜12-06): 平均 +0.0054% / 8 時間、最大 +0.01%、最小 −0.0061%、マイナスは全体の 6.4%。+0.01% ちょうどは 15%。この期間の話であり、相場が荒れると大きく振れる。

## 清算 (USDⓈ-M 先物)

- 現物だけなら清算は無い (借りていないので)。以下は先物の話。
- きっかけ: **マーク価格** (最終約定価格ではない) が清算価格に届いたとき。証拠金率が 100% になると清算 (証拠金率の正確な定義は **未確認**)。公式は 80% 未満を保つよう勧めている。
- 流れ: (1) 未約定の注文を全部取り消す (クロスは全銘柄、分離はその銘柄)。(2) 即時約定か取り消しの注文 (IOC) で建玉を減らす。足りれば止まる。(3) 残りは保険基金が引き取る。(4) 保険基金で足りなければ、反対側で儲かっている人の建玉が強制的に減らされる (ADL)。
- 清算されると清算手数料が引かれる。清算手数料 = 料率 × 建玉の金額 (公式 FAQ。破産した建玉は除く)。API の `liquidationFee` は BTCUSDT・ETHUSDT とも 0.0125 (1.25%)。この API の値が FAQ の料率そのものかは **未確認**。
- 値が飛ぶと、計算上の清算価格より悪い値段で清算されることがある (公式に例あり)。

## 既知の障害・事故

- **2026-10-29 ごろ (20:05 UTC): ホットウォレットの不正出金。** 公式発表で約 63 億ドル相当の流出 (外部の分析会社の集計は約 63.6〜64.3 億ドル。報道による)。出金を一時停止、入金とその他のサービスは継続と発表 (公式 Update #2 による。入金も止まったとする報道もある)。11-12 の告知で、63.4 億ドル超を SAFU (利用者保護の基金) の一部、**先物の保険基金の一部**、会社の資金で補填したと公表。出金の停止は 11-26 の告知で全面解除 (少数のネットワークは保守のため停止中と公式にある)。原因の最終報告は確認時点で **未確認**。API キーについての公式の指示は見つからなかった。
- **2025-10-10: 急落時の混乱。** 20:50〜22:00 UTC の急落で、一部の機能が 21:18 UTC 以降に一時不調。USDE・BNSOL・WBETH が Binance 上で本来の値から大きく外れ、それを担保にしていた利用者が清算された。約 2.83 億ドルを補償。Binance は「現物・先物の約定エンジンと API は動き続けた」と説明。一部の現物ペアでは古い指値が約定して異常な値がついた。
- **2023-03-24: 現物の売買が約 2 時間止まった。** 約定エンジンがトレーリングストップ注文のバグに当たったため。入出金も一時停止 (出典は報道。公式の事後報告は読めておらず細部は **未確認**)。
- **2019-05-07: 7,000 BTC の流出。** 利用者の API キーや 2 段階認証コードが大量に盗まれ、ホットウォレットから 1 回の送金で出た。入出金を約 1 週間止めると発表し (実際の再開日は **未確認**)、SAFU で全額補填。売買は続いた。

## bot で使うときの注意

- **刻みと最小金額は exchangeInfo から読む。** 5 USDT 未満の注文や、刻みに合わない価格・数量は弾かれる。
- **重みを見ながら読む。** 429 が来たら `Retry-After` の秒数だけ必ず待つ。待たないと IP ごと締め出される (最長 3 日)。同じ IP で動く別の bot と上限を分け合う点にも注意。
- **価格だけ読むなら `data-api.binance.vision`**。発注用のホストと分けておくと、片方の不調を切り分けやすい。
- **WebSocket は 24 時間で切れる前提で、つなぎ直しを入れる。**
- **「結果が分からない」応答がある。** 先物の公式ドキュメントは、HTTP 503 のうち "Unknown error" は「通ったかもしれない」ものとして扱い、注文を照会してから再送するよう書いている。現物の公式ドキュメントも、HTTP 5XX と -1007 (10 秒のタイムアウト) は「結果不明」として扱うよう書いている。応答が無い注文は失敗と決めつけず、照会してから出し直す。
- **現物と先物は価格も刻みも別物。** 現物の足で判断して先物で発注するなら、値のずれと刻みの違いを考える。清算は最終約定価格ではなくマーク価格で決まる。
- **取引所が止まること・値が飛ぶことを前提にする。** 上の事故のとおり、売買の停止、出金の停止、一時的な異常値は実際に起きている。置く資金は必要な分だけにし、異常な値を 1 本の足だけで信じない。
- **API キーは出金の権限を付けず、接続元の IP を絞る。** 2019 年の事故は API キーの盗難が入口だった。
- 日本の居住者が binance.com を使えるかどうかなど、規制の扱いはここでは調べていない (**未確認**)。

## 出典

すべて 2026-12-06 に確認。

- 現物の手数料表: https://www.binance.com/en/fee/schedule
- 先物の手数料の計算 (FAQ): https://www.binance.com/en/support/faq/binance-futures-fee-structure-fee-calculations-360033544231
- 現物の刻み・最小金額・レート制限 (公開 API): https://api.binance.com/api/v3/exchangeInfo?symbol=BTCUSDT 、 https://api.binance.com/api/v3/exchangeInfo?symbol=ETHUSDT (同じ値: https://data-api.binance.vision/api/v3/exchangeInfo?symbol=BTCUSDT )
- 現物 REST API の説明 (制限、429 / 418、エンドポイント、足): https://github.com/binance/binance-spot-api-docs/blob/master/rest-api.md
- 現物 WebSocket の説明: https://github.com/binance/binance-spot-api-docs/blob/master/web-socket-streams.md
- 先物 API の一般情報 (429 / 418、503 の扱い): https://developers.binance.com/docs/derivatives/usds-margined-futures/general-info
- 先物の刻み・レート制限・清算手数料 (公開 API): https://fapi.binance.com/fapi/v1/exchangeInfo
- funding の説明 (FAQ): https://www.binance.com/en/support/faq/introduction-to-binance-futures-funding-rates-360033525031
- funding の間隔と上限 (公開 API): https://fapi.binance.com/fapi/v1/fundingInfo
- funding の実績 (公開 API): https://fapi.binance.com/fapi/v1/fundingRate?symbol=BTCUSDT&limit=1000
- 清算の説明 (FAQ): https://www.binance.com/en/support/faq/liquidation-protocols-360033525271
- 2026-10 の事故 (公式、Update #2): https://www.binance.com/square/post/382966351297065
- 2026-10 の事故 (補填完了と準備金証明): https://www.binance.com/en/support/announcement/detail/0729ad59cde74700b4eaa96c33441e71
- 2026-10 の事故 (出金の全面解除、公式 2026-11-26): https://www.binance.com/en/support/announcement/detail/95c463396a034f1ab3994814225e6d69
- 2026-10 の事故 (報道。初報で金額は未確定の段階): https://techcrunch.com/2026/10/29/binance-pauses-withdrawals-as-hackers-suspected-of-stealing-billions-in-crypto/
- 2026-10 の事故 (報道。分析会社の集計): https://www.aljazeera.com/news/2026/10/30/binance-says-6-3bn-stolen-in-biggest-crypto-heist-in-history-what-we-know
- 2025-10-10 の件 (公式): https://www.binance.com/en/support/announcement/detail/d9cb0d52d7c142a5be4f49732bd8760c
- 2023-03-24 の停止 (報道): https://techcrunch.com/2023/03/24/crypto-giant-binance-temporarily-suspends-spot-trading/ 、 https://cointelegraph.com/news/binance-spot-trading-halted-due-to-issue-on-trailing-stop-orders
- 2019-05-07 の流出 (公式): https://www.binance.com/en/support/announcement/binance-security-breach-update-360028031711

## 検証

検証日: 2026-12-06。書いた担当とは別の担当が、出典の URL を開き直し、公開 API を取り直して数字を照合した。binance.com のページは要約ツール経由で読んでおり、原文を一字ずつ照合してはいない (API と GitHub の文書は原文を直接確認)。
