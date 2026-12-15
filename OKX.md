# OKX

確認日: 2026-12-10、追記 2026-12-15 (数字は公式ページか公開 API で確かめたもの。確かめられなかったものは「未確認」と書いてある。「2026-12-15 追記」と書いた箇所は 12-15 に確かめた分で、実測は 2026-12-14 22:17 UTC。追記分は末尾の「検証」の対象にまだ入っていない)

## ひとことで

- 海外の大手の中央集権型の取引所 (CEX)。**板方式**で、約定は取引所の中。現物と無期限先物 (SWAP) を同じ API (`https://www.okx.com/api/v5/`) で扱う。
- 公開の価格データは鍵なしで読める。制限は **エンドポイントごと** (足は 2 秒あたり 40 回、IP ごと)。
- 無期限先物の funding は既定で **8 時間ごと**。上限・下限に張り付くと、間隔が自動で 4 → 2 → 1 時間に縮む。
- 先物の数量は **枚数 (契約数)**。BTC-USDT-SWAP は 1 枚 = 0.01 BTC。現物と単位が違う。
- 一般ユーザーの手数料の料率は、公式の料率表が読み込めず **未確認**。
- 2020-10-16〜11-26 ごろ、鍵を持つ人が当局の捜査に協力中という理由で **出金が約 6 週間止まった** (当時の名前は OKEx)。
- 先物の上場廃止は **告知から 4 日ほど** で、建玉は廃止前 1 時間の指数の平均で強制的に決済される。告知は鍵なしの API で読める。

## 仕組み

- 板方式の CEX。資産は取引所が預かる。
- 現物 (`instType=SPOT`)、無期限先物 (`SWAP`)、期限付き先物 (`FUTURES`)、オプションを 1 つの API で扱う。銘柄名は現物 `BTC-USDT`、無期限 `BTC-USDT-SWAP`。
- 先物の注文数量は枚数。建玉の金額 = 枚数 × 1 枚の大きさ (`ctVal`) × マーク価格 (公式 API 文書)。
- 銘柄の数 (公開 API `instruments`、2026-12-14 22:17 UTC。2026-12-15 追記): 無期限 (`SWAP`) **567** (USDT 建て 552、コイン建て 15。うち上場前の先物 `pre_market` が 3)、現物 **1,249** (建て通貨は USDT 493・USDC 312・EUR 271・TRY 135 など)。すべて `state` は `live`。
- 練習用の環境 (デモ取引) があり、同じ API に `x-simulated-trading: 1` のヘッダを付けて使う (公式 API 文書)。WebSocket は公開・鍵つき・business の 3 つの入口に分かれている。
- マーク価格と指数の作り方 (BTC の指数は 5 取引所の加重平均) は [[オラクルの比較]]。

## 手数料

- 一般ユーザー (Lv1) とVIP があり、30 日の取引高と資産の残高で段が決まる (公式の Fee Details)。
- **料率の数字は未確認。** 料率表のページ (https://www.okx.com/fees) は画面で描く作りで、中身を読み取れなかった。公式 FAQ の計算例に maker 0.08% / taker 0.1% が出てくるが、例示であり Lv1 の料率かどうかは確かめていない。実際の料率は自分の口座で確かめる (鍵の要る API `GET /api/v5/account/trade-fee` でも読める)。
- 2026-12-15 追記: 12-15 も料率表のページからは数字を読めなかった (**未確認のまま**)。ほかの場の料率は [[手数料の比較]]。

## 最小注文単位と刻み

公開 API `GET /api/v5/public/instruments` の実値 (2026-12-10)。

| | 価格の刻み (tickSz) | 数量の刻み (lotSz) | 最小数量 (minSz) | その他 |
|---|---|---|---|---|
| 現物 BTC-USDT | 0.1 USDT | 0.00000001 BTC | 0.00001 BTC | 成行の最大金額 1,000,000 USDT、指値の最大金額 20,000,000 USDT |
| 現物 ETH-USDT | 0.01 USDT | 0.000001 ETH | 0.0001 ETH | 同上 |
| 無期限 BTC-USDT-SWAP | 0.1 USDT | 0.01 枚 | 0.01 枚 (= 0.0001 BTC) | 1 枚 = 0.01 BTC、最大 100 倍、成行の最大 35,000 枚 |
| 無期限 ETH-USDT-SWAP | 0.01 USDT | 0.01 枚 | 0.01 枚 (= 0.001 ETH) | 1 枚 = 0.1 ETH、最大 100 倍、成行の最大 90,000 枚 |

- 指値の価格には範囲がある (`maxPxLmtPct` 0.01 など)。範囲の正確な決め方は **未確認**。
- 2026-12-15 追記: **いま通る値段の上限と下限は公開 API で読める** (`GET /api/v5/public/price-limit?instId=…`)。12-14 22:17 UTC の BTC-USDT-SWAP は、買いの上限 46,515.2・売りの下限 46,052 で、同じ時刻のマーク価格 46,282.8 の **+0.50% / −0.50%**。instruments の `floatPxLmtPct` (0.005) と同じ幅だった。ほかに `initPxLmtPct` 0.02・`maxPxLmtPct` 0.01 の欄がある (3 つの使い分けは **未確認**。説明のヘルプ記事は開けなかった)。
- 2026-12-15 追記: BTC-USDT-SWAP は 1 注文の最大が指値 1 億枚・金額 2,000 万 USDT、`posLmtAmt` 250,000・`posLmtPct` 30 という欄もある (建玉の上限に関する欄と思われるが、意味は **未確認**)。上場のときは `openType` が `call_auction` (板寄せで始める)。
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
- 2026-12-15 追記 (同じ文書): サブアカウントの上限 (2 秒 1,000 回) は、**VIP5 以上なら約定の割合で 2 秒 1,000〜10,000 回まで上がる** (約定しない注文ばかり出すと低い段のまま)。WebSocket は、同じチャンネルにつなげる接続がサブアカウントごとに **30 本まで**、1 回の subscribe に入れるチャンネルの合計は 64 KB まで。制限で弾かれたときの HTTP の状態コードは 12-15 も文書の概要に見当たらず **未確認のまま**。
- WebSocket: 接続は IP ごとに 1 秒 3 回まで。1 接続の subscribe / unsubscribe / login は 1 時間 480 回まで。**30 秒データが流れないと切れる** ので、30 秒未満の間隔で文字列 `ping` を送り `pong` を受ける。

## funding (無期限先物)

- 計算: `Funding rate = clamp[(平均プレミアム指数 + clamp(金利 − 平均プレミアム指数, −0.05%, +0.05%)) / (8 / N), 上限, 下限]`。金利は 0.01% に固定。N は間隔の時間数 (1 / 2 / 4 / 8)。
- プレミアム指数 = `[max(0, インパクト買値 − 指数価格) − max(0, 指数価格 − インパクト売値)] / 指数価格`。
- 既定の間隔は 8 時間 (00:00 / 08:00 / 16:00 UTC)。**率が上限か下限に届くと間隔が 8 → 4 → 2 → 1 時間に縮み**、±0.20% の中に 12 時間とどまると戻る (公式ヘルプ)。間隔は決め打ちせず、API の `fundingTime` / `nextFundingTime` で読む。
- 上限と下限 (`/api/v5/public/funding-rate` の実値): BTC-USDT-SWAP は **±0.375%**、ETH-USDT-SWAP は ±0.75%。
- 直近の実績 (BTC-USDT-SWAP、`funding-rate-history` の `realizedRate`、278 回、2026-09-08〜12-10): 平均 +0.0045% / 8 時間 (年率 +4.9%)、最大 +0.0100%、最小 −0.0107%、マイナスは 15.5%。公開の履歴は約 3 か月分しかたどれなかった。スクリプト `scripts/pages2.py`。期間の後半は BTC が大きく下げた時期 (12-10 時点で約 5 万ドル)。
- 2026-12-15 追記: **間隔と上限の全体** (`/api/v5/public/funding-rate?instId=ANY`、2026-12-14 22:17 UTC)。返った 838 件のうち、次の授受までの間隔は **8 時間 502・4 時間 333・2 時間 2・1 時間 1**。上限・下限は **±1% が 811**、±0.75% が 23、±0.375% が 3、±1.5% が 1。BTC の ±0.375% はいちばん狭い組。件数が instruments の SWAP (567) より多い理由は **未確認**。
- 2026-12-15 追記: 同じ API は、いまの率 (`fundingRate`)、直前に確定した率 (`settFundingRate`)、いまのプレミアム (`premium`)、金利 (`interestRate` 0.0001)、インパクト気配を測る金額 (`impactValue`、BTC は 20,000) も返す。12-14 22:17 UTC の BTC-USDT-SWAP は 率 +0.0050%、プレミアム −0.051%。ほかの場との比較は [[fundingの比較]]。

## 清算 (無期限先物)

- 公式ヘルプ (System liquidation mechanism、Tiered maintenance margin ratio rules) による。
- きっかけ: **マーク価格** が強制清算の価格に届き、**維持証拠金率が 100% 以下** (口座の資産 ≤ 必要な維持証拠金 + 清算手数料) になったとき。
- 流れ: 追加の証拠金が要る新しい注文を取り消し・拒否 → 一部の清算 → 全部の清算。維持証拠金率は建玉が大きいほど上がる (段ごと)。一部の清算の段の表は **未確認**。
- 清算されると、自分の手数料の段の taker 手数料と、別に「清算の手数料 (clearance fee)」が引かれ、どちらも保険基金 (security fund) に入る。保険基金で損を埋めるかは OKX の裁量で、保証はしないと書いてある。
- 保険基金で足りないときの自動デレバレッジ (ADL) の説明ページはあるが、中身は読んでいない (**未確認**)。
- 2026-12-15 追記: **ADL の説明を読んだ** (公式ヘルプ、2026-08-11 更新)。
  - 始まる条件: 保険基金 (security fund) の額が、決めてある閾値を大きく下回ったとき。**閾値の数字は公表されていない**。上場前の先物だけは、たまった清算の注文の量と時間で決まる。
  - 相手の選び方: 「レバレッジつきの損益率」の高い順。儲かっている建玉は 含み損益率 ÷ 口座の維持証拠金率、損している建玉は 含み損益率 × 口座の維持証拠金率。
  - 値段: ふつうは **その時のマーク価格**。保険基金がほぼ尽きたときは破産価格になることがある。減らされた側に売買手数料はかからない。
  - 終わる条件: 保険基金が閾値 + 余裕の幅まで戻ったとき。
- 2026-12-15 追記: **維持証拠金の段** (公開 API `GET /api/v5/public/position-tiers`、BTC-USDT-SWAP・クロス、2026-12-14 22:17 UTC)。1 枚 = 0.01 BTC。

| 段 | 建玉 (枚) | 維持証拠金率 | 当初証拠金率 | 最大レバレッジ |
|---|---|---|---|---|
| 1 | 〜1,000 (10 BTC) | 0.4% | 1.0% | 100 倍 |
| 2 | 〜5,000 | 0.5% | 1.5% | 66.66 倍 |
| 3 | 〜20,000 | 0.75% | 2.0% | 50 倍 |
| 4 | 〜40,000 | 1.25% | 2.5% | 40 倍 |
| 5 | 〜60,000 | 1.75% | 3.0% | 33.33 倍 |
| 6 | 〜80,000 | 2.25% | 3.5% | 28.57 倍 |

  その先も、少なくとも 12 段目 (20 万枚) までは 2 万枚ごとに維持証拠金率が 0.5 ポイントずつ上がる。銘柄ごとに違うので API から読む。
- 2026-12-15 追記: **保険基金の残高も公開 API で読める** (`GET /api/v5/public/insurance-fund?instType=SWAP&instFamily=BTC-USDT`)。BTC-USDT の基金は 2026-12-14 00:00 UTC の記録で **約 1.136 億 USDT**。12-03〜12-14 は毎日「清算の残りの繰り入れ」(`liquidation_balance_deposit`) で増えていて (1 日 9 万〜275 万 USDT)、減ったのは 12-03 の 2,500 USDT の組み替え (`rebalance`) だけだった。同じ応答の `total` は約 23.98 億 (全体の合計と思われる。単位と範囲は **未確認**)。

## 上場廃止と告知 (2026-12-15 追記)

公開 API と公式の告知による (2026-12-15 に確認)。

- **告知は鍵なしの API で読める。** `GET /api/v5/support/announcements?annType=announcements-delistings` (種類の一覧は `/api/v5/support/announcement-types`。新規上場は `announcements-new-listings`、入出金の停止は `announcements-deposit-withdrawal-suspension-resumption`)。題・URL・公開時刻 (`pTime`) が返る。
- **先物の廃止の例 (PNUTUSDT の無期限)**: 告知 2026-12-10 07:46 UTC (本文の日付は 12-09) → **廃止 12-14 08:00 UTC (約 4 日後)**。理由はトークンの別チェーンへの移行。
  - 建玉は **廃止前 1 時間の OKX の指数の算術平均** で決済される。指数に異常や操作があれば決済の値を調整することがある、とある。
  - 廃止の時点で売買は止まり、未約定の注文はすべて取り消される。その時点の率で funding も受け払いする。
  - 廃止後 30 分は、建玉の金額が 10,000 USDT を超えていた口座は資金を取引口座から出せない。
  - 廃止の前に値が大きくずれたら、指値の値段の範囲を変えることがある、とある。
- **現物の廃止の例 (ZKJ・NAVX・SD・RVN)**: 告知 2026-12-02 → 同じ日の 08:00 UTC に入金停止 → 12-11 (USDC・EUR 建て) と 12-14 (USDT 建て) の 08:00〜09:00 UTC に売買停止 (**告知から 9〜12 日後**) → 出金は 2027-03-02 08:00 UTC まで。残った注文は自動で取り消されるが、1〜3 営業日かかることがある。理由は「上場の基準を満たさなくなった」で、基準の数字は書いていない。
- 頻度: 2026-09-10〜12-10 の 3 か月に、廃止の欄の告知は 14 件 (先物 6、現物 6、延期 1、買い取りの案内 1)。2026 年は 12-10 までに 34 件 (トークンの移行の案内を含む)。延期されることもある (ONEUSDT の無期限、2026-09-18)。
- 予定されたメンテナンスは `GET /api/v5/system/status` で読める。12-14 22:17 UTC は空 (予定なし) だった。

## 既知の障害・事故

- **2020-10-16〜11-26 ごろ: 出金の全面停止 (当時 OKEx)。** 「秘密鍵を持つ一人が公安当局の捜査に協力していて連絡が取れない」として出金を止めた。創業者が拘束されたとの報道もあった。売買は続いた。報道では 11-26 に再開し、補償の施策を出した (報道による。公式の告知原文は読んでいない)。
- **2025-02: 米国の司法省との和解 (2026-12-15 追記)。** OKX を運営するセーシェルの法人が、無登録で送金業を営んだ罪 1 件を認め、**合計 5.04 億ドル超** (没収 4.203 億ドル + 罰金 8,440 万ドル) を払うことになった。米国の利用者を受け入れていたことが理由で、資金の流出や売買の停止ではない。司法省 (ニューヨーク南部地区の検事局) の発表は自動の取得では本文を開けず、検索に出た発表の抜粋と 2025-02-25 付の報道による。認めた日付は **未確認** (報道は 02-24 とする)。
- このほかの大きな障害 (売買の停止など) は、今回は調べきれていない (**未確認**)。公式の状態ページは https://www.okx.com/status 。

## bot で使うときの注意

- **先物は枚数で発注する。** BTC-USDT-SWAP の 1 枚は 0.01 BTC。現物の数量と取り違えると 100 倍ずれる。`ctVal` を instruments から読む。
- **レート制限はエンドポイントごとにばらばら。** funding は 2 秒 10 回、足は 2 秒 40 回。まとめて取るときは間を空ける。エラーコード 50011 が来たら待つ。
- **funding の間隔は変わる。** 荒れると 1 時間ごとになる。8 時間決め打ちで年率に直さない。
- **WebSocket は 30 秒で切れる。** 自分から ping を送る作りにする。
- **足の時刻に注意。** 公式文書では、日足 (`1D`) などは **UTC+8 (香港時間)** の区切り。UTC の区切りが欲しければ `1Dutc` を使う。
- **出金が止まることがある。** 2020 年に 6 週間止まった。置く資金は必要な分だけ。
- **通る値段の幅が狭い** (2026-12-15 追記)。BTC の無期限は実測でマーク価格の ±0.5%。離れた値段に置く指値や、急変のときの成行に近い指値は弾かれる。`price-limit` を読んでから値段を決める。
- **建玉が大きいと維持証拠金率が上がる** (2026-12-15 追記)。BTC は 10 BTC を超えると 0.4% → 0.5%。清算の値段を自分で計算するなら `position-tiers` を使う。
- **儲かっている側でも ADL で建玉を減らされうる** (2026-12-15 追記)。始まる閾値は非公表。両建てやヘッジの片側だけが消える場合を考えておく。
- **上場廃止は告知から 4 日ほどで来る (先物)** (2026-12-15 追記)。建玉は指数の 1 時間平均で強制的に決済される。告知の API を定期的に読み、持っている銘柄が出たら早めに閉じる。instruments から銘柄が消えたときに落ちない作りにする。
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
- 2026-12-15 に確認 (追記分):
  - 銘柄の数・値段の範囲の欄 (公開 API): https://www.okx.com/api/v5/public/instruments?instType=SWAP 、 https://www.okx.com/api/v5/public/instruments?instType=SPOT
  - 通る値段の上限と下限 (公開 API): https://www.okx.com/api/v5/public/price-limit?instId=BTC-USDT-SWAP 、 マーク価格: https://www.okx.com/api/v5/public/mark-price?instType=SWAP&instId=BTC-USDT-SWAP
  - funding の間隔と上限の全体 (公開 API): https://www.okx.com/api/v5/public/funding-rate?instId=ANY
  - 維持証拠金の段 (公開 API): https://www.okx.com/api/v5/public/position-tiers?instType=SWAP&tdMode=cross&instFamily=BTC-USDT
  - 保険基金 (公開 API): https://www.okx.com/api/v5/public/insurance-fund?instType=SWAP&instFamily=BTC-USDT
  - ADL: https://www.okx.com/help/iv-introduction-to-auto-deleveraging-adl
  - 告知の API: https://www.okx.com/api/v5/support/announcements?annType=announcements-delistings 、 https://www.okx.com/api/v5/support/announcement-types 、 メンテナンス: https://www.okx.com/api/v5/system/status
  - 廃止の告知の例: https://www.okx.com/help/okx-to-delist-perpetual-futures-for-pnutusdt 、 https://www.okx.com/help/okx-to-delist-zkj-navx-sd-and-rvn-spot-trading-pairs
  - レート制限 (約定の割合で上がる段)・WebSocket の上限・デモ取引: https://www.okx.com/docs-v5/en/
  - 司法省との和解: https://www.justice.gov/usao-sdny/pr/okx-pleads-guilty-violating-us-anti-money-laundering-laws-and-agrees-pay-penalties (本文は開けず、検索に出た抜粋)、報道 https://www.claimsjournal.com/news/national/2025/02/25/329137.htm 、 https://www.scmp.com/tech/blockchain/article/3300001/okx-crypto-exchange-operator-enters-us505-million-guilty-plea-us-says
- 2020 年の出金停止 (報道): https://www.coindesk.com/markets/2020/10/16/okex-suspends-withdrawals-says-key-holder-not-available-due-to-cooperation-with-investigation/ 、 https://www.theblock.co/news/markets/2020-11-06-okex-hires-external-legal-counsel-withdrawal-issues-83844 、 再開: https://bravenewcoin.com/insights/okex-withdrawal-suspension

## 検証

2026-12-10 (別の担当が数字・日付・事故の記述を出典と公開 API で照合。問題なし)
