# Aster

確認日: 2026-12-14 (数字はこの日に公式文書か公開 API で確かめたもの。公開 API の値は 2026-12-13 15:35 UTC = 日本時間 12-14 00:35 に取得。確かめられなかったものは「未確認」と書いてある)

## ひとことで

- 無期限先物の **DEX (板方式)**。自前のチェーン (Aster Chain) の上で動く。売りは「注文と建玉を外から見えなくする」こと。
- **maker 手数料は全銘柄 0。** taker は暗号資産で 0.04% (出来高と ASTER の保有で 0.016% まで下がる)、株など (RWA) は 0.0125%。
- **API は Binance 先物とほぼ同じ形。** 制限は IP ごとに 1 分あたり重み 2,400。鍵なしで価格・板・funding を読める。
- **funding の間隔は銘柄ごとに 1・2・4・8 時間。** BTC・ETH は 8 時間、上限は 1 回 ±0.3%。
- 板のほかに、板を使わない取引が 2 つある (Shield Mode と 1001x、最大 1001 倍)。このページは板 (Perpetuals、旧称 Pro) の話。
- **板に見えない指値 (隠し注文) がある。** 見えている板の厚みは、実際より薄く見える。
- 事故: **2025-09-25 に XPL の値段が 1 銘柄だけ跳ねて強制決済が起き、USDT で補償。** 2026-11 には利用者の API 用の鍵が漏れたとされる流出 (利用者の申告で約 456 万 USDT)。

## 仕組み

- **板方式。** 銘柄ごとに板が 1 つ。注文の照合と取引の処理は、最終的に Aster Chain の上で行われ記録される、と公式文書は書いている (Aster Chain の概要)。
- **Aster Chain** は Aster の自前のレイヤー 1。合意の方式は PoSA (預けた量と、認められた運営者の組み合わせ)。公式の数字はブロック 50 ms、最大 10 万件 / 秒、ガス代 0。
- **バリデーターは運営側だけ。** 「第 1 段階では外部のバリデーターは受け付けない」と書いてある。入金は 4 つのうち 3 つ、出金は 3 つのうち 2 つのバリデーターの確認で通る。チェーン本体のコントラクトと RPC のコードは公開していない (橋のコントラクトは公開するとしている)。
- **見えなくする機能** (公式文書):
  - 隠し注文 (Hidden Order): 板に出ない指値。板の普通の注文と同じ板で約定する。できた建玉も公開データに出ない。公開 API でも、BTC・ETH の注文の有効期限の種類に `HIDDEN` がある。
  - Account Privacy: 入れると、残高と建玉が外から見えなくなる。注文は暗号化され、ゼロ知識証明で確かめる形。切っていると、取引は Aster Chain 上で誰でも見える。
- **板のほかの取引** (どちらも板を使わない):
  - Shield Mode: 板に注文を出さない簡単な画面。レバレッジは 20〜1001 倍。funding は 1 時間ごとで、買い建玉と売り建玉の偏りから決まる。1 つの建玉の利益が閾値 (BTC・ETH は 5 万 USDT) を超えると自動で決済される。
  - 1001x: オンチェーンの流動性を相手にする取引。BTC/USD は最大 1001 倍。値段は Pyth と Chainlink ([[オラクルの比較]])。
- **Aster Chain の稼働日**: 公式のロードマップは 2026-03-16 (「予定日」と断り書きがある)。その行から張られた公式の X の投稿は、投稿の番号から読むと 2026-03-17 13:14 UTC に出ている (投稿の本文は読めていない)。二次情報の 03-17 は告知の日と合う。チェーンが実際に動き出した時刻は **未確認**。
- 証拠金: 単一資産モードは USDT と USD1。複数資産モードは、ほかの暗号資産 (リステーキングのトークンを含む) も証拠金にできる。既定はクロス証拠金。
- 銘柄 (公開 API `exchangeInfo`): 652 件、うち取引中 586。建値は USDT 555、USD1 26、USDC 3、U 2。すべて無期限。
- 公開 API の入口は 2 系統ある。`/fapi/v1/…` (従来の API キー方式) と `/fapi/v3/…` (API 用のウォレットで署名する方式、Aster Chain の上)。**2026-03-25 から v1 の新しい API キーは作れない** (既存の鍵は使える)。鍵なしの読み取りは、どちらの `exchangeInfo` も今日返ってきた。
- **[[新興DEXとTGE]] には「Aster の公式文書が読めず (403)、すべて二次情報」とあるが、今日は `docs.asterdexcorp.com` で公式文書を読めた。** 隠し注文と Shield Mode (最大 1001 倍) の記述は公式文書と合っていた。このページの仕様は公式文書の値。

## 手数料

公式文書 (Fees、VIP Program) による。段の表は画像で、2026-12-14 に画像を読んだ。

| 種類 | maker | taker (一番下の段) | 段の決まり方 |
|---|---|---|---|
| 暗号資産 (General) | 0% | 0.04% | 直近 14 日の出来高 (現物 + 先物) と ASTER の保有量。両方を満たすと上がる |
| 暗号資産 (Group B、17 銘柄) | 0% | 0.1% | 別の表 (下)。条件は General と同じ |
| RWA (株・商品など) | 0% | 0.0125% | 段なし (2026-09-07 から) |
| USD1 建ての BTC・ETH・SOL | 0% | 0.04% | General と同じ |

General の段 (taker。maker はどの段も 0):

| 段 | 14 日の出来高 | ASTER の保有 | taker |
|---|---|---|---|
| VIP 1 | 500 万ドル未満 | 0 以上 | 0.040% |
| VIP 2 | 500 万ドル以上 | 500 以上 | 0.035% |
| VIP 3 | 2,500 万ドル以上 | 2,500 以上 | 0.033% |
| VIP 4 | 1 億ドル以上 | 25,000 以上 | 0.023% |
| VIP 5 | 5 億ドル以上 | 250,000 以上 | 0.020% |
| VIP 6 | 10 億ドル以上 | 2,500,000 以上 | 0.016% |

Group B の段 (画像を 2026-12-14 に読んだ。出来高と ASTER の保有の条件は General と同じ。VIP 3 から上は General と同じ料率): VIP 1 は 0.10%、VIP 2 は 0.05%、VIP 3 は 0.033%、VIP 4 は 0.023%、VIP 5 は 0.020%、VIP 6 は 0.016%。Group B の料率は 2026-09-07 に変わった、と VIP Program のページにある。

- maker が全段 0 になったのは 2026-02-02。ASTER の保有の条件は 2025-11-03 から。
- RWA の銘柄の maker の出来高は、段の計算で 10 倍に数える (2026-06-10 から)。
- Group B の 17 銘柄は文書に名前が並んでいる (AEONUSDT、OKBUSDT など)。小さい銘柄が多い。
- **手数料の使い道**: 公式のトークンのページ (2026-06-17 の変更) では、1 日の手数料の 99% で ASTER を買い戻して預けた人 (veASTER) に配り、同じ量を運営の持ち分から燃やす。[[新興DEXとTGE]] の「99% を買い戻しと焼却に回す」は、買ったものを燃やすように読めるが、公式の書き方はこちら。
- Shield Mode の手数料は別。「開始記念で開け閉めとも 0」と書かれている一方、同じページに「利益の 15〜20% を取る方式」と「0.03% の固定の方式」も載っている。いまどれが適用されるかは **未確認**。
- 1001x は 500 倍未満で開け閉め 0.08%。500 倍以上は開ける手数料 0 で、閉じるときに損益に応じた手数料。

## 最小注文単位と刻み

公開 API `GET /fapi/v1/exchangeInfo` の実値 (2026-12-13 15:35 UTC)。

| | BTCUSDT | ETHUSDT |
|---|---|---|
| 価格の刻み (`tickSize`) | 0.1 ドル | 0.01 ドル |
| 数量の刻み (`stepSize`) | 0.001 BTC | 0.001 ETH |
| 最小数量 (`minQty`) | 0.001 BTC | 0.001 ETH |
| 最小金額 (`MIN_NOTIONAL`) | 5 USDT | 5 USDT |
| 指値の最大数量 | 1,000 BTC | 10,000 ETH |
| 成行の最大数量 | 120 BTC | 2,000 ETH |
| 同時に出せる注文 | 200 (条件付き注文は 10) | 200 (条件付き注文は 10) |
| 値幅の決まり (`PERCENT_PRICE`) | 上 1.02 / 下 0.98 | 上 1.02 / 下 0.98 |
| 注文の有効期限の種類 | GTC・IOC・GTX・HIDDEN | GTC・IOC・GTX・HIDDEN |

- 実質の最小は、BTC は数量のほう (0.001 BTC = 約 48 ドル)、ETH は金額のほう (0.001 ETH は約 1.5 ドルなので、最小金額 5 USDT が先に効く)。
- 値幅の決まり: 買いの指値はマーク価格 × 1.02 より上に置けない、売りは × 0.98 より下に置けない。Aster の API 文書 (v3) の `PERCENT_PRICE` の説明に「BUY: price <= markPrice × multiplierUp、SELL: price >= markPrice × multiplierDown」とある (2026-12-14 の検証で確かめた)。
- `exchangeInfo` には `maintMarginPercent` 2.5、`requiredMarginPercent` 5.0、`liquidationFee` 0.025 も入っている。**前の 2 つは、API 文書の例に「ignore (使わない)」と注が付いている。** 実際の証拠金率は建玉の大きさの段ごとに決まり、その表は鍵の要る API (`leverageBrackets`) にある (鍵なしでは v1 も v3 も断られた)。**BTC・ETH の最大レバレッジと段ごとの維持証拠金率は未確認。** `liquidationFee` は下の「清算」を見る。
- そのときの値 (12-13 15:35 UTC。約 6 時間後の 21:19 UTC に取り直すと、全銘柄 約 7.5 億ドル、BTCUSDT 約 3.1 億ドル、ETHUSDT 約 1.7 億ドル、建玉は BTC 5,490 BTC・ETH 91,452 ETH で、時刻の違いで説明できる差だった): マーク価格は BTC 約 47,942 ドル、ETH 約 1,483 ドル。24 時間の出来高は BTCUSDT 約 3.3 億ドル、ETHUSDT 約 1.8 億ドル、全銘柄の合計は約 7.9 億ドル (日曜)。建玉は BTCUSDT 5,560 BTC (約 2.7 億ドル)、ETHUSDT 91,533 ETH (約 1.4 億ドル)。最良気配の幅は BTC 0.1 ドル (0.02 bp)、ETH 0.01 ドル (0.07 bp) で、刻み 1 つぶん。
- **[[新興DEXとTGE]] の 24 時間の出来高は約 22.9 億ドル (12-10、二次情報)。** 上の約 7.9 億ドルは、今日の公開 API の板の先物だけ・日曜の値。日と範囲が違うので、どちらかが誤りとは言えない。今日の値は公開 API のほう。
- 刻みと最小数量は銘柄で違う。**`exchangeInfo` から読む。**

## API のレート制限

公式の API 文書 (GitHub の `asterdex/api-docs`、先物 v3) と、公開 API `exchangeInfo` の `rateLimits` による。

- **読み取り: IP ごとに 1 分あたり重み 2,400。** 鍵ではなく IP で数える。`exchangeInfo` は 1 回で重み 1 だった (応答ヘッダ `X-MBX-USED-WEIGHT-1M`)。重い問い合わせは重みが大きい。
- **注文: 口座ごとに 1 分 1,200 回、10 秒 300 回。**
- 超えると **HTTP 429**。429 のあとも送り続けると **HTTP 418** (IP の自動遮断)。遮断は繰り返すほど長くなり、**2 分〜3 日**。
- HTTP 403 はファイアウォールの制限。**HTTP 503 は「送ったが時間内に返事が無い」で、失敗とは限らない** (通っているかもしれない) と文書に書いてある。
- WebSocket (`wss://fstream.asterdex.com`): 1 本の接続は 24 時間で切れる。こちらから送れるのは 1 秒 10 メッセージまで。1 本で聞けるのは 200 ストリームまで。サーバーが 5 分ごとに ping を送り、15 分 pong が無いと切れる。
- 急な値動きのときは REST の値が遅れることがあるので、注文や建玉の状態は WebSocket で受けるよう文書が勧めている。
- 公開 API の入口は `https://fapi.asterdex.com` ([[実測結果]] の 26・27 で使ったもの)。

## funding

公式文書 (Funding Rate) と公開 API `fundingInfo`・`premiumIndex`・`fundingRate` による。

- **間隔は銘柄ごと。** `fundingInfo` の 769 件の内訳は、8 時間 323、4 時間 368、1 時間 75、2 時間 3 (12-13 15:35 UTC)。**BTC・ETH は 8 時間。** 相場が荒れると、運営が間隔と上限・下限を変えることがあると文書にある。
- **769 件には取引を終えた銘柄も入っている** (`exchangeInfo` は 652 件、取引中は 586)。取引中の 586 だけで数えると、4 時間 360、8 時間 196、1 時間 30 で、2 時間の銘柄は無い (12-13 21:19 UTC、検証で数えた)。この 6 時間のあいだにも 3 銘柄が 8 時間から 1 時間に変わっていて (全体で 8 時間 320・1 時間 78)、間隔は実際に動く。
- **[[DEXの違い]] には「Aster は 8 時間」(二次情報) とあったが、いまは銘柄ごと** (あちらは 2026-12-14 に直した)。8 時間は BTC・ETH などで、いちばん多いのは 4 時間。
- 式: funding rate = [平均プレミアム + clamp(金利 − プレミアム, −0.05%, +0.05%)] ÷ (8 ÷ 間隔の時間)。Binance と同じ形。
- 金利は 0.01% (8 時間あたり)。BNBUSDT だけ 0 と文書にある。公開 API では ASTERUSDT の金利も 0 だった。
- プレミアムは 5 秒ごとに計算 (インパクト気配と指数価格の差 ÷ 指数価格)。このページは指数価格を「外の現物取引所の加重平均」と書いている。間隔が 1 時間を超える銘柄は新しいものほど重い加重平均、1 時間の銘柄は単純平均。
- **上限と下限は銘柄ごと** (`fundingInfo` の実値): BTC・ETH は 1 回 ±0.3%、BNB は ±0.375%、ASTER は ±2% (4 時間ごと)。
- 受け払いの時刻には 15 秒のずれがあり、「16:00:05 に建てても、その回の funding を取られることがある」と文書にある。
- **API の単位**: `fundingRate`・`lastFundingRate` は小数で、1 回 (その銘柄の間隔) あたり。0.0001 = 0.01%。
- 直近の実績 (8 時間ごと 90 回、2026-11-13〜12-13。BTC が 1 日で 22% 下げた 12-04 を含む期間):

| | 平均 (1 回) | 年率 | 最大 | 最小 | マイナスの割合 |
|---|---|---|---|---|---|
| BTCUSDT | +0.00495% | +5.5% | +0.0100% | −0.0100% | 14.4% |
| ETHUSDT | +0.00429% | +4.8% | +0.0100% | −0.0157% | 11.1% |

- 金利ぶん (+0.01%) ちょうどだった回は BTC で 14% だけ。多くの回は 0〜0.01% の間にあった。スクリプト `scripts/pages_aster_extended.py`。
- 検証で 1 回ぶん後ろにずらした 90 回 (2026-11-14 00:00 〜 12-13 16:00 UTC) を別のスクリプトで取り直すと、BTC は平均 +0.00487%・年率 +5.3%、ETH は +0.00424%・+4.6%。最大・最小・マイナスの割合は上の表と同じ。年率は 90 回の合計 ÷ 30 日 × 365。
- Shield Mode の funding は別の式 (1 時間ごと、建玉の偏りで決まる)。

## 清算

公式文書 (Liquidations、Auto-Deleveraging) による。

- **証拠金 (最初の担保 + 確定損益 + 含み損益) が維持証拠金を下回ると清算。** 判定はマーク価格。確定損益は直近の約定値で計算する。
- 手順: (1) その口座の注文を全部取り消す。(2) 建玉を減らす即時注文 (IOC) を 1 本出す。(3) それで足りれば終わり。足りなければ残りを破産価格で決済し、建玉は保険基金に渡る。
- 建玉が大きいほど証拠金率が上がる段の仕組み。小さい建玉は一度に全部清算されやすい、と文書にある。
- **残高がマイナスになったとき**、保険基金が自動で埋めるのは条件つき (USDT の先物口座、建玉なし、マイナスが 5,000 USDT 以下、清算のあとに入金していない)。それ以外は問い合わせ。
- 清算手数料の一部は保険基金に入る (取引の履歴には「Insurance Clearance Fee」と出る)。料率は「取引ルールのページ」にあるとされるが、公式文書の目次にそのページは見当たらなかった。公開 API の `liquidationFee` は、API 文書の例に「liquidation fee rate (清算手数料の率)」と注があり、小数の率。**0.025 は 2.5%** と読む (652 銘柄のうち 651 が 0.025、1 つだけ 0.015)。何に掛けるか (清算された建玉の金額と思われる) と、実際にこの率で引かれるかは **未確認**。
- 保険基金で足りないときは **自動デレバレッジ (ADL)**。利益が大きくレバレッジが高い反対側の建玉から減らされる。
- マーク価格は 3 つの値の中央値 ([[オラクルの比較]])。直近の約定値がマーク価格から 5% 超離れ、5 秒新しい約定が無いときは、約定値の代わりにマーク価格を使う。
- **指数価格の作り方は、公式のページで書き方が違う。** 先物の文書は 4 ページ (マーク価格の新旧 2 ページ、funding、旧い板の手引き) とも「Binance・HTX (Huobi)・Kraken などの現物の、出来高で重みを付けた **加重平均**」。Aster Chain の概要だけが「バリデーターごとに 14 取引所の **重み付き中央値**。清算には、預けた量で重みを付けたバリデーターの中央値を使う」と書いている。
- 公開 API の `indexPrice` は加重平均のほうに合う。値は小数 8 桁で、BTC は分母が 46 の倍数、ETH は 43 の倍数の分数とぴったり合った (例: 47,949.80369565、1,478.88139535)。中央値なら取引所の値段そのもの (小数 1〜2 桁) になるはずなので、いま API に出ている指数は加重平均と読める (2026-12-14 の検証。**推測**)。清算の判定にバリデーターの中央値が別に使われているかは **未確認**。前の版の「Aster Chain の概要のほうが今の姿と思われる」は、根拠が弱いので取り下げた。

## 既知の障害・事故

- **2025-09-25: XPL の無期限先物の値段が Aster だけ跳ねた。** 23 時 UTC ごろ、ほかの取引所で約 1.3 ドルだった XPL が Aster で 4 ドル超まで上がり、強制決済と異常な手数料が出た。Aster は損失を USDT で全額補償したと発表 (最初の支払いは 3 時間以内、手数料ぶんは 2 回目)。原因は「指数価格が 1 ドルに固定されていた」と報じられたが、Aster は確認していない。総額は非公表。報道によるもので、公式の事後報告は読んでいない (**未確認**)。
- **2025-10: DefiLlama が Aster の無期限先物の出来高を集計から外した。** 理由は「誰が注文を出し誰が約定させたかの細かいデータが取れず、自己売買 (水増し) を確かめられない」(2025-10-05 の報道)。約 2 週間後に戻されたが、過去のデータに欠けがあるとの報道 (戻した日付は **未確認**)。障害ではないが、公表される出来高の読み方にかかわる。
- **2026-11-13 ごろ: 利用者の API 用ウォレットの鍵が漏れたとされる流出。** 利用者の申告では、11-13 の未明 (北京時間)、約 44 分の 7 回の内部送金で約 456 万 USDT (4,564,675.50 USDT) が新しい口座に移された。利用者は「メインのウォレットの鍵は漏れていない。ブラウザで作られた一時的な鍵 (aster-desktop) で署名されていた」と主張。CEO は 11-17 に、利用者の API 用ウォレットの鍵の漏えいで資産が失われたことを認め、調査と安全策の強化を述べた。金額と原因は Aster が確認しておらず、補償の発表も無い (報道による。**未確認**)。一次情報は CEO の X の投稿 (11-17) と利用者の投稿で、どちらも X にあり読めていない。Aster の公式文書・告知のページには、この件の記述を見つけられなかった (2026-12-14 の検証)。
- **2026-11-16 ごろ: ASTER の値段が 15 分で大きく振れた** (0.71 ドル超 → 0.48 ドル、強制決済 約 910 万ドル)。CEO は「悪意のある売買の可能性が高い。Aster は止まっていない」と述べた (報道による)。
- 取引所ぜんたいが長時間止まった記録は、今日の検索では見つからなかった (無いことの確認ではない。**未確認**)。

## bot で使うときの注意

- **Binance 先物と同じ形の API だが、中身は別。** 銘柄名・刻み・最小数量・funding の間隔は必ず Aster の `exchangeInfo`・`fundingInfo` から読む。Binance の値を流用しない。
- **funding の間隔が銘柄ごとに違う (1・2・4・8 時間)。** 率は「1 回あたり」なので、ほかの場と比べるときは時間あたりにそろえる ([[fundingの比較]])。間隔と上限は運営が変えることがある。
- **見えない注文がある。** 板の厚みと建玉の公開値は、隠し注文と Account Privacy のぶんだけ実際より小さく見える。板の厚みを当てにする計算はずれる。
- **新しく API を使うなら v3 (ウォレットで署名する方式)。** v1 の鍵は 2026-03-25 から新しく作れない。API 用のウォレットの鍵は、漏れると資金を動かされる事故の報道があった (2026-11)。権限と置き場所に注意する。
- **429 が来たら止まる。** 送り続けると IP ごと 2 分〜3 日遮断される。503 は「通ったかもしれない」ので、注文の状態を取り直して確かめる。
- **1 銘柄だけ値段が跳ねた事故がある (2025-09 の XPL)。** 新しく上場した銘柄・薄い銘柄は、指数価格の作りが粗いことがある。小さい銘柄の「その DEX だけのヒゲ」は 7 日で 3 件あった ([[実測結果]] の 26)。
- **Binance との値段のずれは秒の単位では無い。** 1 秒ごとの最良気配で見て、Binance が動いた瞬間に Aster も同じだけ動いていた ([[実測結果]] の 27)。
- 公表される出来高は、水増しを疑われて集計から外されたことがある (2025-10)。出来高の数字だけで流動性を判断しない。板を自分で見る。
- バリデーターは運営側だけで、チェーン本体のコードは非公開。DEX でも、運営に頼る度合いは大きい。
- 日本から正規に使えるかは **未確認** ([[新興DEXとTGE]])。

## 出典

すべて 2026-12-14 に確認。

- 概要: https://docs.asterdexcorp.com/overview/what-is-aster.md 、ロードマップ: https://docs.asterdexcorp.com/overview/roadmap.md
- Aster Chain (合意、バリデーター、入出金、オラクル): https://docs.asterdexcorp.com/aster-chain/overview.md
- 手数料: https://docs.asterdexcorp.com/trading/perpetuals/fees-and-specs/fees.md 、 https://docs.asterdexcorp.com/program-and-rewards/vip-program.md (段の表は画像)
- funding: https://docs.asterdexcorp.com/trading/perpetuals/fees-and-specs/funding-rate.md
- 清算・ADL・マーク価格: https://docs.asterdexcorp.com/trading/perpetuals/fees-and-specs/liquidations.md 、 https://docs.asterdexcorp.com/trading/perpetuals/fees-and-specs/auto-deleveraging-adl.md 、 https://docs.asterdexcorp.com/trading/perpetuals/fees-and-specs/mark-price-1.md
- 隠し注文: https://docs.asterdexcorp.com/trading/perpetuals/order-types/hidden-order-and-hidden-position.md
- 証拠金のモード: https://docs.asterdexcorp.com/trading/perpetuals/single-asset-mode-and-multi-asset-mode.md 、 https://docs.asterdexcorp.com/trading/perpetuals/margin.md
- Shield Mode・1001x: https://docs.asterdexcorp.com/trading/shield-mode/user-tutorial.md 、 https://docs.asterdexcorp.com/trading/shield-mode/fees-and-specs.md 、 https://docs.asterdexcorp.com/trading/shield-mode/funding-fee-rate.md 、 https://docs.asterdexcorp.com/trading/1001x/leverage.md
- トークン (買い戻し): https://docs.asterdexcorp.com/usdaster-token/tokenomics.md
- API 文書 (制限、WebSocket、v1 と v3): https://github.com/asterdex/api-docs/blob/master/V3(Recommended)/EN/aster-finance-futures-api-v3.md 、 https://github.com/asterdex/api-docs/blob/master/Aster%20API%20Overview.md
- 公開 API: https://fapi.asterdex.com/fapi/v1/exchangeInfo 、 https://fapi.asterdex.com/fapi/v1/fundingInfo 、 https://fapi.asterdex.com/fapi/v1/premiumIndex 、 https://fapi.asterdex.com/fapi/v1/fundingRate?symbol=BTCUSDT&startTime=…&endTime=…&limit=1000 、 https://fapi.asterdex.com/fapi/v1/ticker/24hr 、 https://fapi.asterdex.com/fapi/v1/openInterest?symbol=BTCUSDT
- 2025-09 の XPL (報道): https://www.theblock.co/post/372500/aster-compensates-traders-xpl-liquidations 、 https://decrypt.co/341520/aster-refunds-users-after-abnormal-price-movements-on-xpl-heres-what-happened
- 2025-10 の DefiLlama (報道): https://cointelegraph.com/news/defillama-delist-aster-perp-data-integrity 、 https://beincrypto.com/defillama-relists-aster-perpetual-data
- 2026-11 の鍵の漏えいと ASTER の急変 (報道): https://crypto.news/aster-api-wallet-private-key-leak-security-response/ 、 https://coinstats.app/news/5a17fac109fe6d2274a38f4c3b711af329740d84f5082bb3e745b7357a772e5c_Perp-DEX-rivals-Lighter-and-Aster-point-fingers-outward-after-15M-drain-and-flash-crash/
- スクリプト: `python3 -I scripts/pages_aster_extended.py aster`
- 検証 (2026-12-14) で足した出典: マーク価格のもう 1 つのページ https://docs.asterdexcorp.com/trading/perpetuals/fees-and-specs/mark-price.md 、旧い板の手引き https://docs.asterdexcorp.com/astherusex-orderbook-perp-guide/mark-price-oracle.md 、ロードマップから張られた告知の投稿 https://x.com/Aster_DEX/status/2033894753520275508 (本文は読めていない)。スクリプト: `python3 -I scripts/verify_newdex_pages.py aster aster_index`

## 検証

検証日: 2026-12-14 (書いた担当とは別の担当が、公式文書と公開 API を取り直して照合。API は 2026-12-13 21:19 UTC = 日本時間 12-14 06:19 に取得)。スクリプト `python3 -I scripts/verify_newdex_pages.py aster aster_index`。

**照合した 46 件のうち 41 件が一致。直した・埋めたのは 5 件。**

- 一致: 手数料 (General の 6 段を画像で読み直した。RWA 0.0125%、USD1 建て、日付 4 つ)、買い戻しの書き方、刻み・最小数量・最小金額・最大数量・同時注文数・値幅・有効期限の種類 (BTC・ETH)、銘柄の数 (652 / 586、建値の内訳)、レート制限 (重み 2,400、注文 1 分 1,200・10 秒 300、429 / 418 / 503、遮断 2 分〜3 日、WebSocket の 5 項目、v1 の鍵の締め切り 2026-03-25)、funding の式・金利・上限 (BTC・ETH ±0.3%、BNB ±0.375%、ASTER ±2%)・15 秒のずれ・単位、清算の手順と自動で埋める条件、マーク価格の作り方、バリデーターと入出金の確認数。
- 相場で動く値は取得時刻の違いで説明できた: 24 時間の出来高 (全銘柄 7.9 億 → 7.5 億ドル)、建玉、funding の年率 (BTC +5.5% → +5.3%、ETH +4.8% → +4.6%。90 回の窓が 1 回ぶんずれただけ)。
- API の読み方: `fundingRate` は小数で 1 回あたり、で合っている (上限 0.003 = 0.3%、金利 0.0001 = 0.01% が文書と一致)。年率 = 合計 ÷ 日数 × 365 も合っている。

直した・埋めた点 (2026-12-14)

1. **Group B の手数料の段** (未確認 → 画像を読んで埋めた)。
2. **値幅の決まり** (推測 → API 文書で確認)。
3. **`liquidationFee` 0.025** (推測 → API 文書の注で「率」と確認。2.5%)。`maintMarginPercent`・`requiredMarginPercent` は API 文書が「使わない」としている点を足した。
4. **funding の間隔の内訳**: 769 件は取引を終えた銘柄を含む。取引中の 586 だけの内訳を足した。2 時間の銘柄は取引中には無い。
5. **指数価格の 2 つの記述**: 「Aster Chain の概要が今の姿」という推測を取り下げた。先物の文書は 4 ページとも加重平均で、公開 API の値も加重平均に合う。

残った未確認

- BTC・ETH の最大レバレッジと段ごとの維持証拠金率 (鍵の要る API)。
- 清算手数料を何に掛けるか、実際に引かれる率。「取引ルールのページ」は見つからなかった。
- 清算の判定に、バリデーターの重み付き中央値が別に使われているか。
- Aster Chain が実際に動き出した時刻 (ロードマップは 03-16、告知の投稿は 03-17)。
- Shield Mode の手数料がいまどの方式か。
- 2025-09 の XPL と 2026-11 の流出は、一次情報 (公式の事後報告、X の投稿) を読めていない。報道どうしは食い違っていない。流出の金額・原因は Aster が確認していない。
- DefiLlama が集計を戻した日付、長時間の停止の有無、日本から正規に使えるか。
