# Binance

確認日: 2026-12-06、2026-12-15 に追記 (数字は公式ページか公開 API で確かめたもの。確かめられなかったものは「未確認」と書いてある。「2026-12-15 追記」と書いた箇所は 12-15 に確かめた分で、実測は 2026-12-15 02:49〜02:55 UTC。BTCUSDT は約 45,300 で、直前 24 時間に −5.0% (高値 47,694・安値 45,055) と下げていた。追記分は末尾の「検証」の対象にまだ入っていない)

## ひとことで

- 世界最大級の中央集権型の取引所 (CEX)。**板方式 (オーダーブック)** で、約定はオンチェーンではなく取引所の中で行われる。
- このリポジトリのコードでは、**現物 (BTCUSDT / ETHUSDT など) の価格・足の取得元と、現物の発注先** の一つ。
- 現物の手数料は一般ユーザーで **maker 0.1% / taker 0.1%**。
- 公開の価格データは鍵なしで読める。制限は IP ごとに **1 分あたり重み 6,000**。
- **2026-10-29 にホットウォレットから約 63 億ドル相当が流出する事故があった。** 出金の停止は 2026-11-26 の公式告知で全面解除。資金を置く量は必要な分だけにする。
- 先物の上場廃止は **告知から 2〜5 日** で、告知の時点から新しく建てられなくなる。告知は鍵なしで読める (2026-12-15 追記)。
- 先物の funding の上限下限は、BTC・ETH が ±0.3%、SOL・XRP・BNB が ±0.375% で、ほかの多くは ±2%。間隔は 4 時間が半分強 (2026-12-15 追記)。

## 仕組み

- 板方式の CEX。資産は取引所が預かる (自分のウォレットにあるわけではない)。
- 現物 (Spot) と USDⓈ-M 先物 (USDT などを証拠金にする無期限・期限付き先物) は別の口座、別の API (`api.binance.com` と `fapi.binance.com`)。
- 現物 BTCUSDT で使える注文の種類: `LIMIT` / `LIMIT_MAKER` / `MARKET` / `STOP_LOSS` / `STOP_LOSS_LIMIT` / `TAKE_PROFIT` / `TAKE_PROFIT_LIMIT` (exchangeInfo の実値)。
- 2026-12-15 追記: **銘柄の数** (公開 API、2026-12-15 02:49 UTC)。
  - 現物 (`/api/v3/exchangeInfo`): 載っているのは 3,770 で、**取引中 (`TRADING`) は 1,395**。残りの 2,375 は `BREAK` (止まったペア。廃止したものも一覧に残る)。取引中の建て通貨は USDT 540・TRY 307・USDC 257・U 48・USD1 31・EUR / FDUSD / JPY / IDR 各 29 など。
  - USDⓈ-M 先物 (`/fapi/v1/exchangeInfo`): 載っているのは 965 で、取引中 824。内訳は 暗号資産の無期限 (`PERPETUAL`) **565**、株・金属などの無期限 (`TRADIFI_PERPETUAL`。例: XAUUSDT・TSLAUSDT・MSTRUSDT・EWYUSDT) **255**、期限付き 4。止まった契約 (`SETTLING`) が 140 (無期限 139、TradFi 1)、上場前 (`PENDING_TRADING`) が 1。建て通貨は USDT 778・USDC 40 など。
  - 上場のペース: 取引中の無期限 820 のうち、`onboardDate` が直近 30 日のもの 21、90 日 69、365 日 321。いちばん新しいのは 2026-12-08 の 4 件。
- 2026-12-15 追記: **先物の指数の中身** は `GET /fapi/v1/constituents?symbol=BTCUSDT` で鍵なしで読める。02:48 UTC の BTCUSDT は Binance 43.5%・OKX 13.0%・Coinbase 13.0% (BTC-USDT の板)・KuCoin / MEXC / Bitget / Bybit 各 6.5%・Gate 4.3%。ほかの場との比較は [[オラクルの比較]]。
- 2026-12-15 追記: 予定のメンテナンスの有無は `GET /sapi/v1/system/status` で鍵なしで読める (02:49 UTC は `normal`)。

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
- 2026-12-15 追記: 先物の料率表のページは 12-15 も数字が読めなかった (VIP の特典が全商品に効くこと、取引高に USDⓈ-M と COIN-M の先物が全部入ることだけ書いてあった)。先物の料率は **未確認のまま**。ほかの場の料率は [[手数料の比較]]。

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

### 主要銘柄の刻みと最小 (2026-12-15 追記)

公開 API の実値 (2026-12-15 02:49 UTC)。BTC・ETH の値は 12-06 と同じだった。

現物 (`/api/v3/exchangeInfo`)

| | 価格の刻み | 数量の刻み = 最小数量 | 最小の注文金額 |
|---|---|---|---|
| BTCUSDT | 0.01 | 0.00001 BTC | 5 USDT |
| ETHUSDT | 0.01 | 0.0001 ETH | 5 USDT |
| SOLUSDT | 0.01 | 0.001 SOL | 5 USDT |
| XRPUSDT | 0.0001 | 0.1 XRP | 5 USDT |
| BNBUSDT | 0.01 | 0.001 BNB | 5 USDT |
| DOGEUSDT | 0.00001 | 1 DOGE | **1 USDT** |

USDⓈ-M 先物の無期限 (`/fapi/v1/exchangeInfo`)

| | 価格の刻み | 数量の刻み = 最小数量 | 最小の注文金額 | 成行の最大数量 | 指値の値段の幅 (`PERCENT_PRICE`) | 清算手数料の欄 (`liquidationFee`) |
|---|---|---|---|---|---|---|
| BTCUSDT | 0.10 | 0.001 BTC | 50 USDT | 120 BTC | ±3% | 1.25% |
| ETHUSDT | 0.01 | 0.001 ETH | 20 USDT | 2,000 ETH | ±3% | 1.25% |
| SOLUSDT | 0.01 | 0.01 SOL | 5 USDT | 80,000 SOL | ±3% | 1.5% |
| XRPUSDT | 0.0001 | 0.1 XRP | 5 USDT | 2,000,000 XRP | ±5% | 1.25% |
| BNBUSDT | 0.01 | 0.01 BNB | 5 USDT | 2,000 BNB | ±5% | 1.25% |
| DOGEUSDT | 0.00001 | 1 DOGE | 5 USDT | 30,000,000 DOGE | ±10% | 1.5% |

- 「指値の値段の幅」は `PERCENT_PRICE` の `multiplierUp` / `multiplierDown` (BTC は 1.03 / 0.97)。何に掛けるか (マーク価格か指数か) は公式の説明を読めておらず **未確認**。成行の滑りの上限らしい `marketTakeBound` も同じ値 (BTC 0.03) だった。
- 先物の DOGE の最小金額 (5 USDT) と現物 (1 USDT) は違う。銘柄ごとにまちまちなので、表を当てにせず API から読む。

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

重みの具体例 (2026-12-15 追記)

応答ヘッダ `X-MBX-USED-WEIGHT-1M` が 1 回の呼び出しでいくつ増えたかを測った (2026-12-15 02:50〜02:55 UTC に 2 回。同じ IP のほかの通信が混ざると増え方がずれるので、2 回の値が合ったものを書いた)。現物の値は公式の REST 文書の表とも一致した。

| 呼び出し | 現物 (`/api/v3/…`、上限 6,000 / 分) | 先物 (`/fapi/v1/…`、上限 2,400 / 分) |
|---|---|---|
| ping・time | 1 | 1 |
| exchangeInfo (全銘柄) | **20** (1 銘柄だけでも 20) | 1 |
| 板 (depth) 100 本 | 5 | 5 |
| 板 500 本 | 25 | 未測定 |
| 板 1,000 本 | 50 | 20 |
| 板 5,000 本 | **250** | 未測定 |
| 足 (klines) 1,000 本 | 2 | 5 (1,500 本で 10) |
| 24 時間の統計 1 銘柄 | 2 | 1 |
| 24 時間の統計 全銘柄 | **80** | 40 |
| 最新価格 / 最良気配 全銘柄 | 4 / 4 | 未測定 |
| 約定 (trades) 1,000 件 / 集約約定 (aggTrades) 1,000 件 | 25 / 4 | 未測定 |
| premiumIndex 1 銘柄 / 全銘柄 | — | 1 / 10 |
| 建玉 (openInterest) | — | 1 |

- たとえば現物で全銘柄の 24 時間の統計を 1 分に 75 回読むと、それだけで上限 (6,000) に届く。
- 現物の板は 2026-11-24 から **最大 7,500 本** まで取れるようになり、5,001〜7,500 本は重み **500** (公式の変更履歴と REST 文書)。
- **先物の `fundingRate` と `fundingInfo` は重みのヘッダが付かない別枠。** 公式文書では、`fundingRate` は `limit` が 200 以下なら `fundingInfo` と合わせて **IP ごとに 5 分 500 回**、200 を超えると **5 分 100 回**。`fundingRate` の `limit` の最大は 1,000 と文書にあるが、`limit=1000` で取っても返ったのは 500 件だった (12-06 も 12-15 も)。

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

### 間隔と上限下限の全体 (2026-12-15 追記)

公開 API `GET /fapi/v1/fundingInfo` と `GET /fapi/v1/premiumIndex` (2026-12-15 02:49 UTC)。

- fundingInfo は **840 件** (12-06 は 838)。間隔は **4 時間 466・8 時間 370・1 時間 4** (12-06 は 465 / 367 / 6)。取引中の無期限 820 はすべて載っていた。
- 種類で分けると、暗号資産の無期限 565 は 4 時間 431・8 時間 130・1 時間 4、株・金属などの無期限 255 は 8 時間 220・4 時間 35。**暗号資産では 4 時間が多数派**。
- premiumIndex の次の授受の時刻も同じ割れ方だった (04:00 UTC が 466、08:00 UTC が 350、03:00 UTC が 4)。

主要銘柄 (いずれも 8 時間ごと)

| | 上限・下限 | 1 段目の維持証拠金率 (参考) |
|---|---|---|
| BTCUSDT | ±0.3% | 0.4% |
| ETHUSDT | ±0.3% | 0.4% |
| SOLUSDT | ±0.375% | 0.5% |
| XRPUSDT | ±0.375% | 0.5% |
| BNBUSDT | ±0.375% | 0.5% |
| DOGEUSDT | ±0.4875% | 0.65% |

- 上限下限の分布 (840 件): **±2% が 742**、±1% 24、±0.375% 22、±1.875% 15、±0.5% 11、±0.75% 7、±0.4875% 6、±0.3% 5 など。
- **確認**: 上の主要銘柄では、上限 = 1 段目の維持証拠金率 × 0.75 になっていた (公式 FAQ の「維持証拠金率 × 0.75」と合う)。この式と合ったのは 820 件のうち 41 件 (上限が狭い組) だけで、±2% の組とは合わない。**推測**: 狭い上限が付くのは主要銘柄だけで、ほかは一律 ±2% の既定値。維持証拠金率は binance.com のサイトが使う公開の口 (`/bapi/futures/v1/friendly/future/common/brackets`。公式 API 文書には無い) から読んだ。正式な API (`/fapi/v1/leverageBracket`) は鍵が要る。
- いまの率 (premiumIndex、取引中の無期限 820): 中央 0.00%、マイナスが 31%。いちばん低いのは −1.44%、いちばん高いのは +0.42% (どちらもその銘柄の 1 回あたり)。BTCUSDT は +0.0001%、ETHUSDT は −0.0144% (8 時間あたり)。金利の欄 (`interestRate`) は 0.01%。
- BTCUSDT の直近の実績 (`fundingRate` の 500 回分、2026-07-01 16:00〜12-15 00:00 UTC): 平均 +0.0052% / 8 時間、最大 +0.01%、最小 −0.0091%、マイナスは 8.2%、+0.01% ちょうどは 15%。**直近 30 日 (90 回) は平均 +0.0029%、マイナスが 22%** で、12-06 に見た期間より低め (理由は調べていない)。ほかの場との比較は [[fundingの比較]]。

## 清算 (USDⓈ-M 先物)

- 現物だけなら清算は無い (借りていないので)。以下は先物の話。
- きっかけ: **マーク価格** (最終約定価格ではない) が清算価格に届いたとき。証拠金率が 100% になると清算 (証拠金率の正確な定義は **未確認**)。公式は 80% 未満を保つよう勧めている。
- 流れ: (1) 未約定の注文を全部取り消す (クロスは全銘柄、分離はその銘柄)。(2) 即時約定か取り消しの注文 (IOC) で建玉を減らす。足りれば止まる。(3) 残りは保険基金が引き取る。(4) 保険基金で足りなければ、反対側で儲かっている人の建玉が強制的に減らされる (ADL)。
- 清算されると清算手数料が引かれる。清算手数料 = 料率 × 建玉の金額 (公式 FAQ。破産した建玉は除く)。API の `liquidationFee` は BTCUSDT・ETHUSDT とも 0.0125 (1.25%)。この API の値が FAQ の料率そのものかは **未確認**。
- 値が飛ぶと、計算上の清算価格より悪い値段で清算されることがある (公式に例あり)。
- 2026-12-15 追記: `liquidationFee` は銘柄で違う。BTC・ETH・XRP・BNB は 1.25%、SOL・DOGE は 1.5% (`/fapi/v1/exchangeInfo`)。
- 2026-12-15 追記: **維持証拠金の段** (binance.com のサイトが使う公開の口 `/bapi/futures/v1/friendly/future/common/brackets`。公式 API 文書には無く、正式な `/fapi/v1/leverageBracket` は鍵が要る。2026-12-15 02:5x UTC)。BTCUSDT は 12 段で、最初の 4 段は次のとおり (ETHUSDT も同じ)。

| 段 | 建玉の金額 | 維持証拠金率 | 最大レバレッジ |
|---|---|---|---|
| 1 | 〜30 万 USDT | 0.4% | 150 倍 |
| 2 | 〜80 万 | 0.5% | 100 倍 |
| 3 | 〜300 万 | 0.65% | 75 倍 |
| 4 | 〜1,200 万 | 1.0% | 50 倍 |

  SOL は 1 段目が 5 万 USDT まで 0.5%・100 倍、DOGE は 8 万 USDT まで 0.65%・75 倍、BNB は 1 万 USDT まで 0.5%・75 倍。この口が返した 1,101 銘柄 (取引中でないものも含む) の 1 段目の最大レバレッジは 20 倍が 260、50 倍 235、10 倍 206、25 倍 151、75 倍 150 など。銘柄ごとに違い、変わるので API から読む。
- 2026-12-15 追記: **保険基金の残高は鍵なしで読める** (`GET /fapi/v1/insuranceBalance`、公式文書では重み 1)。BTCUSDT を含む組 (BTC・ETH・BNB の無期限と期限付き、ETHBTC) は 2026-12-15 00:00 UTC の記録で **USDT 約 6.96 億・USDC 約 2.00 億・BTC 69.6**。全 123 組の合計は USDT 約 15.0 億・USDC 約 4.08 億。何時おきに更新されるかは文書に無く **未確認**。2026-10 の事故の補填に先物の保険基金の一部を使ったと公式にある (下の「既知の障害・事故」) が、その前後の残高は調べていない。
- 2026-12-15 追記: **上場廃止の直前 1 時間は保険基金を使わない** (先物の廃止の告知の本文)。その 1 時間に清算が起きると、即時約定か取り消しの注文 1 本で市場に出し、残りは ADL で処理する。

## 既知の障害・事故

- **2026-10-29 ごろ (20:05 UTC): ホットウォレットの不正出金。** 公式発表で約 63 億ドル相当の流出 (外部の分析会社の集計は約 63.6〜64.3 億ドル。報道による)。出金を一時停止、入金とその他のサービスは継続と発表 (公式 Update #2 による。入金も止まったとする報道もある)。11-12 の告知で、63.4 億ドル超を SAFU (利用者保護の基金) の一部、**先物の保険基金の一部**、会社の資金で補填したと公表。出金の停止は 11-26 の告知で全面解除 (少数のネットワークは保守のため停止中と公式にある)。原因の最終報告は確認時点で **未確認**。API キーについての公式の指示は見つからなかった。
- **2025-10-10: 急落時の混乱。** 20:50〜22:00 UTC の急落で、一部の機能が 21:18 UTC 以降に一時不調。USDE・BNSOL・WBETH が Binance 上で本来の値から大きく外れ、それを担保にしていた利用者が清算された。約 2.83 億ドルを補償。Binance は「現物・先物の約定エンジンと API は動き続けた」と説明。一部の現物ペアでは古い指値が約定して異常な値がついた。
- **2023-03-24: 現物の売買が約 2 時間止まった。** 約定エンジンがトレーリングストップ注文のバグに当たったため。入出金も一時停止 (出典は報道。公式の事後報告は読めておらず細部は **未確認**)。
- **2019-05-07: 7,000 BTC の流出。** 利用者の API キーや 2 段階認証コードが大量に盗まれ、ホットウォレットから 1 回の送金で出た。入出金を約 1 週間止めると発表し (実際の再開日は **未確認**)、SAFU で全額補填。売買は続いた。

2026-12-15 追記 (足りなかった件。どれも公式の告知の原文は見つけられず、出典は報道)

- **2026-12-01: 出金が一時止まった。** Binance の X の投稿 (報道に引用されたもの) で「出金に技術的な問題。約 45 分で戻る見込み」、のちに「直した。たまった出金を処理中で約 20 分」。共同 CEO の Yi He 氏は、10 月の事故のあとに入れた新しい安全の仕組みで、値の振れがあると出金が一時止まるようになった、と説明したと報じられている。時刻・実際の長さ・公式の告知は **未確認**。売買と入金は対象外と報じられている。
- **2025-08-29: 先物 (USDⓈ-M、UM) の売買が全部止まった。** 「短い停止」と報じられた。検索結果の要約には 14:18〜14:36 (UTC+8、約 20 分) とあったが、開いた 2 本の記事には時刻が無く **未確認**。原因は明かされていない。Binance は X で「UM の先物の問題は解消、全ての先物の売買は通常どおり」と発表し、資産は無事と説明した (ロイター経由の報道)。補償の公式発表は見つからなかった。
- **2025-04-15: AWS の障害で出金が 9 分止まった。** AWS のデータセンターの一時的な中断が原因と Binance が X で説明。一部の注文が失敗した、とも書いた。時刻は報道に無く **未確認**。
- まとめ (推測): 公式の告知ページに障害の一覧は無く、短い停止は X の投稿でしか知らされないことが多い。**bot 側で止まったことを検出する** 作りが要る。

## 上場廃止と告知 (2026-12-15 追記)

公開の口と公式の告知による (2026-12-15 に確認)。

- **告知は鍵なしで読める。** binance.com の告知一覧の口 `GET https://www.binance.com/bapi/composite/v1/public/cms/article/list/query?type=1&catalogId=161&pageNo=1&pageSize=50` (161 が「Delisting」の棚)。題・公開時刻 (`releaseDate`)・記事の番号が返り、本文は `.../cms/article/detail/query?articleCode=<番号>` で読める。どちらも公式 API 文書には載っていない、サイトが使う口。
- 件数: この棚の告知は全部で 450。直近 30 日 4・90 日 18・365 日 132。365 日の内訳は、現物のペアの削除 49、マージンの廃止 39、トークンの廃止 13、先物の廃止 12、Alpha (別の売り場) の削除 11、延期 1、その他 7。
- **先物 (USDⓈ-M の無期限) の廃止**: 告知から題にある日付 (0:00 UTC で数えて) まで **1.6〜5.4 日、中央 3.8 日** (365 日で 12 件)。例: PTBUSDT・MITOUSDT は告知 2026-10-21 09:30 UTC、決済 10-23 09:00 UTC (約 2 日後)。
  - この例では告知と同じ時刻 (10-21 09:30 UTC) から、建玉を増やす注文は出せなくなった (減らす注文だけ)。ほかの告知も同じかは 1 件しか読んでおらず **未確認**。一部のマーケットメイカーだけは決済の 30 分前まで出せる、とある。
  - 決済の時刻に残った建玉は全部閉じて自動で精算し、そのあと廃止する。精算の値段の決め方は告知に書いていない (**未確認**)。
  - 直前 1 時間の清算は保険基金を使わない (上の「清算」)。廃止までの間に、レバレッジの上限・維持証拠金・funding の上限・指数の中身・マーク価格の決め方を予告なしに変えることがある、とある。
  - 判断の材料に挙げているのは、出来高と流動性、ネットワークの安全、規制、供給やトークンの設計の変更、調査への応答、不正の証拠など (数字の基準は書いていない)。
  - いま決済の予定が入っている無期限は無かった (`/fapi/v1/exchangeInfo` の `deliveryDate` が既定値 2100-12-25 以外のものが 0 件。02:49 UTC)。**推測**: 廃止が決まった無期限はここに決済の時刻が入るので、告知を読まなくても気づける。確かめた例はまだ無い。
- **現物のトークンの廃止**: 告知から売買停止まで **10.6〜16.9 日、中央 13.7 日** (365 日で 13 件)。例: GLMR・GNS・HEI・MOVR は告知 2026-12-08 03:00 UTC、売買停止 12-22 03:00 UTC。入金の反映は停止の翌日まで、出金は約 2 か月後 (2027-02-21) まで。そのあとステーブルコインに換えることがある (保証はしない)。**同じトークンの先物は、現物より先に (この例では 12-14 09:00 UTC) 決済された**。
- **現物のペアだけの削除** (トークンは残る): 告知から 2〜3 日 (中央 2.6 日、49 件)。
- ほかの場の廃止のルールは [[OKX]]・[[Bybit]]。

## bot で使うときの注意

- **上場廃止の告知を定期的に読む** (2026-12-15 追記)。先物は告知から 2〜5 日で強制的に精算され、読んだ例では告知の時点で建て増しも止まった。同じトークンの先物が現物より先に閉じることもある。exchangeInfo から銘柄が消えたり `SETTLING` になったりしても落ちない作りにする。
- **重い呼び出しを避ける** (2026-12-15 追記)。現物の exchangeInfo (20)・全銘柄の 24 時間統計 (80)・板 5,000 本 (250) は重い。銘柄の一覧は起動時と 1 日数回で足りる。funding の履歴 (`fundingRate`) は重みと別に 5 分 500 回 (または 100 回) の枠がある。
- **funding の間隔は銘柄ごとに読む** (2026-12-15 追記)。暗号資産の無期限は 4 時間が多数派で、BTC・ETH の 8 時間は少数派。上限下限も ±0.3%〜±2% と銘柄で違う。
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

下の「2026-12-15 に確認」の組以外は、すべて 2026-12-06 に確認。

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
- 2026-12-15 に確認 (追記分。計算は `scripts/binance_spec.py`):
  - 銘柄の数・刻み・状態 (公開 API): https://api.binance.com/api/v3/exchangeInfo 、 https://fapi.binance.com/fapi/v1/exchangeInfo
  - funding の間隔・上限・いまの率・実績 (公開 API): https://fapi.binance.com/fapi/v1/fundingInfo 、 https://fapi.binance.com/fapi/v1/premiumIndex 、 https://fapi.binance.com/fapi/v1/fundingRate?symbol=BTCUSDT&limit=1000
  - 指数の中身・保険基金・メンテナンス (公開 API): https://fapi.binance.com/fapi/v1/constituents?symbol=BTCUSDT 、 https://fapi.binance.com/fapi/v1/insuranceBalance 、 https://api.binance.com/sapi/v1/system/status
  - 維持証拠金の段 (サイトの公開の口、公式 API 文書には無い): https://www.binance.com/bapi/futures/v1/friendly/future/common/brackets
  - 重み (公式文書): https://github.com/binance/binance-spot-api-docs/blob/master/rest-api.md 、 変更履歴 (板 7,500 本): https://github.com/binance/binance-spot-api-docs/blob/master/CHANGELOG.md 、 funding の履歴の制限: https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Get-Funding-Rate-History 、 保険基金の口: https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Insurance-Fund-Balance
  - 先物の料率表 (数字は読めず): https://www.binance.com/en/fee/futureFee
  - 上場廃止の告知の一覧と本文 (サイトの公開の口): https://www.binance.com/bapi/composite/v1/public/cms/article/list/query?type=1&catalogId=161&pageNo=1&pageSize=50 、 例: https://www.binance.com/en/support/announcement/detail/c30e6891afa54651ba950f8af144f861 (先物 PTBUSDT・MITOUSDT)、 https://www.binance.com/en/support/announcement/detail/a9b5f94d2f3b4c8c9acf1ce01aae75de (現物 GLMR ほか)
  - 2026-12-01 の出金停止 (報道): https://www.mitrade.com/insights/news/live-news/article-3-2288559-20261201
  - 2025-08-29 の先物の停止 (報道): https://www.thestar.com.my/tech/tech-news/2025/08/29/binance-says-all-futures-trading-is-temporarily-unavailable 、 https://thedefiant.io/news/cefi/binance-restores-futures-trading-after-brief-unified-margin-outage-e8dc4d9c
  - 2025-04-15 の AWS の障害 (報道): https://fortune.com/crypto/2025/04/15/binance-crypto-exchanges-amazon-web-services-aws-outage

## 検証

検証日: 2026-12-06。書いた担当とは別の担当が、出典の URL を開き直し、公開 API を取り直して数字を照合した。binance.com のページは要約ツール経由で読んでおり、原文を一字ずつ照合してはいない (API と GitHub の文書は原文を直接確認)。

2026-12-15 の追記分は未検証。
