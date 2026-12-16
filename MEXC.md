# MEXC

確認日: 2026-12-16 (数字は公式ページか公開 API で確かめたもの。確かめられなかったものは「未確認」と書いてある。報道などの二次情報はそうと書いてある。実測は 2026-12-16 03:12〜03:18 UTC。このとき現物 BTCUSDT は約 44,820 で、直前 24 時間に −1.2% (高値 46,150・安値 43,677)。先物 BTC_USDT のティッカーでは直近 30 日で −31% と、下げ相場の中だった)

## ひとことで

- 海外の中央集権型の取引所 (CEX)。**板方式**。現物 (`api.mexc.com`) と USDT 建ての無期限先物 (`contract.mexc.com`) を扱う。運営会社は利用規約では MEXC (Comoros) Ltd。
- **上場が速く、銘柄が多いが、ほとんどは薄い。** 現物は 1,575 ペア (USDT 建て 1,261) で、**USDT 建ての 76% (956) は 1 日の出来高が 10 万ドル未満**。無期限先物は 1,181 銘柄で、そのうち 556 は株・指数・商品。直近 30 日で現物 35 ペア・先物 59 銘柄が新しく出た。
- 手数料の欄 (公開 API の銘柄ごとの値): 現物は **maker 0**、taker は主要な銘柄 0.05%・多くの銘柄 0.08%・審査中の銘柄 0.2%。先物は画面からなら maker 0〜0.01% / taker 0〜0.04% だが、**API からの先物の注文は別料金で maker 0.06% / taker 0.08%** (2026-06-01 からの公式の告知)。「0 手数料」は API の利用者には効かない。
- **先物の注文の API は 2022-07 から約 3 年 8 か月止まっていて、2026-03-31 に再開した** (KYC が要る)。「イノベーション」区分の先物は今も API で注文できない。
- funding の上限は **多くの銘柄で ±3%** と広い (BTC・ETH は ±0.18%)。間隔は 8 時間 678・4 時間 499・1 時間 12。
- **規制と口座の凍結の話が多い。** 米国の FinCEN が 2026-11-06 に MEXC Global を「主要なマネロン懸念」と認定し、米国の金融機関との資金のやりとりを禁じた (発効は 2027-01-09 に延期)。2025 年には利用者の数百万ドルを「規約違反」で止めて、のちに謝った件がある。利用規約は米国・英国・カナダ・シンガポール・香港・中国本土・フランス・オランダなどを対象外にしている。**日本は規約の一覧に無いが、金融庁は無登録業者として警告している。**

## 仕組み

- 板方式の CEX。資産は取引所が預かる。
- 現物 API v3 (`https://api.mexc.com/api/v3/…`) は Binance とほぼ同じ形 (`exchangeInfo`・`ticker/24hr`・`depth`・`klines`)。ただし欄の中身は違う (下の刻みの節)。`exchangeInfo` の `rateLimits` は空で、上限は文書でしか分からない。
- 先物 API (`https://contract.mexc.com/api/v1/contract/…`)。公式の更新履歴では 2026-01-19 に先物 API の基本のドメインが `https://api.mexc.com` に変わったが、`contract.mexc.com` も 12-16 にふつうに返った。数量は「枚」で、1 枚の大きさは `contractSize` (BTC_USDT は 0.0001 BTC)。
- **銘柄の区分** が手数料と API の可否を左右する。
  - 現物の `conceptPlates`: `Main` (主要)・`Innovation`・`Assessment` (審査中) など。区分ごとに taker の欄が違う (手数料の節)。
  - 先物の `type`: 1 が暗号資産 625、2 が株・指数・商品 556 (NVIDIA_USDT・SOXL_USDT・USOIL_USDT・NAS100_USDT など。2 の意味は API の値から読んだ推測)。24 時間の売買代金の 24% (25 億ドル) は type 2。
  - 先物の「イノベーション区分」(Futures Innovation Zone、2026-03-03 の告知): 注目が集まって値動きが荒い銘柄の区分で、**API では注文できない**。12-16 に `apiAllowed` が `false` だったのは 12 銘柄 (TWO・HODL・CLAWDE・PUNCH など、出たばかりのもの)。
- 準備の証明 (PoR): MEXC のプレスリリースでは 2026-09 時点で BTC 297%・USDT 119% (Hacken が確かめたと書いてある)。MEXC 自身の発表で、原本は開いていない (**未確認**)。

### 銘柄の数 (公開 API、2026-12-16 03:12 UTC)

| | 現物 (`/api/v3/exchangeInfo`) | 無期限先物 (`/api/v1/contract/detail`) |
|---|---|---|
| 載っている数 | 1,575 (すべて `status` = 1) | 1,181 (すべて `state` = 0) |
| 売買できる | 1,517 (`isSpotTradingAllowed`) | API で注文できる 1,169 |
| 建て通貨 | USDT 1,261・USDC 219・USD1 36・BTC 19・EUR 16 | USDT 1,120・USDC 41・USD1 10・コイン建て 10 |
| 直近 7 / 30 / 90 / 365 日に出たもの | 13 / 35 / 66 / 402 (`firstOpenTime`) | 12 / 59 / 215 / 619 (`createTime`) |
| いちばん新しい | BROKUSDT (2026-12-15 13:10 UTC) | VXUS_USDT (12-15 09:40 UTC) |

- 現物は Binance と違い、**止まったペアは一覧に残らない** (止まったものが 0 件)。Binance の現物の取引中 1,395 ペア ([[Binance]]) より多い。MEXC の USDT 建て現物 1,261 のうち **876 は Binance の現物に同じ名前のペアが無い**。
- 先物の 1 年の新規 619 は、[[Binance]] の暗号資産の無期限の 1 年の新規 (321) の約 2 倍。ただし MEXC は株・指数の先物を足した数。
- ほかの数え方 (公式サイトの「◯◯ 銘柄以上」) は今回見ていない。

### 出来高と板の薄さ (公開 API、2026-12-16 03:18 UTC)

- 現物 USDT 建て 1,261 ペアの 24 時間の出来高の合計は **約 10 億ドル**。上位は BTC 2.97 億 / ETH 1.60 億 / USDC 0.98 億 / SOL 0.92 億 / XRP 0.36 億 / ENA 0.31 億 / NEAR 0.25 億。
- **1 日 10 万ドル未満が 956 ペア (76%)、1 万ドル未満が 140、100 万ドル未満が 1,218 (97%)。**
- 最良の買値と売値の幅の中央値は **約 56 bp (0.56%)**。100 bp を超えるペアが 379。
- 先物の USDT 無期限 1,129 の 24 時間の売買代金の合計は約 105 億ドル (BTC 41 億 / ETH 10 億 / ZEC 7.6 億 / SOXL 6.3 億 / SOL 5.3 億 / XAU 3.7 億)。**983 銘柄 (87%) は 100 万ドル未満**。最良気配の幅の中央値は 10 bp。

## 手数料

### 公開 API の銘柄ごとの欄 (2026-12-16)

現物 (`exchangeInfo` の `makerCommission` / `takerCommission`)

| 区分 (`conceptPlates`) | 例 | maker | taker | 数 |
|---|---|---|---|---|
| Main | BTC・ETH・SOL・XRP・DOGE | 0 | **0.05%** | USDT 建て 172 (うち Main の印 170) |
| Innovation | ほとんどのアルト・株トークン | 0 | **0.08%** | USDT 建て 914 (うち Innovation の印 900) |
| Assessment (審査中) | ST の印の付いたものが多い | 0 | **0.2%** | USDT 建て 173 (うち Assessment の印 164) |
| USDC 建て | BTCUSDC など | 0 | 0 | 217 |
| USD1 建て | | 0.01% | 0.01% | 36 |

- **公式のページどうしが合っていない。** 「0 手数料」のページは「現物はすべて maker・taker とも 0%」と書く一方、同じページの規約に「機関・マーケットメーカー・プロジェクト・**API の利用者は 0 手数料の対象外**」とある。MEXC の解説記事 (2026-12-03 公開、数字は 10-08 時点) は「現物は maker 0%、taker は標準 0.05%」。料率表のページ (`/info/fee`) は数字が空で、「maker の料率はイベントや地域で変わる。約定の履歴を見よ」とだけ書いてある。
- **bot (API) で売買するなら、上の API の欄の値が実際に近い** と考えている (推測。自分の口座で確かめていない)。
- MX (MEXC のトークン) で払う割引は、料率表のページでは「0%」と表示され、実態は **未確認**。

先物 (`contract/detail` の `makerFeeRate` / `takerFeeRate`)

| maker / taker | 数 | 例 |
|---|---|---|
| 0.01% / 0.04% | 634 | 多くの銘柄・PEPE_USDT (`feeRateType` は `BASE`) |
| 0% / 0.02% | 395 | 期間限定の割引 (`TEMP` が 367) が多い |
| 0% / 0% | 136 | SOL_USDT・DOGE_USDT など |
| 0% / 0.01% | 12 | BTC_USDT・HYPE_USDT |
| 0.04% / 0.10% | 4 | イノベーション区分 (2026-03-03 の告知の料率と同じ) |

- BTC・HYPE の 0% / 0.01% は 2026-11-23 からの値下げ (報道。「対象の地域の利用者だけ」)。BTCUSDT は 2026-06-17 にも同じ値への変更の告知がある (「特定の地域の一部の利用者だけ」)。
- **API からの先物の注文は別料金。** 公式の告知: 2026-03-31 の API 再開時は maker 0.01% / taker 0.05% → 05-01 に 0.04% / 0.06% → **06-01 から 0.06% / 0.08%** (告知の掲載は 03-30・04-30・05-28、切り替えは 03-31 06:00 UTC・05-01 08:00 UTC・06-01 08:00 UTC。03-30 の告知は「再開」でなく「API の先物取引の開始」と書いている)。「0 手数料のイベントや MX の割引より優先」の一文は 05-01 と 06-01 の告知にある。イノベーション区分を除く全銘柄に掛かる (3 本の告知とも)。**上の表の欄の値は API の注文には当たらない。** 画面からの注文より API のほうが高い、ほかの場とは逆の作り。
- 地域で料率を変えた告知もある (例: 2025-08-08 からパラオとチェコは先物 maker 0.01% / taker 0.04%)。
- ほかの場との比較は [[手数料の比較]]。

## 最小注文単位と刻み

現物 (`/api/v3/exchangeInfo`、2026-12-16 03:12 UTC)

| | 価格の桁 (`quotePrecision`) | 数量の刻み (`baseSizePrecision`) | 最小の注文金額 (`quoteAmountPrecision`) | 1 注文の最大金額 | 指値の値段の幅 |
|---|---|---|---|---|---|
| BTCUSDT | 小数 2 桁 (0.01) | 0.000001 BTC | 1 USDT | 400 万 USDT | ±0.5% |
| ETHUSDT | 0.01 | 0.0001 ETH | 1 USDT | 400 万 USDT | ±0.5% |
| SOLUSDT | 0.01 | 0.01 SOL | 1 USDT | 200 万 USDT | ±2% |
| XRPUSDT | 0.0001 | 0.1 XRP | 1 USDT | 200 万 USDT | ±2% |
| DOGEUSDT | 0.00001 | 1 DOGE | 1 USDT | 200 万 USDT | ±2% |

- **欄の名前が Binance と似ているが意味が違う。** `quoteAmountPrecision` は「最小の注文金額」、`baseSizePrecision` は「数量の刻み」として使われている (値から読んだ推測。公式文書の説明は確かめていない)。Binance のような `LOT_SIZE` / `PRICE_FILTER` は無い。
- 「指値の値段の幅」は `PERCENT_PRICE_BY_SIDE` の `bidMultiplierUp` / `askMultiplierDown` (BTC は 0.005)。何に対する幅か (直近の値段か指数か) は **未確認**。全体では ±20% が 1,339 ペア、±10% が 157、±50% が 41。
- 注文の種類は `LIMIT` / `MARKET` / `LIMIT_MAKER` の 3 つ。
- 最小の注文金額は 1,542 ペアが 1 USDT。

USDT 無期限 (`/api/v1/contract/detail`)

| | 価格の刻み | 1 枚 | 最小 | 最大倍率 | 1 段目の維持証拠金率 | 清算手数料の欄 |
|---|---|---|---|---|---|---|
| BTC_USDT | 0.1 | 0.0001 BTC | 1 枚 | **500 倍** | 0.1% | 0.04% |
| ETH_USDT | 0.01 | 0.01 ETH | 1 枚 | 500 倍 | 0.1% | 0.01% |
| SOL_USDT | 0.01 | 0.1 SOL | 1 枚 | 300 倍 | 0.23% | 0.01% |
| XRP_USDT | 0.0001 | 1 XRP | 1 枚 | 300 倍 | 0.23% | 0.02% |
| DOGE_USDT | 0.00001 | 100 DOGE | 1 枚 | 300 倍 | 0.23% | 0.02% |
| HYPE_USDT | 0.001 | 0.1 HYPE | 1 枚 | 100 倍 | 0.5% | 0.02% |

- 最大倍率の分布: 20 倍 670・50 倍 216・100 倍 120・200 倍 55・125 倍 53。1,000 倍が 3 銘柄ある (XAU_USDT・SILVER_USDT・XAUT_USDT)。
- 注文の値段の幅: BTC は `bidLimitPriceRate` 0.1 (±10%)、成行の滑りの上限らしい `marketOrderPriceLimitRate2` は 0.005。意味は文書で確かめていない (**未確認**)。
- 同時に出せる注文の数は `maxNumOrders` [200, 50] (条件付き注文が 50 と見える。**未確認**)。現物は口座ごとに未約定 500 本まで (公式 FAQ)。

## API のレート制限

現物 (公式の API 文書 spot v3)

- **エンドポイントごとに、IP ごと・UID ごとに 10 秒あたり 500** (重みつき)。
- 重みの例: `exchangeInfo` 10、`depth` 1、`klines` 1 (文書は 1 回最大 1,000 本・既定 500。ただし 2026-12-16 の実測では `limit=1000` でも返ったのは 500 本で、1 分足は約 30 日しか遡れない。[[APIのレート制限の比較]] の実測)、`ticker/24hr` は 1 銘柄 1・全銘柄 40。
- 超えると HTTP 429。無視して送り続けると IP が自動で締め出され、**2 分〜3 日**、繰り返すほど長くなる (Binance と同じ書き方)。
- 署名つきの `recvWindow` は既定 5,000 ms、最大 60,000 ms。
- WebSocket: 1 本の接続は最長 24 時間。購読が無いと 30 秒で切られる。**1 接続で 30 購読まで** (Binance の 1,024 よりずっと少ない)。送信は 1 秒 100 回まで。サーバーの ping に pong を返す。

先物 (公式の API 文書 contract v1)

- 多くのエンドポイントは **2 秒あたり 20 回**。銘柄の一覧 (`contract/detail`) は **5 秒に 1 回**、まとめ発注は 2 秒に 1 回。超えるとエラーコード 510 (「頻度が多すぎる」)。
- WebSocket は `wss://contract.mexc.com/edge`。自分から `{"method":"ping"}` を送り、1 分来ないと切られる (10〜20 秒ごとを勧めている)。
- **先物の注文・取り消しの API は 2022-07-25 から「メンテナンス中」で止まっていた。** 公式の更新履歴では 2026-03-31 に「メンテナンス終了、取引の口を再開」。KYC を済ませた口座だけが先物の注文の権限を持つ API キーを作れる。古い文書のページ (`mexcdevelop.github.io`) には今も「Under maintenance」と出ているので、新しい文書 (`mexc.com/api-docs/futures/…`) を見る。

## funding (USDT 無期限)

- 計算 (公式の説明): `Funding Rate = 金利 + clamp(プレミアム指数, −0.05%, +0.05%)`。受け払い = 建玉の金額 (数量 × fair price) × funding rate。既定の金利の値は公式の説明に無く **未確認**。
- 間隔: 公式は「ふつうは 8 時間ごと (00:00 / 08:00 / 16:00 UTC)、銘柄で違う」。公開 API `GET /api/v1/contract/funding_rate` (12-16 03:12 UTC、1,190 件) の `collectCycle` は **8 時間 678・4 時間 499・1 時間 12・24 時間 1**。暗号資産 (type 1) は 4 時間 463・8 時間 153、株など (type 2) は 8 時間 522 がほとんど。
- 銘柄ごとに「間隔を 1 時間に変えた」告知が多数ある (例: 2025-06-19 FUNUSDT、2025-05-30 FLOCKUSDT・LPTUSDT。上限は ±3% のまま)。上限に張り付いたら自動で変わるという規則は見つからず、**決まりは未確認**。
- **上限と下限は広い。** `maxFundingRate` は **±3% が 822 件**、±0.02% が 247 (ほとんど株など)、±2.5% が 81、±0.75% が 30 (SOL など)、BTC_USDT・ETH_USDT は ±0.18%。[[Binance]] の BTC ±0.3%・その他の多く ±2% と比べ、アルトは MEXC のほうが広い。
- いまの率 (12-16 03:12 UTC): 中央 +0.005%、マイナス 20%。いちばん低いのは CFG_USDT −0.99% (4 時間)、高いのは FRHCSTOCK_USDT +0.28% (8 時間)。BTC_USDT +0.006%、ETH_USDT +0.0052% (8 時間あたり)。
- **BTC_USDT の実績** (`/api/v1/contract/funding_rate/history`、600 回分、2026-05-30 08:00〜12-16 00:00 UTC、すべて 8 時間): 平均 +0.0048% / 8 時間、最大 +0.01%、最小 −0.009%、マイナスは 10.2%、+0.01% ちょうどは 13.2%。**直近 90 回 (30 日) は平均 +0.0032%、マイナス 20%**。[[Binance]] の同じ時期の値 (180 日平均 +0.0052%、直近 30 日 +0.0029%・マイナス 22%) とほぼ同じ形。
- ETH_USDT の直近 100 回 (2026-11-13〜12-16): 平均 +0.0024%、最小 −0.0189%、マイナス 29%。
- ほかの場との比較は [[fundingの比較]]。

## 清算 (USDT 無期限)

- きっかけ: **fair price** (マーク価格にあたる) で判定する。最終約定価格ではない。維持証拠金率が 100% になると清算 (公式の解説、2026-11-24 更新)。
- 流れ (公式の解説):
  1. 未約定の注文を取り消す (クロスは全部、分離はその銘柄)。クロスで同じ銘柄のロングとショートがあれば相殺する。
  2. **段ごとに一部を清算する。** 破産価格で建玉の一部を閉じてリスクの段を下げ、証拠金率が 100% を切るか最下段に着くまで繰り返す。
  3. 残りは清算エンジンが **破産価格で引き取る**。この引き取りは約定エンジンを通らないので、**約定の記録と足には出ない**。
  4. 破産価格より良く閉じられれば残りは保険基金へ、足りなければ保険基金が埋める。
  5. 保険基金で足りなければ **ADL** (利益と実効レバレッジの大きい反対側の建玉を強制的に減らす。順位は 損益率 × 実効レバレッジ)。
- 維持証拠金の段は `contract/detail` の `riskLimitCustom` に出る。BTC_USDT は 6 段で、12 万枚 (12 BTC) まで 0.1%・500 倍、31 万枚まで 0.4%・200 倍、98 万枚まで 0.5%・100 倍、280 万枚まで 1%・50 倍、2,500 万枚まで 2%・20 倍、3,200 万枚まで 5%・10 倍。
- 清算手数料: API の `liquidationFeeRate` は 0.02% が 1,082 銘柄、0 が 83、BTC_USDT は 0.04%。公式の解説の例は 0% で計算しており、この欄が実際の清算手数料かは **未確認**。0 手数料のイベントは清算には効かない (0 手数料のページの規約)。
- 保険基金の残高は鍵なしで読める: `GET https://contract.mexc.com/api/v1/contract/risk_reverse/BTC_USDT` (BTC_USDT は約 1.210 億 USDT。2026-12-17 に確認。[[清算の比較]])。

## 上場廃止

- **告知の一覧** は https://www.mexc.com/announcements/delistings (12-16 時点で 77 ページ)。告知を返す公開 API は見つけていない (**未確認**)。
- **先物は告知から 2〜3 日** が多い。直近の例: 12-11 告知 → CATEUSDT 12-14 13:00 UTC、12-04 → KORUSDT 12-07、12-01 → 9 銘柄 (SYN・SANTOS など) 12-05 07:00 UTC、11-27 → JAGENTUSDT 11-29。USD1 建ての先物はまとめて廃止された (12-01 告知で BNB・DOGE・LINK など 10 本 → 12-04、12-08 告知で NAS100・SOXL・NEAR・ENA など 11 本 → 12-11)。一覧の表示では CADUSDT は **11-21 の告知で廃止が 11-20 23:30 UTC** と、告知が後になっていた (表示の時差かは **未確認**)。
- イノベーション区分の先物の廃止 (2026-03-03 の告知): 告知のあとは新しく建てられず、閉じるだけ。決済の値段は fair price で、時刻は前もって告知する。
- **現物は「ST の印」→ 廃止。** ST の規則 (2025-05-21 の版): 上場後 3 日で 60% 超の下落、30 日続けて保有額の平均が 5 万 USDT 未満、**15 日続けて買値と売値の差の平均が 2% 超**、**15 日の平均で他の CEX との値段の差が 15% 超**、チームの活動停止などで ST が付く。**リスクが大きいと判断されると ST から 3 日で廃止**、2 回目に当たった銘柄は予告なしで廃止できる。毎月「ST 警告」の告知が出る (2026-12-02 の告知は 12-05〜12-21 の廃止予定を載せ、廃止後 30 日は出金できると書いている)。
- 公開 API の現物の `st` は **95 ペアが `true`** (12-16)。taker 0.2% (審査中) の USDT 建て 173 ペアのうち 62 が ST。
- 先物の一覧に `state` が 0 以外のものは無く、廃止が決まった銘柄を API の欄で見分ける方法は見つけていない (**未確認**)。`funding_rate` と `ticker` には載っているが `contract/detail` に無い銘柄が 9 つあった (TON_USDT・WBTC_USDT・MX_USDT など。止まった銘柄か **未確認**)。
- 株の分割などの扱いの方針は見つけていない ([[配当とルール変更で動く値差]] と同じく **未確認**)。

## 利用できない国と規制

- **利用規約 (2026-12-09 更新)** の対象外の国: 北朝鮮・キューバ・スーダン・イラン・**中国本土・シンガポール・マレーシア・米国・英国・香港**・カザフスタン・ロシア・ロシアが支配するウクライナの地域・ベラルーシ・**カナダ・フランス (海外の地域を含む)・オランダ**、と EU・OFAC・FATF の制裁の対象の国。「この一覧は全部ではなく、変わることがある」とある。規約の準拠法はイングランド・ウェールズ法、紛争は香港での仲裁。
- **日本は規約の一覧に無い。** ただし:
  - 金融庁は無登録の海外業者として MEXC に警告を出し、一覧に載せている ([[国の違い]] の 7)。報道では 2024-11-28 に Bybit・Bitget・KuCoin などと同じ文面の警告が出た。金融庁の一覧 (令和 8 年 11 月更新) では MEXC Global への警告は **令和 5 年 3 月と令和 6 年 11 月の 2 回** 載っている (2026-12-16 検証で確認)。
  - 2025-02 に金融庁が Apple と Google に、MEXC など 5 社のアプリを日本で配らないよう求め、Apple は日本の App Store から外した (報道。The Block の 2025-02-07 の記事が Nikkei の報道として伝えている。Apple が外したのも「報じられている」で、Apple や金融庁の発表は見ていない。Google はその時点で未回答)。
  - MEXC が日本の新規登録を止めたという公式の告知は見つけられなかった (**未確認**。Bybit は 2025-10-31 に止めた。[[Bybit]])。
- **米国 (2026-11):** FinCEN が 2026-11-06 に、ロシアがらみの不正な資金の流れについて MEXC Global を「主要なマネーロンダリングの懸念がある外国の金融機関」と認定する命令 (section 9714) を出した。米国の金融機関は MEXC Global (支店・子会社・後継の会社を含む) との資金のやりとり (暗号資産を含む) が禁じられる。発効は当初 2026-12-10 → **2027-01-09 に延期** (FinCEN の FAQ、2026-12-08)。命令の本文 (Federal Register の公開前の版) では、2021-05〜2026-05 に **少なくとも 167 億ドル** の不正とみられる資金の動きを扱ったとされる (報道の「160 億ドル」はこれを丸めたもの)。
- **ほかの規制当局:** セーシェルの FSA は 2026-05-26 に、MEXC を運営する MX Global Ltd が 2025-01-01 から無許可で営業していたとして措置を始めた (FSA は利用者の資金回収を助けられないと書いている)。ドバイの VARA は 2026-06-22 に MX Global に罰金などの措置 (2022〜2026-04 の無許可の営業と KYC の不備。金額は書いていない)。香港の SFC は 2024-03 に無許可の業者の一覧に載せた (報道)。オランダは MiCA の許可が無いとして撤退中 (報道)。
- **注意:** 運営会社の名前は資料によって違う (利用規約は MEXC (Comoros) Ltd、セーシェル FSA と VARA は MX Global Ltd、FinCEN は MEXC Global)。

## 既知の障害・事故

- **2025-07〜10 の「White Whale」の件 (凍結):** 利用者 (仮名の大口のトレーダー) の約 310 万ドルが 2025-07 から止められた (310 万は 2025-08 の Cointelegraph などの報道。Decrypt は「300 万ドル」と書く)。MEXC は「同じ 1 秒に 2 つの注文を出しており手動ではない = 規約違反、資金は没収」と主張。本人が SNS で懸賞金つきの運動を起こし、MEXC がマレーシアでの対面の本人確認を求めたと本人が訴え、報じられた (2025-08、cryptonews など。MEXC は KYC の件へのコメントを断った)。**2025-10-31 に MEXC の CSO が「我々の間違いだった」と謝り、資金を返した** (Decrypt)。似た件の「早く解決する窓口」を作ると約束。報道ではこの騒ぎの中で MEXC からの BTC の出金件数が 1 日約 40 から 1,237 に増えた (Decrypt が CryptoQuant の値として。1,237 は 2025-07 中ごろの値)。
- **ほかの凍結の訴え:** 2025-04 に別の利用者が約 200 万 USDT を「リスク管理」で予告なしに止められたと訴えた (Cointelegraph の記事の検索結果の抜粋。原文は開けず **未確認**)。White Whale は「数百人から同じ相談が来た」と言っているが、確かめた資料は無い。
- **利用規約で口座を止められる条件 (2026-12-09 版):** 「異常な取引・疑わしい取引」を見つけたら予告なしに止められる (9 条)。違反の疑いで口座と中の資産を凍結できる (21 条)。禁止された事業とのつながりの疑いで「予告なしに即時」凍結 (20 条)。「リスク資産」とみなしたものを予告なしに隔離したウォレットに移せる (21A 条)。本人確認が済まないと出金を禁じられる (53 条)。口座は 1 人 2 つまで (5 条)。規約が取り込んでいる「リスク管理の指針」の本文は読めていない (**未確認**)。
- **先物 API の長い停止:** 2022-07-25 から 2026-03-31 まで、先物の注文・取り消しの API が止まっていた (上の節)。
- 取引所の資金が盗まれた大きな事故は、今回の調べでは見つからなかった (探しきれていない。**未確認**)。

## bot で使うときの注意

- **日本の居住者が使ってよいかは人間の確認が要る** ([[国の違い]] の 7)。規約の一覧に日本は無いが、金融庁の警告の対象。米国の FinCEN の命令が 2027-01-09 に発効すると、米国の金融機関を通る資金の出入りが止まる。ここでは公開 API を読むところまで。
- **薄い銘柄の値段を、ほかの場の参考に使うのは危うい。** 12-16 03:18 UTC に、MEXC と Binance の両方にある USDT 建て現物 366 ペア (同じ名前で別のトークンだった 3 つを除く) の仲値のずれを比べた (`scripts/mexc_spec.py`)。

  | MEXC の 24 時間の出来高 | ペア数 | ずれの中央値 | 最大 | 0.5% 超 | MEXC の気配の幅の中央値 |
  |---|---|---|---|---|---|
  | 10 万ドル未満 | 297 | 0.10% | 2.5% | 50 | 0.34% |
  | 10 万〜100 万ドル | 33 | 0.03% | 0.53% | 1 | 0.13% |
  | 100 万〜1,000 万ドル | 26 | 0.02% | 0.42% | 0 | 0.05% |
  | 1,000 万ドル以上 | 10 | 0.01% | 0.11% | 0 | 0.02% |

  - 出来高 10 万ドル未満では、6 つに 1 つが 0.5% 以上ずれていた (RAD −2.5%・VTHO・LUNC・WIN・HEI・PROM・CFX が 1.8〜2.4%)。一瞬の値で、ずれが続くかは測っていない。2026-12-16 03:22 UTC の取り直しでは、両方にある 369 ペアのうち 10 万ドル未満 300 で 0.5% 超が 51 と同じ形だったが、100 万〜1,000 万ドルの組にも 0.72% ずれたものが 1 つ出た (一瞬の値なので組ごとの最大は毎回変わる)。
  - **同じ名前で別のトークンがある。** MEXC の `QIUSDT` は「Quantum Inu」(2026-12-03 上場) で、Binance の QIUSDT と 79% 違った。`AIUSDT` (MEXC では Gensyn) も 11% 違った。除いた 3 つの残りの 1 つは `ARKUSDT` (03:22 UTC の取り直しで +18.9%)。MANTRAUSDT も 4% 違い、同じものか **未確認**。名前ではなく `fullName` と `contractAddress` で突き合わせる。
  - それでも MEXC の値段はほかの場の指数に入っている。Binance の BTC 先物の指数に 6.5% ([[Binance]])、Gate の BTC の指数に 1/6 ([[Gate]])、Hyperliquid のオラクルの現物に重み 1・マーク価格の外部の先物の中央値に重み 1 ([[Hyperliquid]]、[[オラクルの比較]])。**MEXC 自身の先物の指数も 562 銘柄が MEXC の現物を含み、8 銘柄 (TWO・HODL・RT など出たばかりのものと、一部の株) は MEXC の現物か先物だけ** を元にしている (`indexOrigin`)。薄い銘柄ほど MEXC の値段の重みが大きくなりうる (推測)。
- **API の先物の手数料 (maker 0.06% / taker 0.08%) は画面の料率と別。** `contract/detail` の欄の 0% などを当てにしない。現物も「0 手数料」は API に効かない。
- **先物の API の注文は止まることがある** (3 年 8 か月止まった前例)。イノベーション区分の銘柄は API で注文できず、`apiAllowed` を毎回読む。
- **WebSocket の 1 接続は 30 購読まで。** 銘柄が多いと接続の本数が要る。先物の銘柄一覧は 5 秒に 1 回しか読めない。
- **funding の上限が ±3% と広く、間隔も銘柄ごとに途中で変わる。** `collectCycle` と `maxFundingRate` を毎回読む。
- **現物は ST の印から最短 3 日、先物は告知から 2〜3 日で廃止。** 現物の `st` を読み、告知の一覧を毎日見る。
- **規約上、「手動でない」とみなされた取引で口座を止められた前例がある** (White Whale の件、のちに撤回)。予告なしの凍結の条項も広い。置く資金は必要な分だけにし、API キーに出金の権限を付けない。
- 現物の `ticker/24hr` の `priceChangePercent` は % ではなく比率 (BTC の −0.0121 は −1.21%)。

## 出典

すべて 2026-12-16 に確認。

- 公開 API (実測、`scripts/mexc_spec.py`): https://api.mexc.com/api/v3/exchangeInfo 、 https://api.mexc.com/api/v3/ticker/24hr 、 https://api.mexc.com/api/v3/defaultSymbols 、 https://contract.mexc.com/api/v1/contract/detail 、 https://contract.mexc.com/api/v1/contract/ticker 、 https://contract.mexc.com/api/v1/contract/funding_rate 、 https://contract.mexc.com/api/v1/contract/funding_rate/history?symbol=BTC_USDT&page_num=1&page_size=100 、 比較 https://data-api.binance.vision/api/v3/ticker/bookTicker
- 現物の API 文書 (レート制限・重み・WebSocket): https://mexcdevelop.github.io/apidocs/spot_v3_en/
- 先物の API 文書 (レート制限・旧い「Under maintenance」の表示): https://mexcdevelop.github.io/apidocs/contract_v1_en/ 、 更新履歴 (2026-03-31 の再開、2026-01-19 のドメイン変更) https://www.mexc.com/api-docs/futures/update-log 、 KYC の要件 https://www.mexc.com/api-docs/futures/integration-guide
- API の先物の手数料 (2026-03-31 の再開・05-01・06-01 の変更): https://www.mexc.com/fi-FI/announcements/api-updates/beginner-s-guide-41
- 手数料: https://www.mexc.com/info/fee (数字は空) 、 https://www.mexc.com/zero-fee 、 https://www.mexc.com/learn/article/17827791510370 (MEXC の解説記事) 、 https://www.mexc.com/announcements/trading-updates/40 (BTCUSDT の 2026-06-17 の変更) 、 地域の料率 https://www.mexc.com/support/articles/17827791528661 、 報道 https://www.fxstreet.com/cryptocurrencies/news/do-lower-futures-fees-really-matter-for-crypto-traders-202611240950
- イノベーション区分: https://www.mexc.com/announcements/article/introducing-futures-innovation-zone-17827791534000
- funding: https://www.mexc.com/support/articles/13322295212313 、 間隔の変更の告知の例 https://www.mexc.com/support/articles/17827791525008 、 https://www.mexc.com/tr-CT/support/articles/17827791524501
- 清算: https://www.mexc.com/support/articles/360044646391 、 ADL https://www.mexc.com/support/articles/360042504091 (検索の抜粋で確認)
- 上場廃止: https://www.mexc.com/announcements/delistings 、 ST の規則 https://www.mexc.com/support/articles/4407134392857
- 利用規約: https://www.mexc.com/terms
- 金融庁の一覧: https://www.fsa.go.jp/ordinary/chuui/angoushisan_mutouroku.html 、 アプリの件 (報道) https://www.theblock.co/post/339501/japan-apple-google-block-crypto-apps
- FinCEN: FAQ https://www.fincen.gov/sites/default/files/100/FinCEN-MEXC-FAQs.pdf 、 命令 (Federal Register 2026-11-10、91 FR 72420) https://www.federalregister.gov/documents/2026/11/10/2026-22962/imposition-of-special-measure-prohibiting-the-transmittal-of-funds-involving-mexc-global (このページは自動の取得を締め出していて開けず、公開前の版 https://public-inspection.federalregister.gov/2026-22962.pdf で本文を読んだ) 、 報道 https://bankingjournal.aba.com/2026/11/fincen-severs-mexc-crypto-exchange-from-u-s-financial-system/
- セーシェル FSA: https://fsaseychelles.sc/news/press-releases/fsa-takes-enforcement-action-against-mx-global-ltd-for-unlicensed-virtual-asset-services-operations
- VARA: https://www.vara.ae/en/regulations/regulatory-notices/vara-notice-of-fines-mx-global-ltd-mexc/
- 香港 SFC (報道): https://www.coindesk.com/policy/2024/03/15/hong-kong-regulator-says-crypto-exchange-mexc-has-been-operating-without-a-license/ 、 オランダ (報道) https://crypto.news/mexc-mica-authorization-netherlands-restricted/ (どちらも検索の抜粋で確認)
- 凍結の件 (報道): https://decrypt.co/347043/mexc-exec-promises-changes-after-blowup-frozen-crypto-millions 、 https://cryptonews.com/news/mexc-asks-crypto-trader-to-fly-to-malaysia-to-unfreeze-3-1m-in-suspicious-move/ (310 万ドルとマレーシアの件、検索の抜粋で確認)。前に載せていた Cointelegraph の記事 (crypto-trader-launches-2m-campaign-after-mexc-freezes-3m-report) は 2026-12-16 に 404 で開けない
- PoR (MEXC のプレスリリース): https://bitcoinist.com/mexcs-september-2026-proof-of-reserves-reaffirms-full-backing-of-user-assets-btc-reserve-ratio-increases-to-297/ (検索の抜粋で確認)

## 検証

検証日: 2026-12-16。書いた担当とは別の担当が、出典の URL を開き直し、公開 API を取り直して照合した (`scripts/mexc_spec.py` を 03:22 UTC に再実行し、区分・リスクの段・指数の元・ETH の funding などは別に数えた)。mexc.com・各当局のページは要約ツール経由で読んでおり、原文を一字ずつ照合してはいない (FinCEN の FAQ と Federal Register の公開前の版は PDF の本文を直接確認)。

- 照合した件数: 約 80 (公開 API の数字 約 50、出典の記述 約 30)。
- 合っていたもの: 銘柄の数・新規の数・建て通貨・手数料の欄と区分の内訳・刻みの表・先物の表とリスクの段・funding の間隔と上限と BTC の実績・ETH の直近 100 回・指数の元 (MEXC の現物 562、MEXC だけ 8)・`apiAllowed` の 12 銘柄・ticker にあって detail に無い 9 銘柄。FinCEN の命令 2026-11-06、当初の発効 2026-12-10、2026-12-08 に 30 日延ばして 2027-01-09 (FAQ)、Federal Register 2026-11-10。セーシェル FSA 2026-05-26 (MX Global Ltd、2025-01-01 から無許可、資金の回収は助けられない)。VARA 2026-06-22 (2022〜2026-04、KYC の不備、金額の記載なし)。先物 API の 2022-07-25 停止と 2026-03-31 再開、2026-01-19 のドメイン変更 (更新履歴)。API の先物の手数料の 3 段階。イノベーション区分の告知 (0.04% / 0.10%、API 不可)。0 手数料のページの規約。利用規約 (2026-12-09 版、MEXC (Comoros) Ltd、対象外の国、日本は無し)。金融庁の一覧。The Block のアプリの件。Decrypt の謝罪 (2025-10-31)。
- 直したもの: FinCEN の金額 (160 億ドル → 命令の本文の 167 億ドル)。API の先物の手数料の告知の日付と「優先」の一文がどの告知にあるか。凍結の額の出典 (310 万と 300 万の違い)、マレーシアの件の出典、開けなくなった Cointelegraph の URL。金融庁の警告が 2 回 (令和 5 年 3 月・令和 6 年 11 月) あること。App Store の件の日付と確度。1,000 倍の銘柄名、同名の別トークンの残り 1 つ (ARK)。
- 取り直しで小さく動いたもの (一瞬の値なので本文は 03:12〜03:18 UTC の値のまま): 出来高 10 万ドル未満 956 → 955、気配の幅の中央値 56 → 54.5 bp、100 bp 超 379 → 391、いちばん低い funding −0.99% → −0.93%、マイナスの割合 20% → 19%。
- 残った未確認: 2025-04 の別の利用者の 200 万 USDT の凍結、PoR の原本、MX の割引の実態、清算手数料の欄の意味、`marketOrderPriceLimitRate2` と `maxNumOrders` の意味、現物の値段の幅の基準、保険基金の残高、香港 SFC とオランダの件 (報道の抜粋のみ)、日本の新規登録の扱い。
- ほかのページとの食い違い: 見つからなかった ([[Binance]]・[[Gate]]・[[Hyperliquid]]・[[オラクルの比較]]・[[国の違い]] の MEXC の記述と合っている)。
