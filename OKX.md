# OKX

確認日: 2026-12-10 (数字はこの日に公式ページか公開 API で確かめたもの。確かめられなかったものは「未確認」と書いてある)

## ひとことで

- 海外の大手の中央集権型の取引所 (CEX)。**板方式**で、約定は取引所の中。現物と無期限先物 (SWAP) を同じ API (`https://www.okx.com/api/v5/`) で扱う。
- 公開の価格データは鍵なしで読める。制限は **エンドポイントごと** (足は 2 秒あたり 40 回、IP ごと)。
- 無期限先物の funding は既定で **8 時間ごと**。上限・下限に張り付くと、間隔が自動で 4 → 2 → 1 時間に縮む。
- 先物の数量は **枚数 (契約数)**。BTC-USDT-SWAP は 1 枚 = 0.01 BTC。現物と単位が違う。
- 一般ユーザーの手数料の料率は、公式の料率表が読み込めず **未確認**。
- 2020-10-16〜11-26 ごろ、鍵を持つ人が当局の捜査に協力中という理由で **出金が約 6 週間止まった** (当時の名前は OKEx)。

## 仕組み

- 板方式の CEX。資産は取引所が預かる。
- 現物 (`instType=SPOT`)、無期限先物 (`SWAP`)、期限付き先物 (`FUTURES`)、オプションを 1 つの API で扱う。銘柄名は現物 `BTC-USDT`、無期限 `BTC-USDT-SWAP`。
- 先物の注文数量は枚数。建玉の金額 = 枚数 × 1 枚の大きさ (`ctVal`) × マーク価格 (公式 API 文書)。

## 手数料

- 一般ユーザー (Lv1) とVIP があり、30 日の取引高と資産の残高で段が決まる (公式の Fee Details)。
- **料率の数字は未確認。** 料率表のページ (https://www.okx.com/fees) は画面で描く作りで、中身を読み取れなかった。公式 FAQ の計算例に maker 0.08% / taker 0.1% が出てくるが、例示であり Lv1 の料率かどうかは確かめていない。実際の料率は自分の口座で確かめる (鍵の要る API `GET /api/v5/account/trade-fee` でも読める)。

## 最小注文単位と刻み

公開 API `GET /api/v5/public/instruments` の実値 (2026-12-10)。

| | 価格の刻み (tickSz) | 数量の刻み (lotSz) | 最小数量 (minSz) | その他 |
|---|---|---|---|---|
| 現物 BTC-USDT | 0.1 USDT | 0.00000001 BTC | 0.00001 BTC | 成行の最大金額 1,000,000 USDT、指値の最大金額 20,000,000 USDT |
| 現物 ETH-USDT | 0.01 USDT | 0.000001 ETH | 0.0001 ETH | 同上 |
| 無期限 BTC-USDT-SWAP | 0.1 USDT | 0.01 枚 | 0.01 枚 (= 0.0001 BTC) | 1 枚 = 0.01 BTC、最大 100 倍、成行の最大 35,000 枚 |
| 無期限 ETH-USDT-SWAP | 0.01 USDT | 0.01 枚 | 0.01 枚 (= 0.001 ETH) | 1 枚 = 0.1 ETH、最大 100 倍、成行の最大 90,000 枚 |

- 指値の価格には範囲がある (`maxPxLmtPct` 0.01 など)。範囲の正確な決め方は **未確認**。
- 銘柄ごとに違い、変わることがある。**コードに固定で書かず、instruments から読む。**

## API のレート制限

公式 API 文書 (https://www.okx.com/docs-v5/en/) の各エンドポイントの欄 (2026-12-10)。

| エンドポイント | 上限 | 数え方 |
|---|---|---|
| `GET /api/v5/market/candles` (足、1 回最大 300 本) | 2 秒あたり 40 回 | IP |
| `GET /api/v5/market/history-candles` (古い足) | 2 秒あたり 20 回 | IP |
| `GET /api/v5/market/ticker` | 2 秒あたり 20 回 | IP |
| `GET /api/v5/public/instruments` | 2 秒あたり 20 回 | IP + 種類 |
| `GET /api/v5/public/funding-rate` / `funding-rate-history` (1 回最大 100 回分) | 2 秒あたり 10 回 | IP + 銘柄 |
| `POST /api/v5/trade/order` (発注) | 2 秒あたり 60 回 | ユーザー + 銘柄 |
| `POST /api/v5/trade/batch-orders` (まとめて発注) | 2 秒あたり 300 注文 | ユーザー + 銘柄 |

- 公開 API は IP ごと、鍵の要る API はユーザー (サブアカウントは別のユーザー) ごとに数える。
- 制限で弾かれるとエラーコード **50011**。HTTP の状態コード (429 か) は文書の概要に書かれておらず **未確認**。
- サブアカウントごとに、発注と変更を合わせて 2 秒あたり 1,000 回の上限が別にある (エラーコード 50061)。
- WebSocket: 接続は IP ごとに 1 秒 3 回まで。1 接続の subscribe / unsubscribe / login は 1 時間 480 回まで。**30 秒データが流れないと切れる** ので、30 秒未満の間隔で文字列 `ping` を送り `pong` を受ける。

## funding (無期限先物)

- 計算: `Funding rate = clamp[(平均プレミアム指数 + clamp(金利 − 平均プレミアム指数, −0.05%, +0.05%)) / (8 / N), 上限, 下限]`。金利は 0.01% に固定。N は間隔の時間数 (1 / 2 / 4 / 8)。
- プレミアム指数 = `[max(0, インパクト買値 − 指数価格) − max(0, 指数価格 − インパクト売値)] / 指数価格`。
- 既定の間隔は 8 時間 (00:00 / 08:00 / 16:00 UTC)。**率が上限か下限に届くと間隔が 8 → 4 → 2 → 1 時間に縮み**、±0.20% の中に 12 時間とどまると戻る (公式ヘルプ)。間隔は決め打ちせず、API の `fundingTime` / `nextFundingTime` で読む。
- 上限と下限 (`/api/v5/public/funding-rate` の実値): BTC-USDT-SWAP は **±0.375%**、ETH-USDT-SWAP は ±0.75%。
- 直近の実績 (BTC-USDT-SWAP、`funding-rate-history` の `realizedRate`、278 回、2026-09-08〜12-10): 平均 +0.0045% / 8 時間 (年率 +4.9%)、最大 +0.0100%、最小 −0.0107%、マイナスは 15.5%。公開の履歴は約 3 か月分しかたどれなかった。スクリプト `scripts/pages2.py`。期間の後半は BTC が大きく下げた時期 (12-10 時点で約 5 万ドル)。

## 清算 (無期限先物)

- 公式ヘルプ (System liquidation mechanism、Tiered maintenance margin ratio rules) による。
- きっかけ: **マーク価格** が強制清算の価格に届き、**維持証拠金率が 100% 以下** (口座の資産 ≤ 必要な維持証拠金 + 清算手数料) になったとき。
- 流れ: 追加の証拠金が要る新しい注文を取り消し・拒否 → 一部の清算 → 全部の清算。維持証拠金率は建玉が大きいほど上がる (段ごと)。一部の清算の段の表は **未確認**。
- 清算されると、自分の手数料の段の taker 手数料と、別に「清算の手数料 (clearance fee)」が引かれ、どちらも保険基金 (security fund) に入る。保険基金で損を埋めるかは OKX の裁量で、保証はしないと書いてある。
- 保険基金で足りないときの自動デレバレッジ (ADL) の説明ページはあるが、中身は読んでいない (**未確認**)。

## 既知の障害・事故

- **2020-10-16〜11-26 ごろ: 出金の全面停止 (当時 OKEx)。** 「秘密鍵を持つ一人が公安当局の捜査に協力していて連絡が取れない」として出金を止めた。創業者が拘束されたとの報道もあった。売買は続いた。報道では 11-26 に再開し、補償の施策を出した (報道による。公式の告知原文は読んでいない)。
- このほかの大きな障害 (売買の停止など) は、今回は調べきれていない (**未確認**)。公式の状態ページは https://www.okx.com/status 。

## bot で使うときの注意

- **先物は枚数で発注する。** BTC-USDT-SWAP の 1 枚は 0.01 BTC。現物の数量と取り違えると 100 倍ずれる。`ctVal` を instruments から読む。
- **レート制限はエンドポイントごとにばらばら。** funding は 2 秒 10 回、足は 2 秒 40 回。まとめて取るときは間を空ける。エラーコード 50011 が来たら待つ。
- **funding の間隔は変わる。** 荒れると 1 時間ごとになる。8 時間決め打ちで年率に直さない。
- **WebSocket は 30 秒で切れる。** 自分から ping を送る作りにする。
- **足の時刻に注意。** 公式文書では、日足 (`1D`) などは **UTC+8 (香港時間)** の区切り。UTC の区切りが欲しければ `1Dutc` を使う。
- **出金が止まることがある。** 2020 年に 6 週間止まった。置く資金は必要な分だけ。
- 日本の居住者が使えるか (OKX の日本法人 OKJ とは別物) など、規制の扱いはここでは調べていない (**未確認**)。

## 出典

すべて 2026-12-10 に確認。

- 刻み・最小数量 (公開 API): https://www.okx.com/api/v5/public/instruments?instType=SPOT&instId=BTC-USDT 、 https://www.okx.com/api/v5/public/instruments?instType=SWAP&instId=BTC-USDT-SWAP (ETH も同じ形)
- API 文書 (レート制限、50011、WebSocket、足の区切り、枚数の計算): https://www.okx.com/docs-v5/en/
- funding の説明: https://www.okx.com/help/iv-introduction-to-perpetual-swap-funding-fee
- funding の上限と現在値 (公開 API): https://www.okx.com/api/v5/public/funding-rate?instId=BTC-USDT-SWAP
- funding の実績 (公開 API): https://www.okx.com/api/v5/public/funding-rate-history?instId=BTC-USDT-SWAP&limit=100
- 手数料の段の説明: https://www.okx.com/help/fee-details 、 料率表: https://www.okx.com/fees (中身は読めず)、計算例: https://www.okx.com/help/trading-fee-rules-faq
- 清算: https://www.okx.com/help/vi-system-liquidation-mechanism 、 https://www.okx.com/help/v-tiered-maintenance-margin-ratio-rules
- ADL (未読): https://www.okx.com/help/iv-introduction-to-auto-deleveraging-adl
- 2020 年の出金停止 (報道): https://www.coindesk.com/markets/2020/10/16/okex-suspends-withdrawals-says-key-holder-not-available-due-to-cooperation-with-investigation/ 、 https://www.theblock.co/news/markets/2020-11-06-okex-hires-external-legal-counsel-withdrawal-issues-83844 、 再開: https://bravenewcoin.com/insights/okex-withdrawal-suspension

## 検証

2026-12-10 (別の担当が数字・日付・事故の記述を出典と公開 API で照合。問題なし)
