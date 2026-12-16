# USDS と DAI (Sky。旧 MakerDAO。sUSDS・sDAI も含む)

確認日: 2026-12-16 (実測値は 2026-12-16 03:14〜03:40 UTC ごろに取得。日本時間では 12:14〜12:40。取得時の相場は BTC が 44,800 ドル前後で、24 時間の幅は 43,675〜46,185 ドル。Ethereum はブロック 26,640,128 前後)。スクリプトは `scripts/usds_fdusd_pages.py`

## ひとことで

- **DAI と USDS は同じ仕組み (Sky、旧 MakerDAO) の新旧 2 つの名前。** コントラクトでいつでも 1:1 で行き来できる。流通は USDS 44.1 億・DAI 35.7 億ドル (DefiLlama、2026-12-16)。USDS は 2026-04 の 89.5 億から **半分に減った**。
- **誰でも USDC と 1:1 で換えられる交換所 (PSM) がある。** 手数料はオンチェーンの値で 0 (`tin`・`tout` = 0、実測)。換えられる量は PSM が持つ USDC (いま 33.3 億ドル) まで。この口が、USDS・DAI の値段を 1 ドルに縛っている。
- **預けると利息がつく。** sUSDS の利率 (Sky Savings Rate、SSR) はいま **年 3.80%**、sDAI の利率 (DSR) は **年 1.25%** (コントラクトの値、実測)。SKY の保有者の投票で決まり、2024-12 の 12.5% から下がり続けた。USDS の 7 割 (約 31 億ドル) が sUSDS に入っている。
- **平時のずれはとても小さい。** 直近 90 日の CoinGecko の 1 時間ごとの値で USDS は平均 −0.01%、DAI は +0.00%。大きく外れたのは 2020-03 (DAI が上に 1.126) と 2023-03 (USDC と一緒に 0.858) (実測)。
- **取引所の板は薄い。** Binance の USDSUSDT は 1 日 約 11 万ドル、Coinbase の DAI-USD は廃止。主な場はオンチェーン (PSM と Uniswap・Curve の池)。

ほかのステーブルコインとの横並び (規制、凍結の実績、発行量の順位) は [[ステーブルコインの比較]]、sUSDS を「預けたもの」として見た比べ (交換比率の伸び、止める権限) は [[ラップトークンの比較]] にある。ここでは USDS・DAI そのものを深掘りする。

## 何のための通貨か

- **運営:** Sky のコントラクト群。中身の変更 (利率、担保の種類、上限) は SKY (旧 MKR) の保有者の投票 (executive vote) で決まり、決まってから実行までに待ち時間 (GSM の遅延) がある。[[ステーブルコインの比較]]
- **USDS と DAI:** USDS は 2024-09 に始まった新しい名前のトークン。変換のコントラクト (`DaiUsds`、`0x3225737a9Bbb6473CB4a45b7244ACa2BeFdB276A`) に `daiToUsds`・`usdsToDai` があり、両方向に 1:1 で換えられる (Sourcify の関数一覧、実測)。中身 (担保と借り手) は共通。

### 裏付けの中身

- **作り方は担保型。** 暗号資産や RWA (国債などのトークン) を担保に借りる形で USDS・DAI が生まれる。加えて PSM が USDC を受け取って USDS・DAI を出す。
- **USDC への依存が大きい。** PSM の USDC の置き場 (`pocket`、`0x3730…7341`) の残高は **33.28 億ドル** (USDC コントラクトの `balanceOf`、実測)。USDS と DAI の流通の合計 79.9 億ドル (DefiLlama) の約 4 割にあたる。USDC が外れれば USDS・DAI も外れる (2023-03、下の表)。
- **残りの中身** (暗号資産担保の貸付、RWA、Spark などへの割り当て) の金額の内訳は **未確認** (公開 API で取れる場所を見つけていない)。
- **数え方の差:** DAI のコントラクトの `totalSupply` は 42.06 億で、DefiLlama の 35.73 億より 6.3 億多い。PSM が前もって作っておく DAI (上限 `buf` = 8 億) などを DefiLlama が流通から外していると見る (推測)。USDS は `totalSupply` 44.08 億で、DefiLlama (44.13 億) と合う。

### 償還の手順と誰ができるか

| 道 | 誰が | 手順 | 手数料 | 量の上限 |
|---|---|---|---|---|
| PSM (LitePSM、DAI-USDC) | **誰でも** (`sellGem`・`buyGem` に制限が無い) | USDC → DAI は `sellGem`、DAI → USDC は `buyGem` | `tin` = 0・`tout` = 0 (実測)。決まった相手だけの `…NoFee` という関数もある | DAI → USDC は手元の USDC (33.28 億) まで。USDC → DAI は前もって作った DAI (`buf` 8 億、使った分は `fill` で補充) まで |
| USDS-USDC の PSM | 誰でも (Sky の文書は「LitePSMWrapper-USDS-USDC」と書く) | DAI の PSM を USDS で包んだもの | 公式文書は「手数料はいま無効。将来変わりうる」 | 上と同じ USDC を使う (推測) |
| DAI ⇔ USDS | 誰でも | `DaiUsds` の `daiToUsds`・`usdsToDai` | 無し | 無し |
| 担保の借り手 | 担保を預けた人 | USDS・DAI を返して担保を引き出す | — | 自分の借りた分 |

- 出典: [Sky の開発者文書 (LitePSM)](https://developers.skyeco.com/protocol/liquidity/litepsm)、[Spark の文書](https://docs.spark.fi/dev/integration-guides/litepsm/how-it-works)。関数の誰でも呼べる/呼べないは Sourcify に公開されたソース (`buyGemNoFee`・`sellGemNoFee` だけに `toll` という制限が付く) で確かめた。
- **投票側は PSM を向きごとに止められる。** `tin`・`tout` を `HALTED` (uint256 の最大値) にすると `sellGem`・`buyGem` が止まる (`file` は `auth`。Sourcify のソース `DssLitePsm.sol`、検証で確認)。いまはどちらも 0。
- **USDC が足りなくなると、DAI → USDC の口は止まる。** [[ステーブルコインの比較]] には「2026-11-19 ごろ PSM の USDC が 1 日で約 25 億から 10 億ドル未満に減った (報道)」とある。いま (12-16) は 33.28 億ドルあり、その後また積み上がっている。途中の動きはアーカイブのノードが要るので取っていない (**未確認**)。
- **USDS の流通は半分になった** (下)。減った分の多くが PSM を通って USDC に戻ったのかは **未確認**。

### 凍結と止める権限 (コントラクトを読んだ)

| トークン | 差し替え | 凍結の関数 | 備考 |
|---|---|---|---|
| DAI (`0x6B17…1d0F`) | できない (proxy ではない) | **無い** | `mint` は権限 (`wards`) を持つコントラクトだけ。`burn` は持ち主か、持ち主から `approve` を受けた相手だけが呼べる (USDS も同じ)。他人の残高を消す関数は無い |
| USDS (`0xdC03…384F`) | **できる** (`upgradeToAndCall`、権限は投票で決まる側) | いまの中身 (`0x1923…4102`) には無い | 後から凍結を足せる作り ([[ステーブルコインの比較]] の「凍結を後から足せる作りで、いまは無効 (報道)」をコントラクトで確かめた) |
| sUSDS (`0xa393…7fbD`) | できる | 無い | 止める関数も無い ([[ラップトークンの比較]] と同じ) |
| sDAI (`0x83F2…BEeA`) | できない | 無い | |

## 利率 (sUSDS の SSR と sDAI の DSR)

- **いまの値 (コントラクト、2026-12-16):** sUSDS の `ssr()` は毎秒 1.0000000011826 倍で、**年 3.800%**。Pot の `dsr()` は **年 1.250%**。sUSDS の交換比率 (`chi`) は 1.119923 で、1 sUSDS = 1.1199 USDS ([[ラップトークンの比較]] の 2026-12-12 の 1.1195 と合う)。
- **預けている量:** sUSDS 27.84 億枚 × 1.1199 = 約 31.2 億 USDS で、USDS の流通の約 7 割。sDAI は 1.24 億枚 × 1.1842 = 約 1.5 億 DAI で小さい。
- **利率の決め方:** 投票で決まり、次の投票まで変わらない。SP-BEAM という仕組みで、決まった範囲の中なら担当の運営者が投票なしで動かせる (検索の抜粋。原文は **未確認**)。

**SSR (sUSDS) の推移**

| 時期 | SSR (年) | 出典 |
|---|---|---|
| 2024-09 (USDS の開始) | 6.25% | [Sky の投票 (開始時の値)](https://vote.makerdao.com/polling/QmTySKwi) |
| 2024-11 | 8.50% → 9.50% | Sky の executive vote (検索の抜粋) |
| 2024-12 | 9.50% → **12.50%** (DSR も 8.50% → 11.50%) | [Sky の executive vote (2024-12-06)](https://vote.makerdao.com/executive/template-executive-vote-out-of-schedule-executive-vote-stability-fee-changes-savings-rate-changes-december-6-2024) |
| 2025-02-21 | 8.75% | DefiLlama (ここから日次) |
| 2025-02-24 | 6.50% | DefiLlama |
| 2025-03-24 | 4.50% | DefiLlama |
| 2025-08-04 | 4.75% | DefiLlama |
| 2025-10-27〜12-02 | 4.25〜4.50% | DefiLlama |
| 2025-12-16 | 4.00% | DefiLlama |
| 2026-03-09 | 3.75% | DefiLlama |
| 2026-04〜09 | 3.52〜3.65% | DefiLlama |
| 2026-10-07〜いま | **3.80%** | DefiLlama・コントラクト |

**DSR (sDAI) の推移 (DefiLlama の sDAI)**

| 時期 | DSR (年) |
|---|---|
| 2022-12 | 1% |
| 2023-08 | 8% → 5% |
| 2024-03-10 | **15%** |
| 2024-04〜10 | 10% → 5.5% |
| 2024-12 | 11.5% |
| 2025-02〜06 | 7.25% → 2% (段階的に下げた) |
| 2025-10-27〜いま | **1.25%** |

- **DSR は SSR より下に置かれ、差が開いた。** 2024-12 は 1 点差 (11.5% と 12.5%)、いまは 2.55 点差。DAI に預けている人を USDS に移す誘導と読める (推測)。
- **SSR は米国の短期金利に近い所で動く。** 2024 年末の 12.5% は、借りる需要 (暗号資産の買いの借金) が強かった時期。2025 年以降は 4% 前後から 3.5〜3.8% へ。
- DefiLlama の sUSDS の記録は 2025-02-21 から。それより前は投票の記録だけで、すべての変更を追えてはいない (**一部未確認**)。

### stUSDS (高い利率の別の預け先)

- sUSDS とは別に、stUSDS という預け先がある。預けた USDS を、SKY を担保にした借り手に貸す。DefiLlama の利率は 2026-07 に年 7%、11-10 ごろから上がり、**11-22〜11-30 は 50% 前後**。12-01〜12-08 に 9% まで下げたあと再び上げ、12-14 以降はまた 49〜50% (12-16 に 49.98%、預かり 0.91 億ドル)。
- 利率が跳ねたのは、貸した分が返ってこず引き出せる USDS がほとんど無くなったため。2026-11-26 に 2,500 万 USDS を回す緊急の投票が出た (報道)。[KuCoin (2026-11-30)](https://www.kucoin.com/blog/sky-opens-emergency-vote-on-25m-transfer-amid-stusds-liquidity-stress)、[Cointelegraph](https://cointelegraph.com/news/sky-emergency-vote-25m-transfer-stusds-liquidity-stress)
- sUSDS (SSR) には引き出しの待ちが無く、stUSDS の詰まりとは別物。ただ、同じ USDS の上の話なので、詰まりが USDS の需要を減らす向きには効く (推測)。

## 流通量の動き

DefiLlama の日次 (2026-12-16 取得、億ドル)。

| 時点 | USDS | DAI |
|---|---|---|
| 最大 | 89.50 (2026-04-01) | 99.52 (2022-02-16) |
| 2 年前 | 10.93 | 41.19 |
| 1 年前 | 64.18 | 42.40 |
| 90 日前 | 64.84 | 39.79 |
| 30 日前 | 53.56 | 38.35 |
| 2026-12-16 | **44.13** | **35.73** |

- **USDS は 90 日で −32%、30 日で −18%。** 2026-04 の最大から −51%。理由は調べていない (**未確認**)。同じ時期に SSR は 3.5〜3.8% で、ほかの預け先より低かった可能性がある (推測)。
- チェーン別は DefiLlama で USDS が Ethereum 43.67・Gnosis 0.39・Base 0.04・Solana 0.03 億。Base は数えられているが、Arbitrum は一覧に無い (Arbitrum の USDS が実際にどれだけあるかは **未確認**)。
- **12-16 の値は前日から一気に増えている。** DefiLlama の日次は 12-09〜12-15 が 40.4〜41.9 億で、12-16 に 44.13 億 (+2.85 億)。コントラクトの `totalSupply` (44.08 億) も同じ水準なので、数え方の誤りではなく実際の増加と見る (理由は **未確認**)。上の 30 日・90 日の変化はこの 12-16 の値で測ったもの。[[ステーブルコインの比較]] の 41.3 億 (12-12) との差もこの増加で説明できる (検証で確認、2026-12-16 取得)。DAI は Ethereum 30.48・Polygon 4.46 億など。

## 過去のずれ

| 日付 (UTC) | 何が起きたか | 値 (実測) | 戻り |
|---|---|---|---|
| 2020-03-12 (木) | 暗号資産の急落で担保の清算が詰まり、DAI が足りなくなった | Coinbase DAI-USDC の 1 時間足の高値 **1.1264** (10:00) | [[ステーブルコインの比較]] によると 1% 内に戻ったのは 2020-04-06 |
| 2023-03-11 (土) | SVB 破綻で USDC が外れ、USDC を多く持つ DAI も一緒に下げた ([[USDC]]) | Coinbase DAI-USD の 1 時間足の安値 **0.8582** (07:00)。同じ 2 日の高値は 1.0105 | 同じページによると 03-12 22:00 (米当局の発表のあと) |
| 2026-10-21 | 不明 | Binance USDSUSDT の 1 時間足の安値 0.988 (09:00)。日足の終値は 1 から −0.27% より外れず、板だけの一瞬の約定と見る | 1 時間のうち |
| 2026-11-20 | PSM の USDC が減ったあと (上) | Coinbase USDS-USD の 6 時間足の安値 0.9947 (06:00)。CoinGecko の最小 0.9962 (11-19 21:00) | 同じ日のうち |

- 2020-03 と 2023-03 は、[[ステーブルコインの比較]] の「ずれと事故」の表の値を Coinbase の公開 API で取り直して合った。戻りの時刻は取り直していない。
- **2 つの向きがある。** 2020-03 は担保の清算が詰まって **上** に、2023-03 は裏付けの USDC が外れて **下** に。いまは裏付けの 4 割が USDC なので、下の向き (USDC の事故) のほうが効く。

### 直近 90 日 (2026-09-17〜12-16)

| 測り方 | USDS | DAI |
|---|---|---|
| CoinGecko (米ドル、1 時間ごと、2,161 点) | 平均 −0.008%・最小 0.9962・0.5% 超 0 点 | 平均 +0.003%・最小 0.9989・最大 +1.10% (1 点) |
| DefiLlama (米ドル、日次) | 平均 −0.013%・最小 −0.098% | 平均 +0.002%・最小 −0.050% |
| Binance USDSUSDT 1 時間足終値 (USDT 建て) | 平均 **+0.067%**・最小 −0.58%・最大 +0.37% | (DAIUSDT は停止) |
| Coinbase USDS-USD 6 時間足終値 | 平均 −0.007%・最大 +0.44% | (DAI-USD は廃止) |

- Binance で +0.07% なのは、USDT がこの期間 USDC・米ドルより 0.08% 安かった分 ([[USDC]])。USDS が高いのではない。
- [[ステーブルコインの比較]] の 90 日の値 (USDS −0.01%/−0.10%、DAI +0.00%/−0.03%、Binance USDSUSDT +0.06%) と、時点差の範囲で合った。

## 流動性と主な取引の場 (実測)

取得は 2026-12-16 03:14〜03:40 UTC。

| 場 | ペア | 24h の代金 | 最良気配 | 板の厚さ |
|---|---|---|---|---|
| PSM (オンチェーン) | USDS・DAI ⇔ USDC | (量は見ていない) | 1:1、手数料 0 | DAI → USDC は 33.28 億ドルまで |
| Uniswap v4 (Ethereum) | USDT-USDS (手数料 0%) | 約 2.8 億ドル (DefiLlama) | — | 池の資産 約 5,000 万ドル |
| Uniswap v4 (Ethereum) | PYUSD-USDS・RLUSD-USDS (0%) | 約 6,300 万・2,800 万ドル | — | 約 1 億・5,000 万ドル |
| Curve (Ethereum) | DAI-USDC-USDT (3pool) | 約 790 万ドル | — | 約 1.6 億ドル |
| Binance | USDSUSDT | 約 11 万ドル | 1.0012 / 1.0013 | 中値から ±0.1% でも ±1% でも 買い・売り 各 64 万ドル (1 段だけ) |
| Binance | BTCUSDS・ETHUSDS・USDSJPY | 約 4 万・1 万ドル・68 万円 (USDSJPY の代金は円建て。約 0.4 万ドル) | — | — |
| Coinbase | USDS-USD (指値だけ) | 約 1 万枚 | 0.9999 / 1.0000 | ±0.5% で買い 12 万・売り 5 万ドル |
| Coinbase | DAI-USD | **廃止** (`status: delisted`) | | |
| Kraken | DAI/USD・DAI/USDT | 約 10 万枚・1.6 万枚 | 0.99971 / 0.99989 (DAI/USD) | — |
| Kraken | USDS/USD | ほぼ 0 | 0.9798 / 0.9997 | — |

- **取引所の板では大きな量は動かせない。** 大きく換えるなら PSM か Uniswap・Curve の池。池の数字は DefiLlama の yields の一覧 (2026-12-16) で、池の中身・手数料の扱いは見ていない (**未確認**)。
- **Binance の USDS は 2026-04-09 に DAI から切り替わった。** Binance は DAI の残高を USDS に換え、BTC/USDS・ETH/USDS・USDS/USDT を 2026-04-09 08:00 UTC に始めたと告知した (Telegram の告知の写しによる。Binance のサイトでは **未確認**)。Binance の USDSUSDT・BTCUSDS の最初の足は 2026-04-09 で合う。DAIUSDT など DAI の組は全部止まっている (status BREAK)。USDSJPY は 2026-12-14 に始まった。
- 刻みは USDSUSDT で価格 0.0001・数量 1・最小 5 USDT (exchangeInfo)。

## 値動きの癖

- 1 ドルに合わせる作りなので、BTC との連動やボラティリティは該当しない。見るのは「1 ドルからのずれ」と「USDC との差」。
- 平常時のずれは 0.1% 以下。大きく外れるのは、担保の清算が詰まったとき (上へ) と、裏付けの USDC が外れたとき (下へ)。PSM に USDC がある間は、下へのずれは裁定で埋まる。

## 先物の資金調達率 (funding)

- USDS・DAI そのものの無期限先物は主な場に無い。該当しない。
- 利率に近いものは SSR・DSR (上)。USDS を持っているだけでは利息はつかず、sUSDS に入れて初めて SSR がつく。

## bot で扱うときの注意

- **sUSDS と USDS を同じ値段で扱わない。** 1 sUSDS = 1.1199 USDS で、年 3.8% ずつ増える。評価は `convertToAssets` で直す ([[ラップトークンの比較]])。
- **USDS・DAI の「1 ドル」は USDC 次第。** 裏付けの約 4 割が PSM の USDC。USDC の外れ (2023-03 は 0.86 まで) はそのまま来る。USDC と別の通貨として分散したつもりにならない。
- **PSM の残高を見る。** DAI → USDC の口は PSM の USDC が尽きると止まる。`pocket` の USDC 残高 (いま 33.28 億) と `tout` (いま 0) は公開 RPC で読める。
- **取引所の板は薄い。** Binance の USDSUSDT は 1 日 約 11 万ドルで、板は 1 段 64 万ドル。取引所で数十万ドル以上を換える前提は置かない。
- **凍結は今は無いが、USDS は差し替えができる。** 投票で凍結の関数を足せる。DAI と sDAI は差し替えできない。
- **SSR は投票で変わる。** 過去 2 年で 12.5% から 3.5% まで動いた。利回りを前提にした計算は、決まった値ではなく、そのときのコントラクトの値を読む。stUSDS の 50% は、引き出せない預け先の利率で、sUSDS と比べるものではない。
- **EU では DAI の現物ペアが出ない** ([[ステーブルコインの比較]])。USDS の扱いは **未確認**。日本の取引所での取り扱いは **未確認**。

## 出典

一次情報 (2026-12-16 に確認):

- https://developers.skyeco.com/protocol/liquidity/litepsm (LitePSM、手数料は無効、USDS のラッパー)
- https://docs.spark.fi/dev/integration-guides/litepsm/how-it-works
- https://vote.makerdao.com/polling/QmTySKwi (開始時の SSR 6.25%)
- https://vote.makerdao.com/executive/template-executive-vote-out-of-schedule-executive-vote-stability-fee-changes-savings-rate-changes-december-6-2024 (SSR 12.5%・DSR 11.5%)
- Sourcify `https://sourcify.dev/server/v2/contract/1/<アドレス>` (USDS の中身 `0x1923dfee706a8e78157416c29cbccfde7cdf4102`、sUSDS の中身 `0x4e7991e5c547ce825bdeb665ee14a3274f9f61e0`、DAI、LitePSM `0xf6e72Db5454dd049d0788e411b06CfAF16853042`、DaiUsds の関数とソース)
- Ethereum の公開 RPC `https://ethereum-rpc.publicnode.com` (`totalSupply`、`ssr`、`dsr`、`chi`、`tin`、`tout`、`buf`、`pocket`、USDC の `balanceOf`、proxy のスロット)

二次情報 (2026-12-16 に確認):

- DefiLlama yields `https://yields.llama.fi/chart/d8c4eff5-c8a9-46fc-a888-057c4c668e72` (sUSDS)、`/chart/c8a24fee-ec00-4f38-86c0-9f6daebc4225` (sDAI)、`/chart/9f71f0fd-cfac-54b1-865e-37338f481708` (stUSDS)、`https://yields.llama.fi/pools` (DEX の池)
- https://www.kucoin.com/blog/sky-opens-emergency-vote-on-25m-transfer-amid-stusds-liquidity-stress (stUSDS、2026-11-30)
- Binance の DAI → USDS の切り替え (2026-04-09) は告知の写し (Telegram) を検索で見ただけ

実測に使った公開 API (読み取りだけ、認証なし、2026-12-16 03:14〜03:40 UTC。`scripts/usds_fdusd_pages.py`):

- Binance `https://data-api.binance.vision/api/v3/klines` (USDSUSDT・USDCUSDT の 90 日の日足と 1 時間足、最初の足)、`/depth`、`/exchangeInfo`、`/ticker/24hr`
- Coinbase Exchange `https://api.exchange.coinbase.com/products/USDS-USD/candles`・`/stats`・`/book`、`/products/DAI-USD` (廃止の確認)、`/products/DAI-USD/candles` (2023-03)、`/products/DAI-USDC/candles` (2020-03)
- Kraken `https://api.kraken.com/0/public/Ticker`・`/AssetPairs`
- CoinGecko `https://api.coingecko.com/api/v3/coins/{usds,dai}/market_chart?vs_currency=usd&days=90`
- DefiLlama `https://stablecoins.llama.fi/stablecoincharts/all?stablecoin=209` (USDS)・`?stablecoin=5` (DAI)・`/stablecoins`・`/stablecoinprices`

## 検証

2026-12-16 (別の担当が数字・日付・記述をコントラクト・出典・公開 API で照合。約 95 件。取得は 2026-12-16 03:40〜04:10 UTC ごろ、Ethereum のブロック 26,640,166 前後)

- コントラクト: 関数の選択子を keccak256 で自分で計算し直し、公開 RPC で読み直した。USDS・DAI・sUSDS・sDAI の `totalSupply`、`ssr()` (年 3.800%)、Pot の `dsr()` (年 1.250%)、`chi` と `convertToAssets` (1.1199・1.1842)、LitePSM の `tin` = 0・`tout` = 0・`buf` = 8 億、`pocket` (`0x3730…7341`) の USDC 33.29 億、USDS・sUSDS の proxy の中身のアドレス、DAI・sDAI が proxy でないこと、が一致。Sourcify の ABI とソースで、USDS・sUSDS・DAI・sDAI に凍結・停止の関数が無いこと、USDS・sUSDS に `upgradeToAndCall` があること、LitePSM の `sellGem`・`buyGem` に制限が無く `…NoFee` だけ `toll` が付くこと、`DaiUsds` の 2 関数、が一致。
- 出典: Sky の開発者文書 (DAI・USDS の両方で「Fees have not been activated」)、開始時の SSR 6.25% の投票、2024-12-06 の executive vote (SSR 9.50% → 12.50%、DSR 8.50% → 11.50%)、KuCoin の記事 (11-26 の 2,500 万 USDS の緊急投票) が一致。Binance の DAI → USDS の切り替え (2026-04-09 08:00 UTC) は、Binance のサイトは開いていないが ChainCatcher などの報道も同じ時刻。
- 公開 API: DefiLlama の流通 (USDS 44.13・DAI 35.73 億、最大、2 年前〜30 日前、チェーン別)、sUSDS・sDAI の利率の推移の表の全行、CoinGecko の 90 日 (USDS 平均 −0.008%・最小 0.9962、DAI +0.003%・最小 0.9989)、Binance の USDSUSDT (90 日の 1 時間足 平均 +0.066%・最小 −0.58%、24h 約 11 万ドル、板 1 段 64 万ドル、最初の足 2026-04-09、刻み)、USDSJPY の最初の足 (12-14)、DAI の組が全部 BREAK、Coinbase (DAI-USD の廃止、2023-03-11 07:00 の 0.8582 と高値 1.0105、2020-03-12 10:00 の 1.1264、USDS-USD の 11-20 06:00 の 0.9947)、Kraken の気配と量、DefiLlama の池 (USDT-USDS 2.8 億・PYUSD-USDS・RLUSD-USDS・3pool) が一致。
- 直したもの:
  - DAI の `burn` は権限 (`wards`) 不要で、持ち主か `approve` を受けた相手が呼べる。「`mint`・`burn` は権限を持つコントラクトだけ」を直した。
  - PSM を投票側が `tin`・`tout` = `HALTED` で向きごとに止められることを足した。
  - stUSDS の利率。「11-22 以降は 50% 前後」ではなく、12-01〜08 に 9% まで下げてから 12-14 に 50% 近くへ戻っていた。
  - Binance の USDSJPY の代金は円建て (68 万円、約 0.4 万ドル)。68 万ドルではなかった。
  - チェーン別: Base (0.04 億) は DefiLlama で数えられている。
  - USDS の流通が 12-16 に前日から +2.85 億増えていたことを足した。
- 既存ページとの照合: [[ステーブルコインの比較]] (PSM の手数料、凍結の権限、2020-03・2023-03 の値、90 日のずれ、DAIUSDT の停止)、[[ラップトークンの比較]] (sUSDS の比率 1.1195 と止める関数が無いこと) と食い違わない。発行量 (比較は USDS 41.3 億) の差は上のとおり 12-16 の増加。比較の「Binance USDSUSDT 1 日 30 万ドル」と、ここの 11 万ドルは取得日の違い。
- 残った未確認: PSM 以外の裏付けの内訳、2026-11-19 ごろの PSM の USDC の減り方 (アーカイブのノードが要る)、USDS の流通が半分になった理由と 12-16 の増加の理由、2024-11 の SSR の変更と SP-BEAM (検索の抜粋のみ)、2026-10-21 の下げの理由、Arbitrum の USDS の量、日本・EU での USDS の扱い。
