# Deribit

確認日: 2026-12-16 (数字は公開 API `https://www.deribit.com/api/v2/public/…` と、公式の API 文書 docs.deribit.com・公式ブログ insights.deribit.com (12-16 の検証で追加) で確かめたもの。サポートのページ support.deribit.com は HTTP 403 で本文を開けず、検索結果の抜粋で読んだところはそう書いてある。確かめられなかったものは「未確認」。実測は 2026-12-16 03:12〜03:16 UTC。BTC-PERPETUAL は約 44,750 で、直前 24 時間は −1.2〜−1.4%。11-04 の終値 約 80,300 から 4 割あまり下げたあとで、12-04 は 1 日で −11.5% (終値 50,483.5 → 44,701)。計算は `scripts/deribit_spec.py`)

## ひとことで

- **暗号資産のオプションの最大手の取引所** (CEX、板方式)。BTC・ETH のオプションが中心で、ほかに無期限先物・期限付き先物・現物がある。**2025-08-14 に Coinbase が買収を完了** (現金 7 億ドル + Coinbase 株 1,100 万株、約 29 億ドルと報道。Deribit の公式ブログの完了の記事は 08-13 付)。2026-10-01 には Coinbase の海外向け無期限 (旧 INTX) が Deribit に移った ([[Coinbase]])。
- BTC・ETH の主力は **インバース型** (証拠金も損益も BTC・ETH 建て)。BTC-PERPETUAL は 1 枚 10 USD。ほかに USDC 建て (リニア) の無期限 161・オプション 2,986 がある。
- 先物の手数料は maker 0.015% / taker 0.035%。オプションは **原資産の 0.03%、ただしオプション価格の 12.5% が上限** (安いオプションほど上限が効く。公式ブログの料率表で確認)。
- funding は **1 時間ごとに積み上がり、1 日 1 回 08:00 UTC に精算**。プレミアムが ±0.025% (8 時間あたり) 以内なら 0 になる。BTC-PERPETUAL の直近 180 日の平均は **年率換算で約 +1.9%** と低く、時間の 23.7% は 0 ちょうど。
- **DVOL (30 日先の予想ボラの指数) と、オプションの建玉・出来高のプット / コールの偏りが鍵なしで読める。** 鍵なしの板と ticker は **IP ごとに 1 秒 1 回 (瞬間 5 回)** と厳しい。
- **日本の居住者は使えない** (公式の「Restricted Jurisdictions」に Japan。検索結果の抜粋で確認)。

## 仕組み

- 板方式の CEX。資産は取引所が預かる。API は JSON-RPC (HTTP と WebSocket) と FIX。鍵なしの公開 API は `https://www.deribit.com/api/v2/public/<メソッド>`。
- 運営は 2025-08-14 から Coinbase の傘下 (The Block ほかの報道。創業者の Jansen 兄弟は退任)。サイトの表示は「Deribit by Coinbase」。
- **銘柄の数** (公開 API `get_instruments`、2026-12-16 03:12 UTC。取引中のもの)

| 決済の通貨 | 全部 | 無期限 | 期限付き先物 | オプション | 先物の組み合わせ | オプションの組み合わせ | 現物 |
|---|---|---|---|---|---|---|---|
| BTC (インバース) | 1,124 | 1 | 11 | 1,032 | 66 | 10 | 4 |
| ETH (インバース) | 862 | 1 | 11 | 768 | 66 | 10 | 6 |
| USDC (リニア) | 3,281 | **161** | 45 | 2,986 | 0 | 40 | 49 |
| USDT | 5 | 0 | 0 | 0 | 0 | 0 | 5 |

  - USDC 建てのオプションの原資産は BTC 632・SOL 558・ETH 498・HYPE 392・XRP 330・TRX 302・AVAX 274。
  - [[Coinbase]] では `drb.coinbase.com` の USDC の先物が 196 件 (うち無期限 151) と書いてある (2026-12-15)。こちらは 12-16 に 206 件 (無期限 161 + 期限付き 45)。**差は銘柄が増えたため** (検証で確認): 12-16 03:19 UTC に `drb.coinbase.com` と `www.deribit.com` の両方を引くと、どちらも 206 件・無期限 161 で同じだった。増えた 10 本は 2026-12-15 11:55 UTC に作られた無期限 (PANW・QCOM・IREN・CRWD・NET・TQQQ・AXTI・SQQQ・NATGAS・COHR。`creation_timestamp`) で、151 + 10 = 161。[[Coinbase]] の数はその前に取ったものと見られる。
- **無期限 (BTC-PERPETUAL)**: インバース型。1 枚 = 10 USD で、損益と証拠金は BTC 建て。最大レバレッジの欄は 50。指数は `btc_usd` (Deribit の指数)。
- **期限付き先物**: BTC・ETH とも 11 本 (12-16 の時点で API の区分は日次 3 本 (16・17・19 日)・週次 2 本 (18DEC26・1JAN27)・月次 6 本 (四半期を含む)、最長 2027-09-24)。満期は 08:00 UTC。受渡価格は **07:30〜08:00 UTC の指数の時間平均 (TWAP)** (サポートのページの抜粋。公式ブログの 2026-06-24 の記事にも「満期の直前 30 分の指数の TWAP」とある)。現金決済。
- **オプション**: ヨーロピアン (満期にだけ行使)、現金決済。正確には、イン・ザ・マネーで終わったオプションはいったん同じ満期の先物に振り替わり、その先物がすぐ現金で決済される (USDC 建ては 2026-04 から、インバース型は 2026-08-01 から。公式ブログ)。損益は現金決済と同じ。インバース型は 1 枚 = 1 BTC (または 1 ETH) で、**値段は BTC 建て** (例: 0.0195 BTC)。満期は BTC で 11 本 (日次・週次・月次・四半期、最長 2027-09-24)。満期の 08:00 UTC に決まる。
- **現物**: 多くの現物は **Coinbase Exchange に回して約定** させている (公式 API 文書)。2026-08-13 に BNB-USDC から順に切り替え始めた (公式ブログ。API 文書が指すサポートのページの題は「18 August 2026」)。回す銘柄は `is_cbe_routed: true` で、12-16 は USDC 建ての現物 49 のうち 44。stETH・USDe・USYC・BUIDL などは Deribit の板のまま。デリバティブは影響を受けない。
- USDC 建ての無期限の多くは **Coinbase の指数** を使う。BTC・ETH・SOL・XRP・HYPE・AVAX・TRX のようにオプションがある銘柄は Deribit の指数のまま (公式 API 文書の INTX 移行の記事)。

## 手数料

公開 API の銘柄情報の欄 (`maker_commission` / `taker_commission`、2026-12-16) と、公式ブログの料率表 (2026-08-01 からの表。2026-10-19 に VIP4〜7 の taker を下げた告知あり) から。公式の手数料のページ (サポート) は本文が 403。

| | maker | taker | ブロック取引 |
|---|---|---|---|
| 無期限・期限付き先物 (BTC・ETH のインバース、USDC のリニアとも) | 0.015% | 0.035% | 0.025% |
| オプション (BTC・ETH) | 原資産の 0.03% | 原資産の 0.03% | 0.03% |
| USDC 建ての日次オプション | **0** (期間限定) | 0.03% | — |

- **オプションの上限ルール**: 1 枚あたりの手数料は「原資産の 0.03%」と「**オプション価格の 12.5%**」の小さい方 (公式ブログの料率表の「Fee cap (% of premium)」12.5。VIP が上がると上限も 10.42%〜4.17% に下がる)。
  - 例: BTC のオプション 1 枚の手数料は 0.0003 BTC。オプションの値段が 0.0024 BTC より安いと 12.5% の上限の方が小さくなる。12-16 の BTC-18DEC26-36000-P (値段 0.0006 BTC) なら、手数料は 0.000075 BTC で済む。
- 組み合わせ (買いと売りを含む) のオプションには割引がある (抜粋。率は未確認)。
- USDC 建ての日次オプションの maker 0 は、**2026-11-05 12:00 UTC から 2027-01-31 まで** の予定 (公式ブログ、2026-11-02。全部の VIP 段で、対象は BTC・ETH・SOL・XRP・HYPE・AVAX・TRX の USDC 建てオプションのうち金曜に満期が来ないもの。インバース型と金曜満期のものは対象外)。API の欄も `BTC_USDC-16DEC26-40000-C` で maker 0・taker 0.0003 だった。
- **オプションの行使の手数料** (満期にイン・ザ・マネーで終わったときの手数料、delivery fee) は、あることは公式ブログで確認 (VIP7 は免除)。率は **未確認** (Coinbase Prime の説明に「日次オプションはかからない」とあるが本文は読んでいない)。他社 (Bybit・Gate) の 0.015%・上限 12.5% と同じかどうかも未確認。
- funding には手数料がかからない (サポートのページの抜粋)。
- **取引高による段** (公式ブログの料率表、2026-08-01 から。取引高は直近 30 日、単位は bp = 0.01%。VIP4〜7 の先物の taker は 2026-10-19 からの値)

| 段 | 条件 (どちらか) | 先物・無期限 maker / taker | オプション maker / taker | オプションの上限 (価格の %) | 現物 maker / taker |
|---|---|---|---|---|---|
| Standard | なし | 1.5 / 3.5 | 3 / 3 | 12.5 | 2 / 5 |
| VIP1 | USDC の証拠金 10 万ドル、または全体 25 万ドル | 0 / 3 | 2.5 / 2.5 | 10.42 | 1.75 / 4 |
| VIP2 | 先物かオプションで 1 億ドル | 0 / 2.5 | 2 / 2 | 8.33 | 1 / 3.5 |
| VIP3 | 5 億ドル | 0 / 2 | 1.75 / 1.75 | 7.29 | 0.5 / 3.25 |
| VIP4 | 10 億ドル | −0.2 / 1.75 | 1.5 / 1.5 | 6.25 | 0 / 2.75 |
| VIP5 | 15 億ドル | −0.3 / 1.5 | 1 / 1 | 4.17 | 0 / 2.5 |
| VIP6 | 30 億ドル | −0.4 / 1.4 | 1 / 1 | 4.17 | 0 / 2 |
| VIP7 | 150 億ドル (自己勘定だけ) | −0.4 / 1.4 | 1 / 1 | 4.17 | 0 / 2 |

  - 表は画像で載っている (2026-07-27 の画面写し)。いまのサポートの手数料のページと同じかは、本文が読めず **未確認**。マイナスの maker はリベート。ブロック取引は Standard が先物 2.5・オプション 3 で、段ごとに割り引く。
  - 同じ記事で、2026-08-01 から日次・週次の先物の手数料の差をなくし、先物のスプレッドの maker リベートを 0 にした。
- ほかの場との比較は [[手数料の比較]]。

## 最小注文単位と刻み

公開 API `get_instrument` の実値 (2026-12-16)。

| 銘柄 | 1 枚 | 価格の刻み | 最小数量 | 決済の通貨 |
|---|---|---|---|---|
| BTC-PERPETUAL | 10 USD | 0.5 USD | 10 USD (1 枚) | BTC |
| ETH-PERPETUAL | 1 USD | 0.05 USD | 1 USD | ETH |
| BTC-24SEP27 (期限付き) | 10 USD | **2.5 USD** | 10 USD | BTC |
| ETH-24SEP27 (期限付き) | 1 USD | 0.25 USD | 1 USD | ETH |
| BTC_USDC-PERPETUAL | 0.0001 BTC | 0.1 USDC | 0.0001 BTC | USDC |
| ETH_USDC-PERPETUAL | 0.0001 ETH | 0.01 USDC | 0.0001 ETH | USDC |
| SOL_USDC-PERPETUAL | 0.001 SOL | 0.001 USDC | 0.001 SOL | USDC |
| BTC のオプション (インバース) | 1 BTC | **0.0001 BTC** (値段 0.005 BTC 超は 0.0005 BTC) | 0.1 BTC | BTC |
| ETH のオプション (インバース) | 1 ETH | 0.0001 ETH (0.005 ETH 超は 0.0005 ETH) | 1 ETH | ETH |
| BTC の USDC 建てオプション | 1 BTC | 5 USDC (3,000 USDC 超は 20 USDC) | 0.01 BTC | USDC |

- **インバース型の数量は USD 建て** で、BTC-PERPETUAL の `amount` は「USD の額」(10 の倍数) になる。BTC の枚数ではない。取り違えやすい。
- オプションの刻み 0.0001 BTC は、BTC 44,750 USD で約 4.5 USD。安いオプションでは 1 刻みが値段の数十 % になる (下の「bot で使うときの注意」)。
- 刻みは段になっている (`tick_size_steps`)。固定で持たず API から読む。

## API のレート制限

公式の API 文書 (Rate Limits、API Usage Policy)。

- **クレジット方式**: 呼び出しごとにクレジットを使い、毎秒決まった量が戻る (漏れるバケツ)。サブアカウントごとに別の枠。尽きると `too_many_requests` (code 10028) が返り、**接続 (セッション) を切られる**。
- 売買以外の呼び出し (既定): 1 回 500 クレジット、上限 50,000、毎秒 10,000 戻る = **1 秒 20 回・瞬間 100 回**。
- 売買の呼び出し (`private/buy`・`sell`・`cancel` など): 直近 7 日の取引高で段が決まり、1 時間ごとに見直す。

| 段 | 7 日の取引高 | 1 秒あたり | 瞬間 |
|---|---|---|---|
| Tier 1 | 2,500 万 USD 超 | 30 回 | 100 回 |
| Tier 2 | 500 万 USD 超 | 20 回 | 50 回 |
| Tier 3 | 100 万 USD 超 | 10 回 | 30 回 |
| Tier 4 | 100 万 USD まで | **5 回** | 20 回 |

- 別枠の呼び出し:
  - `public/ticker`・`public/get_order_book`・`public/get_order_book_by_instrument_id` は **3 つ合わせて 1 秒 1 回・瞬間 5 回** (既定の枠とも両方で数える)。**鍵なしは IP ごと、鍵ありはサブアカウントごと。**
  - `public/get_instruments` は 1 秒 1 回・瞬間 50 回。`subscribe` は約 3.3 回 / 秒・瞬間 10 回 (1 回の subscribe で 500 チャネルまで)。
- **実測**: 鍵なしで `get_order_book` を 1 秒に約 6 回続けて呼んだら、6〜7 回目で **HTTP 429** が返った (2026-12-16 03:13 UTC)。1 秒に 1 回へ落とすと通った。上の「1 秒 1 回・瞬間 5 回」と合う。
- 鍵なしの呼び出しの数字の上限は公開されていない。**鍵なしの方が IP を締め出されやすい** と公式にある (相手に連絡できないため)。エラーを出し続けることも締め出しの理由になる。
- 板・ticker は REST で繰り返し読まず、WebSocket の `book.<銘柄>.<間隔>`・`ticker.<銘柄>.<間隔>` を購読するよう公式が勧めている。
- 注文数と約定量の比 (OTV) を見ている。目安は **約定 1 BTC あたり 1 万回の板の変更** (ETH は 1,000) を超えると「高い」。約定量は自分が maker の約定だけを数え、商品の群と通貨ごとに見る。IOC / FOK の取り消しは 2 回と数える。
- Web の画面を開いているだけでも同じ枠を使う (公式)。bot と同じサブアカウントで画面を開きっぱなしにしない。

## funding (無期限)

- **積み上げと精算**: funding は常に (連続して) 「その日の実現損益」に積み上げ、**毎日 08:00 UTC の精算で現金に動かす** (公式 API 文書の INTX 移行の記事。「ミリ秒ごと」はサポートのページの抜粋)。公表する率は「8 時間あたり」の形。
- **式** (サポートの Funding Specifications の抜粋): プレミアム率 = (マーク価格 − 指数) / 指数。funding = max(0.025%, プレミアム率) + min(−0.025%, プレミアム率)。つまり **プレミアムが ±0.025% 以内なら 0**、外に出た分だけが funding になる。Binance などにある「金利 0.01% / 8 時間」の項は無い。
  - 上限下限は BTC が ±0.5%、ETH が ±1% (8 時間あたり。旧い方のサポートのページの抜粋)。新しい方のページには 2026-09-24 09:00 UTC からの値として ±0.025% の範囲だけが出ており、上限がいまも同じかは **未確認**。API 文書には `get_instruments` に `extended=true` を付けると不感帯 (`perpetual_dempener`) と上限 (`perpetual_max_funding`) の欄が出るとあるが、12-16 に本番で試すと BTC・ETH・USDC の無期限のどれも欄が返らなかった。
  - Deribit の 2019 年ごろの記事には「±0.05% 以内なら 0」とある。いまは ±0.025% (抜粋による)。
- 履歴は `public/get_funding_rate_history` で鍵なしで読める。**1 時間ごとの行** で、`interest_1h` (その 1 時間の率) と `interest_8h` がある。`interest_8h` は文書に説明が無いが、直近 5 日で試すと **`interest_1h` の直近 8 本の合計とほぼ一致** した (ずれは 3% 以内。説明としては **推測**)。下は `interest_1h` で集計した。
- いまの率は `public/ticker` の `current_funding` と `funding_8h`。

**実績** (BTC-PERPETUAL、2026-06-19 04:00〜12-16 03:00 UTC の 4,320 時間)

| | 値 |
|---|---|
| 1 時間の平均 | +0.0002% (8 時間換算 +0.0018%、年率換算 約 +1.9%) |
| 1 時間の最大 / 最小 | +0.0101% / **−0.0324%** |
| マイナスの時間の割合 | 10.8% |
| 0 ちょうどの時間の割合 | **23.7%** (±0.025% の不感帯) |
| 1 日の合計の最大 / 最小 | +0.0586% / **−0.2687%** |
| マイナスの日の割合 | 16.6% |

月ごとの年率換算: 6 月 (19 日から) +0.8%、7 月 +4.6%、8 月 +3.9%、9 月 +3.9%、10 月 +4.9%、11 月 +1.5%、**12 月 (16 日まで) −15.6%**。

- 取得時 (03:12 UTC) の `current_funding` は −0.030%、`funding_8h` は −0.022% で、売り手が受け取る側だった (大きく下げたあと)。
- 同じ時期の [[Binance]] の BTCUSDT (平均 +0.0054% / 8 時間、マイナス 6.4%、06-23〜12-06) より、**平らで、マイナスに振れやすい**。不感帯があるのと、金利の項が無いため。ほかの場との比較は [[fundingの比較]]。
- [[Coinbase]] には「指数との差が ±0.025% 以内なら 0」「1 日 1 回 08:00 UTC に精算」の原文が **未確認** と書いてあるが、08:00 UTC の精算と 8 時間あたりの表示は公式 API 文書 (INTX 移行の記事) で確認できた。±0.025% はサポートのページの抜粋での確認 (本文は 403)。

## 清算

- **少しずつ清算する** (サポートのページと Deribit の旧い解説の抜粋): 維持証拠金が証拠金残高を超えると、維持証拠金率を 100% 未満へ戻せる分だけ建玉の一部を清算し、戻ったらそこで止める。ポートフォリオ証拠金では無期限・先物でのデルタのヘッジも清算に含まれる。
- **USDC 建ての無期限** は、清算の建玉を順に (1) LSP (Deribit が指名した引き受け手のアカウント) に移す → (2) ADL (反対側の利益の出ている建玉と強制的に相殺) → (3) 板での通常の清算、で処理する (公式 API 文書の LSP の記事)。
  - **オプションのある通貨の無期限は ADL の対象外**。インバース型の無期限 (BTC-PERPETUAL など)・期限付き先物・オプションは LSP も ADL も対象外。
- 清算の手数料: **2026-08-01 から全商品で 1%** (公式ブログの新しい料率表の記事。LSP の導入のため)。銘柄情報の欄 `max_liquidation_commission` も先物・無期限とも 0.01 (1%) で合う (API 文書の説明は「清算の約定の手数料の上限」)。旧い解説の「固定 0.30%、保険基金に入る」は古い。手数料の行き先がいまも保険基金かは **未確認** ([[Coinbase]] で未確認とされている同じ欄は、これで意味が分かった)。
- 保険基金はあり、尽きたら利益の出た側で損失を分けあう (旧い解説)。いまの仕組みと残高の読み方は **未確認**。
- 無期限の約定値は「指数 + (気配の中値 − 指数) の 1 分 EMA の ±1.5%」と「指数の ±5%」の範囲に制限される (旧い方のサポートのページの抜粋)。

## 既知の障害・事故

| 日付 | 何が起きたか | 出典 |
|---|---|---|
| 2019-10-31 21:00 UTC ごろ | **指数の計算の誤りで BTC の先物が一瞬 15% ほど急落し、誤った清算が起きた**。指数の元の 1 つ (LMAX) がメンテナンスで 0 を返し、Coinbase の板の不具合で 2 つめの 0 が加わって、外れ値の除外が効かなかった。取引は巻き戻さず、**会社のお金で 130 万ドルあまり (約 150 BTC) を補填** | 創業者の手紙、報道 |
| 2020-03-12 | BTC が 1 日で約 40% 下げ、清算が連鎖した (事故ではなく相場の急変) | Deribit の解説 |
| 2022-11-01 深夜 (UTC) | **ホットウォレットから約 2,800 万ドルが流出** (BTC 約 691 と ETH・USDC。盗まれた USDC はすぐ ETH に替えられたので、ETH の量は出典で違う)。出金を止め、会社の準備金で補填。ユーザーの資金の約 99% はコールドウォレットで無事。11-02 にホットウォレットを Fireblocks に移し、入金アドレスを作り直した。原因は秘密鍵の漏れ (CertiK) | 公式ブログ (2022-11-07)、報道、CertiK |
| 2026-01-13 / 02-10 / 02-27 / 03-23 | 板・約定のデータの配信が 40 分〜3 時間止まった (データ会社 Coin Metrics の障害記録。Deribit の公式の記録は読んでいない) | 障害の集約サイト |
| **2026-11-20 16:09〜22:21 UTC** | **売買が 2 回止まった** (公式の事故報告、11-22)。1 回目は 16:09〜16:34 (25 分)。2 回目は 19:13 に止まり、いったん戻そうとして 19:35 に再び自動停止。中枢を再起動してデータベースを同期し直し、21:25 に寄り付き前、21:30 ごろ BTC・ETH から制限つきで再開、**全部のデリバティブが戻ったのは 22:21**、残りの現物は 23:13。止めている間は API も残高も読めなかった。原因は内部のメッセージの仕組みの過負荷で、リスクの確認が止まり自動停止が働いた (セキュリティの事故ではない)。報道の「16:17〜16:36、19 分」はステータスページの 1 回目の掲示の時刻。この日の BTC は安値 55,000 まで下げた日 | 公式ブログ、報道 |

- [[Coinbase]] には、同じ 2026-11-20 を Coinbase のステータスページの記録で「16:30〜22:32 UTC、デリバティブの売買が遅い」と書いてある。Deribit の公式の事故報告 (上の表) では 1 回目の停止 16:09 から全部のデリバティブの再開 22:21 までなので、**[[Coinbase]] の時刻は 2 回の停止を通した期間とほぼ合う** (Coinbase 側の掲示が十数分遅れて始まり、少しあとに閉じた)。前の版のこのページの「19 分だけ止まった」は 1 回目だけを見た報道によるもので、短すぎた。公式の報告では Coinbase Global Derivatives の利用者も同じく売買できず、再開のあとも一時的な制限でポートフォリオが読めない人がいた。

## 利用できる国

- 公式の「Restricted Jurisdictions」(本文は 403。検索結果の抜粋) に **Japan と United States** がある。抜粋にはほかに United Kingdom・United Arab Emirates・Panama・Puerto Rico・イラク・北朝鮮・リビア・ミャンマー・シリア・ウクライナの制裁地域が見えた。抜粋は途中で切れており、全部の一覧は **未確認** (第三者のサイトは Canada も入れている)。
- 日本の居住者は使えない。[[国の違い]]・[[通貨の違い]] と同じ結論 (どちらも抜粋での確認で、本文はまだ誰も開けていない)。
- 公開 API (価格・板・funding・DVOL) は国に関係なく鍵なしで読めた (日本以外の手元から読んだわけではないので、地域での遮断の有無は未確認)。データとして読むのと、口座を作って売買するのは別。
- 2021-01-29 の利用規約の改定の告知 (公式ブログ) には、市場データとそこから作ったデータは「個人の利用だけ。許可なく集めて配る・公開することはできない」(4.6 条) とある。いまの規約の文言は読んでおらず **未確認**。データを取り込んで外に出すときは気にしておく。

## bot で使うときの注意

- **データの取り元として使える。** 口座が無くても、次のものが鍵なしで読める。
  - **DVOL** (`public/get_volatility_index_data`、`currency=BTC|ETH`、`resolution=1D` など): 30 日先の予想ボラの指数 (VIX をまねた作り)。2026-12-16 00:00 UTC の日足で **BTC 71.9 / ETH 74.8**。直近 1 年の BTC は平均 44.2・中央値 40.6 (終値)、最低 33.1 (2026-09-17)・**最高 139.3 (2026-12-04、BTC が 1 日で −11.5% の日)** (最低・最高は日中の値。終値では 33.6・132.2)。ETH は平均 59.9・最低 44.7 (08-17、日中)・最高 135.4 (12-04、日中。終値では 127.4)。
  - 実現ボラ (`public/get_historical_volatility`): 03:00 台で BTC 94.3・ETH 93.6。いまは DVOL の方が実現ボラより低い (急落のあとで、過去の振れが大きく残っているため)。
  - **プット / コール** (`public/get_book_summary_by_currency?kind=option`、全銘柄の建玉と 24 時間の出来高):

| 2026-12-16 03:15 UTC | 建玉 コール | 建玉 プット | 建玉の P/C | 出来高の P/C | 建玉のいちばん多い満期 |
|---|---|---|---|---|---|
| BTC (単位 BTC) | 269,131 | 219,627 | 0.82 | **1.36** | 25DEC26 (全体の 43%) |
| ETH (単位 ETH) | 1,162,872 | 667,554 | 0.57 | 1.10 | 25DEC26 (44%) |

    建玉はコールが多いが、この 24 時間の売買はプットの方が多かった (下げ相場で守りの買いか、とは読めるが、売り買いの向きはこの数字からは分からない)。
  - funding (1 時間ごと)、指数、無期限・先物の足 (`public/get_tradingview_chart_data`)。
- **オプションの板は、満期が近く安いものほど薄く、幅が広い** (2026-12-16 03:15 UTC、BTC 約 44,750。幅は「売り気配 − 買い気配」÷ マーク価格)。

| 銘柄 | 残り | 値段 (BTC) | 幅 | 最良気配の枚数 (買い / 売り) |
|---|---|---|---|---|
| BTC-16DEC26-45000-C (ほぼ ATM) | 約 5 時間 | 0.0035 | **14%** | 2.1 / 15.4 |
| BTC-18DEC26-45000-P (ほぼ ATM) | 約 2 日 | 0.0256 | 3.9% | 24.8 / 17.4 |
| BTC-18DEC26-36000-P (2 割下) | 約 2 日 | 0.0006 | **50%** (気配が 3 刻み違う) | 7.9 / 15.1 |
| BTC-1JAN27-45000-P (ほぼ ATM) | 約 16 日 | 0.0602 | 2.5% | 50.9 / 45.8 |
| BTC-1JAN27-35000-P (2 割下) | 約 16 日 | 0.0094 | 10.6% | 98.2 / 107.2 |
| BTC-24SEP27-45000-P (ほぼ ATM) | 約 9 か月 | 0.2009 | 1.2% | 10.6 / 10.7 |

  - 板の上 20 本の合計は、どれも片側 150〜430 BTC ほど。BTC のオプション 1,032 銘柄のうち、買い・売りの両方の気配があったのは 963 (残りは片側だけ。どちらも無い銘柄は 0)。ETH は 768 のうち 722。
  - 安いオプションは **1 刻み (0.0001 BTC) が値段の数割** になる。成行で入って出るだけで値段の半分ほどを失いうる。
  - 比べて BTC-PERPETUAL は気配の幅 0.5 USD (1 刻み)、±0.1% 以内に片側 90〜150 万 USD、±0.5% 以内に 1,300〜2,000 万 USD (2 回測った幅)。
- **インバース型は損益が BTC 建て。** BTC-PERPETUAL で USD 建ての損益を固定したつもりでも、証拠金の BTC の値動きが乗る。USD で考えるなら USDC 建ての銘柄を使う。
- **板と ticker を REST で回し読みしない。** 鍵なしは IP ごとに 1 秒 1 回で、超えると 429、続けると IP の締め出し。たくさんの銘柄を見るなら `get_book_summary_by_currency` (1 回で全銘柄の気配・マーク・建玉) か WebSocket の購読にする。
- funding は不感帯があるので、**小さな値差では 0 になる**。他の場との funding の差を取る話は [[fundingの比較]] の数字と、この「23.7% は 0」を合わせて考える。
- 満期の 08:00 UTC 前後 (07:30〜08:00 の指数の平均で決まる) と、毎日 08:00 UTC の精算は、値段と証拠金が動く時間。
- 2026-10-01 からは旧 Coinbase INTX の無期限も同じ板に乗っている。`drb.coinbase.com` と `www.deribit.com` は同じ形の API ([[Coinbase]])。

## 出典

すべて 2026-12-16 に確認。

- 公開 API (計算は `scripts/deribit_spec.py`):
  - 銘柄・刻み・料率の欄: https://www.deribit.com/api/v2/public/get_instruments?currency=BTC&expired=false 、 https://www.deribit.com/api/v2/public/get_instrument?instrument_name=BTC-PERPETUAL
  - funding: https://www.deribit.com/api/v2/public/get_funding_rate_history?instrument_name=BTC-PERPETUAL&start_timestamp=…&end_timestamp=… 、 https://www.deribit.com/api/v2/public/ticker?instrument_name=BTC-PERPETUAL
  - DVOL と実現ボラ: https://www.deribit.com/api/v2/public/get_volatility_index_data?currency=BTC&resolution=1D&start_timestamp=…&end_timestamp=… 、 https://www.deribit.com/api/v2/public/get_historical_volatility?currency=BTC
  - プット / コール: https://www.deribit.com/api/v2/public/get_book_summary_by_currency?currency=BTC&kind=option
  - 板: https://www.deribit.com/api/v2/public/get_order_book?instrument_name=BTC-PERPETUAL&depth=1000
  - 足: https://www.deribit.com/api/v2/public/get_tradingview_chart_data?instrument_name=BTC-PERPETUAL&resolution=1D&start_timestamp=…&end_timestamp=…
- 公式の API 文書 (原文の Markdown を読んだ):
  - レート制限: https://docs.deribit.com/articles/rate-limits.md
  - API の使い方の方針 (OTV、鍵なしの扱い): https://docs.deribit.com/articles/api-usage-policy.md
  - LSP と ADL: https://docs.deribit.com/articles/lsp-api-guide.md
  - INTX からの移行 (08:00 UTC の精算、funding の積み上げ、指数): https://docs.deribit.com/articles/intx-api-migration.md
  - 現物の Coinbase への回送: https://docs.deribit.com/articles/spot-trading-venues.md
  - funding の履歴の口: https://docs.deribit.com/api-reference/market-data/public-get_funding_rate_history.md
  - DVOL の口: https://docs.deribit.com/articles/options-data-collection-best-practices.md
- サポートのページ (**本文は HTTP 403 で読めず、検索結果の抜粋で確認**):
  - 手数料: https://support.deribit.com/hc/en-us/articles/25944746248989
  - funding の仕様: https://support.deribit.com/hc/en-us/articles/31424939178397-Funding-Specifications
  - インバース型の無期限: https://support.deribit.com/hc/en-us/articles/31424954847133-Inverse-Perpetual
  - 清算: https://support.deribit.com/hc/en-us/articles/25944769313309
  - 使えない国: https://support.deribit.com/hc/en-us/articles/25944487427741-Restricted-Jurisdictions
- 公式ブログ (Deribit Insights。2026-12-16 の検証で本文を読んだ):
  - 料率表 (2026-08-01 から、清算の手数料 1%): https://insights.deribit.com/exchange-updates/new-fee-schedule-on-deribit/
  - VIP4〜7 の taker の引き下げ (2026-10-19 から): https://insights.deribit.com/exchange-updates/new-fee-tier-on-perpetuals-and-futures/
  - USDC 建て日次オプションの maker 0: https://insights.deribit.com/exchange-updates/0-bps-maker-fees-on-linear-daily-options/
  - オプションの受渡の変更 (先物への振り替え、30 分の TWAP): https://insights.deribit.com/exchange-updates/change-to-inverse-option-delivery-process/
  - 現物の Coinbase Exchange への回送の始まり: https://insights.deribit.com/exchange-updates/spot-routing-on-deribit-access-to-coinbase-exchange-liquidity/
  - USDC 建て無期限の刻みの変更 (2026-08-18): https://insights.deribit.com/exchange-updates/contract-specifications-change-for-linear-usdc-perpetuals/
  - 2026-11-20 の事故報告: https://insights.deribit.com/exchange-updates/a-postmortem-of-our-november-20-2026-derivatives-trading-outage/
  - 2022-11-01 の事故報告: https://insights.deribit.com/exchange-updates/1-november-incident-report-and-next-steps/
  - 買収の完了: https://insights.deribit.com/exchange-updates/deribit-joins-coinbase-unlocking-the-future-of-global-crypto-derivatives/
  - 利用規約の改定 (市場データの扱い、2021): https://insights.deribit.com/exchange-updates/deribit-updates-terms-of-service-as-of-29-january-2021/
- 旧い解説: https://medium.com/deribitofficial/perpetual-swap-funding-c01a5c7ce719 、 https://medium.com/deribitofficial/deribit-general-user-information-8d7d0235b68a 、 DVOL: https://medium.com/deribitofficial/dvol-deribit-implied-volatility-index-72bda8b22ce6
- 第三者の手数料の解説 (12.5% の上限): https://coincodecap.com/deribit-review 、 Coinbase Prime の説明 (行使の手数料): https://help.coinbase.com/en/prime/derivatives/fees-on-global-derivatives (本文は読んでいない)
- 買収: https://www.theblock.co/post/366957/coinbase-completes-2-9-billion-cash-and-stock-acquisition-of-deribit 、 https://www.bloomberg.com/news/articles/2025-05-08/coinbase-buys-crypto-options-exchange-deribit-for-2-9-billion
- 2019-10-31: https://insights.deribit.com/exchange-updates/deribit-flash-crash-a-letter-from-the-founders/ 、 https://insights.deribit.com/market-research/rollback-or-reimbursement-an-analysis/ 、 https://www.financemagnates.com/cryptocurrency/news/deribit-reimbursed-1-3m-in-user-losses-following-flash-crash/
- 2020-03-12: https://insights.deribit.com/exchange-updates/march-market-crash/
- 2022-11-01: https://www.theblock.co/post/182048/crypto-exchange-deribit-loses-28-million-in-hack 、 https://www.certik.com/blog/deribit-incident-analysis 、 https://therecord.media/28-million-stolen-from-cryptocurrency-platform-deribit/
- 2026 のデータ配信の障害: https://isdown.app/status/coin-metrics/incidents/510795-data-outage-at-deribit ほか (Coin Metrics の記録の集約)
- 2026-11-20: https://crypto.news/deribit-trading-outage-nov-20/ 、 https://coinalertnews.com/news/2026/11/21/deribit-outage-halts-trading

## 検証

検証日: 2026-12-16。書いた担当とは別の担当が、公開 API を別のスクリプトで取り直し (2026-12-16 03:19〜03:25 UTC)、docs.deribit.com の原文の Markdown 7 本と公式ブログ (insights.deribit.com) の記事、報道を開いて照合した。

**照合した 58 件のうち 48 件が一致。直した・書き足したのは 10 件。**

- 一致: 銘柄の数の表 (4 通貨 × 7 種類、USDC のオプションの原資産 7 つ)、刻み・最小・料率の表 (10 銘柄)、`max_leverage` 50・`max_liquidation_commission` 0.01・指数 `btc_usd`、オプションの刻みの段 (0.005 超で 0.0005)、funding の実績 (平均 +0.0002% / 時・年率 +1.9%、最大 +0.0101%・最小 −0.0324%、マイナス 10.8%、0 ちょうど 23.7%、1 日の最大 +0.0586%・最小 −0.2687%、マイナスの日 16.6%、月ごとの年率 7 つ)、DVOL (12-16 の BTC 71.9・ETH 74.8、平均・中央値、最低・最高とその日付)、実現ボラ (94.3・93.6)、プット / コール (建玉・出来高の比、いちばん多い満期と割合、両側の気配のある銘柄 963・722)、12-04 の −11.5% (50,483.5 → 44,701)、11-20 の安値 55,000、レート制限 (既定 500 / 50,000 / 10,000、売買の 4 段、ticker・板の別枠と IP ごと、`get_instruments`・`subscribe` の枠、10028 で切断、画面も枠を使う)、API の使い方の方針 (OTV 1 万 / 1,000、IOC・FOK は 2 回、鍵なしは IP 締め出しされやすい、エラーの出し続けも締め出しの理由、WebSocket を勧める)、LSP → ADL → 板の順と対象外の範囲、INTX 移行 (2026-10-01、08:00 UTC の精算、8 時間あたりの表示、オプションのある 7 銘柄は Deribit の指数)、オプション手数料の 12.5% の上限 (公式ブログの料率表で原文を確認)、満期の 30 分の TWAP、2019-10-31 (21:00 UTC ごろ、LMAX と Coinbase の 2 つの 0、150 BTC・130 万ドルを会社が補填)、2020-03-12 の約 40%、2022-11-01 (公式の事故報告で 2,800 万ドル・99% はコールド・Fireblocks を確認)、買収の条件 (現金 7 億ドル + 1,100 万株)。
- 直した:
  1. **2026-11-20 の障害**: 「16:17〜16:36 の 19 分、原因は非公表」→ 公式の事故報告 (11-22) で、16:09〜16:34 と 19:13〜22:21 (現物は 23:13) の 2 回、原因はメッセージの仕組みの過負荷。[[Coinbase]] との食い違いの注記も、Coinbase 側の 16:30〜22:32 が 2 回を通した期間と合う、に書き直した。
  2. **USDC 建て先物の件数の食い違い**: 「増えたかホストの差か、未確認」→ 12-15 11:55 UTC に無期限 10 本が増えたためと確認 (両ホストとも 12-16 は 206・161 で同じ)。
  3. USDC 建て日次オプションの maker 0 の始まり: 2026-11-10 → **2026-11-05 12:00 UTC** (公式ブログ)。対象 (金曜満期は除く、7 銘柄) を書き足した。
  4. 清算の手数料: 「1% の欄の意味は未確認」→ 2026-08-01 から全商品 1% と公式ブログで確認。旧い 0.30% は古い。
  5. 取引高の段の表: 「未確認」→ 公式ブログの料率表 (画像) から書き足した (サポートのページと同じかは未確認)。
  6. 現物の回送の始まり: 2026-08-18 → 2026-08-13 から順に (公式ブログ)。回送中の銘柄数 (44 / 49) を足した。
  7. 冒頭の「11-05 の約 80,300」→ 11-04 の終値 (80,336.5)。11-05 の終値は 75,488.5。
  8. 期限付き先物の内訳: 「日次 4 本」→ API の区分は日次 3・週次 2・月次 6。
  9. `interest_8h` と 1 時間 8 本の合計のずれ: 2% 以内 → 3% 以内 (取り直すと最大 2.8%)。DVOL の最低・最高は日中の値と明記。
  10. OTV の「BTC 1 枚」→「約定 1 BTC あたり、自分が maker の約定だけ」。funding の「ミリ秒ごと」は API 文書では「連続して」なので出どころを分けた。行使の手数料はあること自体は確認 (率は未確認)。オプションが先物に振り替わってから現金になる受渡の仕組み、市場データの利用規約の注意を書き足した。
- 未確認のまま: support.deribit.com は今回も HTTP 403 で本文を開けず (別の経路では読んでいない)、**funding の式と ±0.025% の不感帯・上限 (BTC ±0.5%・ETH ±1%)、少しずつ清算する仕組み、使えない国の一覧 (Japan・United States ほか)、組み合わせの割引の率、行使の手数料の率** は検索結果の抜粋のまま。API 文書にある `extended=true` の不感帯・上限の欄は本番で返らず、ここからも確かめられなかった (1 時間の 23.7% が 0 ちょうどなのは不感帯の説明と合う)。Medium の旧い解説 (403)、Bloomberg、isdown.app (403)、Coinbase Prime の説明は開いていない。鍵なしの 429 の実測はやり直していない (締め出しを避けるため)。板の厚み・オプションの気配の表は 1 回の取得で、測り直していない。
- 公開してよいかの点検: bot の戦略・パラメータ・成績、鍵、サーバーの情報、個人の情報、売買の推奨、仕様の穴を突く話は無かった。
