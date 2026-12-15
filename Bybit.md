# Bybit

確認日: 2026-12-10、追記 2026-12-15 (数字は公式ページか公開 API で確かめたもの。確かめられなかったものは「未確認」と書いてある。「2026-12-15 追記」と書いた箇所は 12-15 に確かめた分で、実測は 2026-12-14 22:18 UTC)

## ひとことで

- 海外の大手の中央集権型の取引所 (CEX)。**板方式**で、約定は取引所の中。現物と USDT 建ての無期限先物 (linear) を同じ API (`https://api.bybit.com/v5/`) で扱う。
- 一般ユーザーの手数料は、現物 **maker 0.1% / taker 0.1%**、無期限先物 **maker 0.02% / taker 0.055%** (地域で違うことがある)。
- 公開 API の制限は IP ごとに **5 秒あたり 600 回**。超えると HTTP 403 で、**少なくとも 10 分** 締め出される。
- funding の間隔は銘柄ごとにばらばら (8 時間が約半分、4 時間が約 4 割)。BTCUSDT は 8 時間。
- **2025-02-21 に ETH のコールドウォレットから約 14〜15 億ドル相当が盗まれた** (暗号資産の盗難で過去最大級)。出金は止めず、2 日ほどで不足分を埋めたと発表。
- 無期限先物の上場廃止は **告知からたいてい 2 日後**。告知・保険基金の残高・ADL の条件は鍵なしの API で読める。
- **2025-10-31 から、日本の居住者・日本国籍の人の新規登録を受け付けていない** (Bybit の発表)。

## 仕組み

- 板方式の CEX。資産は取引所が預かる。
- API は v5 で、`category` で種類を分ける: `spot` (現物)、`linear` (USDT / USDC 建ての先物)、`inverse` (コイン建て)、`option`。
- 口座は「統合取引口座 (UTA)」が基本で、現物と先物の証拠金を 1 つの口座で扱う。
- API 文書の冒頭に「2026-11-12 に約定エンジンを AWS 東京に移した」というお知らせがある (文書の表示だけで、ほかでは確かめていない)。
- 銘柄の数 (公開 API `instruments-info`、2026-12-14 22:18 UTC。2026-12-15 追記): linear **946** (無期限 906・期限付き 40。USDT 建て 882・USDC 建て 64)、現物 **494** (USDT 建て 381・USDC 62・EUR 18 など)。すべて `Trading`。12-10 の linear は 956 だったので、5 日で 10 減った。
- マーク価格と指数の作り方は [[オラクルの比較]]。指数の中身は `GET /v5/market/index-price-components?indexName=BTCUSDT` で読め、12-14 22:18 UTC の BTCUSDT は Binance 35.8%・Gate 24.6%・Bybit 22.4%・OKX 14.5%・KuCoin 2.7%・Coinbase 0.1% だった (重みは出来高で動く)。

## 手数料

一般ユーザー (Non-VIP)。公式ヘルプによる。

| | maker | taker |
|---|---|---|
| 現物 (全ペア) | 0.1% | 0.1% |
| 無期限・期限付き先物 | 0.02% | 0.055% |

- VIP の段で下がる。「料率は地域によって違うことがある。本人確認のあと My Fee Rate のページで確かめるように」と公式にある。
- 公式の料率表のページは、今回は読み込みがタイムアウトし、数字は検索で出てきた公式ヘルプの本文で確かめた (原文を直接は開けていない)。
- 2026-12-15 追記: 料率表のページは 12-15 もタイムアウトで開けなかった (上の数字は原文で **未照合のまま**)。
- 2026-12-15 検証: 料率表のページ (Trading-Fee-Structure、最終更新 2026-12-07) を開けた。VIP 0 は現物 taker 0.1% / maker 0.1%、無期限・期限付き先物 (暗号資産と TradFi) taker 0.055% / maker 0.02% で、上の表と同じ。VIP の段は「資産の残高か直近 30 日の取引高の、高い段になる方」で決まる。
- 2026-12-15 追記: 公開 API `GET /v5/market/fee-group-info?productType=contract` は、**銘柄の組ごと** の上の段 (Pro・マーケットメーカー) の料率を返す。たとえば新しい銘柄の組 `Innovation-Zone` (111 銘柄) は Pro 1 で taker 0.025% / maker 0%、Pro 6 で taker 0.015%、マーケットメーカーは maker −0.0002%〜−0.0006% (受け取り)。一般ユーザーの段はこの API には出ない。自分の料率は鍵の要る `GET /v5/account/fee-rate`。ほかの場との比較は [[手数料の比較]]。

## 最小注文単位と刻み

公開 API `GET /v5/market/instruments-info` の実値 (2026-12-10)。

| | 価格の刻み | 数量の刻み | 最小数量 | 最小金額 | その他 |
|---|---|---|---|---|---|
| 現物 BTCUSDT | 0.1 USDT | 0.000001 BTC | 0.000001 BTC | 5 USDT | 1 注文の最大 230 BTC (成行 120 BTC)、最大金額 8,000,000 USDT |
| 現物 ETHUSDT | 0.01 USDT | 0.00001 ETH | 0.00001 ETH | 5 USDT | 最大 5,400 ETH (成行 1,800 ETH)。**2026-12-15 の検証時は最大 2,400 ETH (成行 800 ETH、post-only 12,000 ETH)、最大金額 7,000,000 USDT** |
| 無期限 BTCUSDT | 0.10 USDT | 0.001 BTC | 0.001 BTC | 5 USDT | 最大 150 倍、1 注文の最大 1,500 BTC (成行 150 BTC) |
| 無期限 ETHUSDT | 0.01 USDT | 0.01 ETH | 0.01 ETH | 5 USDT | 最大 150 倍、最大 10,000 ETH (成行 2,000 ETH) |

- 指値の価格には範囲がある (`riskParameters` の `priceLimitRatioX` / `Y`)。正確な使われ方は **未確認**。
- 2026-12-15 追記: **いま通る値段の上限と下限は公開 API で読める** (`GET /v5/market/price-limit?category=linear&symbol=…`)。12-14 22:18 UTC の無期限 BTCUSDT は、買いの上限 46,731.80・売りの下限 45,806.60 で、同じ時刻のマーク価格 46,269.20 の **+1.0% / −1.0%** (`priceLimitRatioX` 0.01 と同じ幅)。現物 BTCUSDT の `X` / `Y` は 0.005 / 0.01。`Y` がいつ使われるかは **未確認**。
- 2026-12-15 追記: **上の表の「1 注文の最大」は 5 日で変わっていた。** 12-14 の現物 BTCUSDT は最大 210 BTC (成行 70 BTC、post-only は 1,050 BTC)。12-10 は 230 BTC (成行 120 BTC) だった。無期限 BTCUSDT は変わらず。
- 銘柄ごとに違い、変わることがある。**コードに固定で書かず、instruments-info から読む。**

## API のレート制限

公式 API 文書 (https://bybit-exchange.github.io/docs/v5/rate-limit) より。

- **IP ごと: 5 秒あたり 600 回** (HTTP)。超えると **HTTP 403 "access too frequent"**。そのときは HTTP の接続を全部やめて **最低 10 分待つ**。締め出しは自動で解ける。
- 鍵の要る API は **ユーザー (UID) ごと・エンドポイントごと** に 1 秒あたりの上限がある (例: 口座の残高 50 回/秒、手数料率 5 回/秒、発注は先物で 10 回/秒程度。表の読み取りが粗く、発注の数字は **未確認** 扱い。→ 2026-12-15 の検証で表の HTML を読んで確定。下の追記)。超えるとエラー `retCode 10006 "Too many visits!"`。残りは応答ヘッダ `X-Bapi-Limit-Status` などで分かる。
- まとめて発注 (batch) は 1 回 1〜10 注文で、注文の数だけ上限を使う。
- 2026-12-15 追記 (同じ文書):
  - まとめて発注の上限は、1 件ずつの発注の上限とは **別の枠**。残りが 5 のときに 8 件を送ると、先の 5 件だけ通り、あとの 3 件は弾かれる。
  - 発注・変更・取り消し・まとめ発注は 1 秒 10〜20 回 (表の列と口座の種類の対応は読み取れず、**未確認のまま**)。上の段 (VIP・Pro) は引き上げられる。
  - 2026-12-15 検証: 表の HTML では「inverse・linear」が 1 つの欄 (colspan=2) にまとまっていて、列は inverse+linear / option / spot の 3 つ。**発注 (`/v5/order/create`) は先物 (inverse・linear) 10 回/秒、option 10 回/秒、現物 20 回/秒。** 変更は 3 つとも 10 回/秒。取り消し・まとめ発注・まとめ取り消しは先物 10・option 10・現物 20。全部取り消し (`cancel-all`) は先物 10・option 1・現物 20。
  - 注文の一覧・約定の一覧・建玉・残高などの読み取りは 1 秒 50 回、`instruments-info` (鍵つきで数える場合) は 1 秒 10 回、レバレッジの変更などは 1 秒 10 回。
  - 応答ヘッダは 3 つ: `X-Bapi-Limit` (その API の上限)、`X-Bapi-Limit-Status` (残り)、`X-Bapi-Limit-Reset-Timestamp` (戻る時刻)。
  - 接続が切れたら注文を全部取り消す仕組み (`/v5/order/disconnected-cancel-all`) の設定は 1 秒 5 回まで。
- WebSocket: 同じドメインへの接続は **5 分で 500 本まで**。相場データの接続は IP ごとに 1,000 本まで (現物・linear などの種類ごと)。**20 秒ごとに ping** を送るよう公式が勧めている。接続先は `wss://stream.bybit.com/v5/public/linear` (先物)・`/spot` (現物) など。

## funding (無期限先物)

- 計算: `F = clamp[平均プレミアム指数 + clamp(金利 − 平均プレミアム指数, 0.05%, −0.05%), 上限, 下限]`。金利は 1 日 0.03% (8 時間あたり 0.01%)。USDCUSDT などは金利 0。
- プレミアム指数 = `[max(0, インパクト買値 − 指数価格) − max(0, 指数価格 − インパクト売値)] / 指数価格`。毎分計算して、間隔の時間ぶんの時間加重平均を取る。
- 上限の考え方 (平時): `min((初期証拠金率 − 維持証拠金率) × 0.75, 維持証拠金率)`。荒れたときは一時的に変えることがある。BTCUSDT・ETHUSDT の実値は **±0.333%** (`upperFundingRate` / `lowerFundingRate`)。
- 受け払い = 建玉の金額 (数量 × マーク価格) × funding rate。8 時間の銘柄は 00:00 / 08:00 / 16:00 UTC。
- **間隔は銘柄ごとに違う。** instruments-info (linear、2026-12-10) で返った 956 件のうち、8 時間 498・4 時間 411・1 時間 7・0 (期限付きなど) 40。`fundingInterval` (分) を銘柄ごとに読む。
- 2026-12-15 追記 (linear の 946 件、2026-12-14 22:18 UTC): 間隔は 8 時間 497・4 時間 404・1 時間 5・期限付き 40。**上限は銘柄でかなり違う**: ±2% が 478、±2.5% が 177、±0.5% が 59、±0.33% が 47、±1% が 37。BTC・ETH の ±0.333% はいちばん狭い組。`tickers` も `fundingIntervalHour` と `fundingCap` を返すので、率と一緒に読める。ほかの場との比較は [[fundingの比較]]。
- 直近の実績 (BTCUSDT、`/v5/market/funding/history` の 400 回、2026-07-29〜12-10): 平均 +0.0043% / 8 時間 (年率 +4.7%)、最大 +0.0100%、最小 −0.0086%、マイナスは 12.5%。スクリプト `scripts/pages2.py`。期間の後半は BTC が大きく下げた時期。

## 清算 (USDT 無期限)

公式ヘルプ (USDT Perpetual の清算価格、UTA の清算の流れ) による。検索で出た本文を読んだもので、原文の細部は未照合。

- きっかけ: **マーク価格** (最終約定価格ではない) が清算価格に届いたとき。建玉は破産価格 (証拠金 0% の価格) で閉じられる。
- 維持証拠金率は建玉の大きさの段 (risk limit tier) で決まる。いちばん下の段の例は 0.5%。
- 段階的に減らす: 清算が近いと、建玉を段ごとに減らして必要な維持証拠金を下げる。証拠金の比率が 100% 未満に戻れば、そこで止まる。
- 板が薄いときは OTC のマーケットメーカーに引き取らせることがあり、そのときは清算手数料がかかる。
- 保険基金と自動デレバレッジ (ADL) が USDT 無期限でどう使われるかは、今回は確かめていない (**未確認**)。
- 2026-12-15 追記: **維持証拠金の段** (公開 API `GET /v5/market/risk-limit?category=linear&symbol=BTCUSDT`、2026-12-14 22:18 UTC)。全部で 35 段。

| 段 | 建玉の金額 (USDT) | 維持証拠金率 | 当初証拠金率 | 最大レバレッジ |
|---|---|---|---|---|
| 1 | 〜30 万 | 0.33% | 0.66% | 150 倍 |
| 2 | 〜200 万 | 0.5% | 1.0% | 100 倍 |
| 3 | 〜260 万 | 0.56% | 1.11% | 90 倍 |
| 4 | 〜320 万 | 0.63% | 1.25% | 80 倍 |
| 9 | 〜850 万 | 1.0% | 2.0% | 50 倍 |
| 35 | 〜12 億 | 60% | 100% | 1 倍 |

  上の「いちばん下の段の例は 0.5%」はヘルプの例で、12-14 の API ではいちばん下は 0.33%。銘柄ごとに違うので API から読む。
- 2026-12-15 追記: **保険基金は銘柄の組ごとに分かれていて、残高を公開 API で読める** (`GET /v5/market/insurance?coin=USDT`、1 分ごとに更新。共有の基金の残高は 1 日 1 回 00:00 UTC に更新)。12-14 22:18 UTC は USDT の基金が 51 個、合計 約 5.46 億 USDT 相当。BTCUSDT は 176 銘柄で共有する基金に入っていて、残高は **約 3.94 億 USDT**。ほかに 199 銘柄の基金 (約 1,856 万 USDT)、132 銘柄の基金 (約 492 万 USDT) と、4〜10 銘柄の小さな基金が 48 個ある (例: 8 銘柄で約 236 万 USDT)。どの銘柄がどの基金かは応答の `symbols` で分かる。
- 2026-12-15 追記: **ADL が始まる条件は 3 通り** (公式 API 文書の ADL Alert)。
  1. 銘柄の損が急にふくらんだとき: 基金の残高が `adlTriggerThreshold` より多く、かつ `pnlRatio` (その銘柄の直近 8 時間の損益の落ち込み ÷ 基金の 8 時間の最大残高) が `insurancePnlRatio` を下回ったとき。`pnlRatio` が `adlStopRatio` を上回ると止まる。
  2. 基金の残高が 0 以下になったとき。0 を上回ると止まる。
  3. 共有の基金から外されて単独の基金になった銘柄で、残高が 0 以下になったとき。
- いまの値は `GET /v5/market/adlAlert?symbol=…` で読める (1 分ごとに更新)。12-14 22:18 UTC の BTCUSDT は `adlTriggerThreshold` 20,000、`insurancePnlRatio` −1、`adlStopRatio` −0.95、`pnlRatio` 0。ADL で減らされる相手の選び方と値段は、今回は確かめていない (**未確認**)。

## 上場廃止と告知 (2026-12-15 追記)

公開 API `GET /v5/announcements/index?locale=en-US&type=delistings` による (2026-12-14 22:18 UTC に取得。廃止の欄は累計 515 件)。題・説明・URL・公開時刻 (`publishTime`) が返る。

- **無期限先物: 告知からたいてい 2 日後の 09:00 UTC。** 例: 2026-12-09 09:04 UTC の告知 (PUFFER・CTC・GUN・RLUSD・SNT・MAVIA・DRIFT の 7 本) → 12-11 09:00 UTC。11-25 → 11-27、11-11 → 11-13、10-28 → 10-30 も同じ形。
- 例外もある: VELODROMEUSDT は 10-21 の告知 → 10-27 (6 日後)、**BLASTUSDT は 10-03 07:38 UTC の告知 → 10-04 07:30 UTC (約 1 日後)**。
- **現物: 告知からたいてい 7 日後。** 例: 12-01 の告知 → 12-08、11-20 → 11-27、11-16 → 11-23 (取引ペアだけの廃止)。
- 2026-08-26〜12-09 の直近 50 件の内訳は、無期限先物 1 本ごとの告知が 25、先物のまとめの告知が 2、現物・取引ペアが 13、担保・貸し出しの対象から外す告知が 5、Bybit Alpha が 5。**先物の廃止は月に数本〜十数本** ある。
- 廃止のときの建玉の決済の値段の決め方は、告知の本文を開けず **未確認** (告知のページは今回タイムアウト)。
- 現物の銘柄一覧には `stTag` の欄がある (BTCUSDT は `0`)。意味は文書で確かめていない (**未確認**)。
- 予定されたメンテナンスは `GET /v5/system/status` で読める。12-14 22:18 UTC は空 (予定なし)。

## 既知の障害・事故

- **2025-02-21: ETH のコールドウォレットからの盗難。** Safe のマルチシグを操作する画面を偽装され、署名した人が「いつものウォームウォレットへの送金」のつもりで、ウォレットのコントラクトの中身を書き換える署名をしてしまった (Bybit の公式の時系列)。約 401,347 ETH (公式の時系列で ETH の分は約 11.2 億ドル。stETH などを入れた合計で約 14.6 億ドル) が出た。CEO は「ほかのコールドウォレットは無事、出金は通常どおり、損が戻らなくても支払い能力はある」と発表。公式の時系列では、2 日以内にブリッジローン・大口の入金・OTC での購入で 12.3 億ドル相当の ETH を確保した。攻撃者は北朝鮮の Lazarus と広く報じられたが、ここでは公的機関の発表は確かめていない (**未確認**)。報道では、事故のあと 50 億ドル超の出金があった。
- **2025-10-31: 日本の居住者・日本国籍の人の新規登録の受付をやめた (2026-12-15 追記)。** 2025-10-30 付の Bybit の発表 (配信されたプレスリリース) による。10-31 12:00 UTC から。理由は日本の規制への対応。その時点の既存の利用者はすぐには変わらないとされた。2026 年に既存の利用者へ段階的な制限がかかるという話は、公式の告知で確かめられなかった (**未確認**)。
- このほかの大きな障害 (売買の停止など) は、今回は調べきれていない (**未確認**)。

## bot で使うときの注意

- **IP の上限 (5 秒 600 回) を超えると 10 分以上止まる。** 同じ IP の別の bot と上限を分け合う。403 が来たら全部止めて待つ。
- **funding の間隔は銘柄ごとに読む。** 8 時間と思い込むと、4 時間の銘柄 (全体の約 4 割) で年率が半分にずれる。
- **最小金額 5 USDT と数量の刻みは instruments-info から読む。** 先物 BTCUSDT の最小は 0.001 BTC で、現物 (0.000001 BTC) よりずっと大きい。
- **WebSocket は自分から 20 秒ごとに ping を送る。** つなぎ直しを入れる。
- **取引所の資金が盗まれることがある。** 2025 年はコールドウォレットでも起きた。置く資金は必要な分だけにし、API キーには出金の権限を付けない。
- 日本の居住者向けのサービスの扱い (金融庁の警告など) は、ここでは調べていない (**未確認**)。
- **通る値段の幅がある** (2026-12-15 追記)。BTC の無期限は実測でマーク価格の ±1%。`price-limit` を読んでから値段を決める。
- **「1 注文の最大」も数日で変わる** (2026-12-15 追記)。現物 BTC は 5 日で 230 → 210 BTC。刻みだけでなく上限も毎回読む。
- **先物の上場廃止は告知から 2 日 (短いと 1 日)** (2026-12-15 追記)。告知の API を少なくとも 1 日に数回読み、持っている銘柄が出たら閉じる。`instruments-info` から銘柄が消えても落ちない作りにする。
- **薄い銘柄は保険基金が小さい** (2026-12-15 追記)。BTC の入る基金は約 3.9 億 USDT、小さな組は数百万 USDT。小さい基金の銘柄は、基金が尽きて ADL になるまでの余裕が小さい。`adlAlert` で条件を読める。
- **bot が落ちたときに注文を残さない** (2026-12-15 追記)。接続が切れたら全部取り消す仕組み (disconnected-cancel-all) がある。

## 出典

すべて 2026-12-10 に確認。

- 刻み・最小金額・funding の間隔と上限 (公開 API): https://api.bybit.com/v5/market/instruments-info?category=spot&symbol=BTCUSDT 、 https://api.bybit.com/v5/market/instruments-info?category=linear&symbol=BTCUSDT 、 https://api.bybit.com/v5/market/instruments-info?category=linear&limit=1000
- funding の実績 (公開 API): https://api.bybit.com/v5/market/funding/history?category=linear&symbol=BTCUSDT&limit=200
- レート制限: https://bybit-exchange.github.io/docs/v5/rate-limit
- WebSocket: https://bybit-exchange.github.io/docs/v5/ws/connect
- 手数料: https://www.bybit.com/en/help-center/article/Trading-Fee-Structure 、 https://www.bybit.com/en-US/help-center/s/article/Bybit-Spot-Fees-Explained 、 https://www.bybit.com/en/help-center/article/Bybit-Fees-You-Need-to-Know
- funding の説明: https://www.bybit.com/en/help-center/article/Introduction-to-Funding-Rate 、 https://www.bybit.com/en/help-center/article/Funding-fee-calculation
- 清算: https://www.bybit.com/en/help-center/article/Liquidation-Price-USDT-Contract 、 https://www.bybit.com/en/help-center/article/UTA-Trading-Rules-Liquidation-Process
- 2026-12-15 に確認 (追記分):
  - 銘柄の数・1 注文の最大・funding の上限 (公開 API): https://api.bybit.com/v5/market/instruments-info?category=linear&limit=1000 、 https://api.bybit.com/v5/market/instruments-info?category=spot&limit=1000 、 https://api.bybit.com/v5/market/tickers?category=linear&symbol=BTCUSDT
  - 通る値段の上限と下限 (公開 API): https://api.bybit.com/v5/market/price-limit?category=linear&symbol=BTCUSDT
  - 維持証拠金の段 (公開 API): https://api.bybit.com/v5/market/risk-limit?category=linear&symbol=BTCUSDT
  - 保険基金 (公開 API): https://api.bybit.com/v5/market/insurance?coin=USDT
  - ADL の条件: https://bybit-exchange.github.io/docs/v5/market/adl-alert 、 いまの値 https://api.bybit.com/v5/market/adlAlert?symbol=BTCUSDT
  - 指数の中身 (公開 API): https://api.bybit.com/v5/market/index-price-components?indexName=BTCUSDT
  - 組ごとの料率 (公開 API): https://api.bybit.com/v5/market/fee-group-info?productType=contract
  - 告知の API: https://api.bybit.com/v5/announcements/index?locale=en-US&type=delistings&limit=50 、 メンテナンス: https://api.bybit.com/v5/system/status
  - レート制限 (まとめ発注の枠・ヘッダ・読み取りの上限): https://bybit-exchange.github.io/docs/v5/rate-limit
  - 日本の新規登録の停止 (Bybit のプレスリリースの転載): https://www.dlnews.com/external/bybit-to-pause-new-user-onboarding-in-japan/ 、 https://financefeeds.com/bybit-to-pause-new-user-onboarding-in-japan/ 、 報道 https://cointelegraph.com/news/bybit-pauses-new-user-registrations-japan-fsa-regulations (いずれも検索に出た抜粋で確認)
- 2025-02 の盗難 (公式の時系列): https://www.bybit.com/en/learn/this-week-in-bybit/bybit-security-incident-timeline
- 2025-02 の盗難 (報道): https://techcrunch.com/2025/02/21/crypto-exchange-bybit-says-it-was-hacked-and-lost-around-1-4-billion 、 https://www.theblock.co/post/342667/crypto-exchange-bybit-hacked-as-over-1-billion-worth-of-eth-leaves-wallets 、 https://www.theblock.co/post/342896/bybit-ceo-says-exchange-has-closed-shortfall-in-eth-reserves-plans-to-release-audited-por-report

## 検証

- 2026-12-15: 別の目で確認。公開 API (`instruments-info` の現物・linear の BTCUSDT と ETHUSDT、`risk-limit`、`price-limit`、`tickers`) と、公式のレート制限の文書・料率表のページを読んで突き合わせた。無期限 BTCUSDT・ETHUSDT の刻み・最小数量・最小金額 5 USDT・最大 150 倍・1 注文の最大・funding の間隔 8 時間と上限 ±0.333%、現物 BTCUSDT の刻みと最大 210 BTC (成行 70)、維持証拠金の段 (35 段、1 段目 0.33% / 150 倍、9 段目 1% / 50 倍、35 段目 60% / 1 倍)、通る値段の幅 (BTC の無期限でマーク価格の ±1.0%)、IP の上限 600 回 / 5 秒と 403・10 分、WebSocket の 500 本 / 5 分と 1,000 本は、どれも同じ値だった。直したのは 3 点: (1) 手数料の VIP 0 の料率を料率表の原文で確かめ「未照合」を外した、(2) 現物 ETHUSDT の 1 注文の最大が 5,400 → 2,400 ETH (成行 1,800 → 800) に変わっていたので書き足した、(3) 発注のレート制限を表の HTML から読み、先物 10 回/秒・現物 20 回/秒と確定した。清算のヘルプ (段階的な減らし方・OTC での引き取り)、ADL の相手の選び方、盗難と日本の登録停止の細部は、今回は原文を開いておらず確かめていない。
