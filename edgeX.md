# edgeX

確認日: 2026-12-16 (数字はこの日に公式文書か公開 API で確かめたもの。公開 API の値は 2026-12-16 03:12〜03:18 UTC に取得。そのとき BTC は約 44,750 ドルで、24 時間で約 −1.9%、30 日前の約 65,100 ドルから約 −32% の下げ相場。確かめられなかったものは「未確認」と書いてある)

## ひとことで

- 無期限先物の **DEX (板方式)**。照合は運営のサーバー。**V1 は StarkEx (Starknet の技術) の上で動いていたが、2026-08-14 に止められ、いまは V2 だけ**。V2 は Arbitrum の技術 (Orbit) を使った自前のチェーン (EDGE Chain) で決済する。「StarkEx 系」は過去の話。
- 証拠金は **USDC** (V1 は USDT)。銘柄は **199 (暗号資産 96、株 100、為替 3)**。24 時間の出来高は約 6.8 億ドルで、BTC と ETH で 7 割。
- **funding は全銘柄 4 時間ごと** (公開 API)。公式文書は「1 時間ごと」と「8 時間ごと」の両方を書いていて、API と合わない。BTC の直近 30 日は合計 +0.66% (年率 +8.1%)、精算の 86% は金利ぶん (+0.005% / 4 時間) ちょうど。
- 手数料は **公開 API の既定値が maker 0.040% / taker 0.045%**。公式の表は画面の描画が要って読めず、二次情報 (maker 0.012% / taker 0.038%、0.04% / 0.07% など) は割れている。実際に引かれる率は **未確認**。
- トークン EDGE は **2026-03-31 に TGE 済み** (二次情報と CoinGecko の最初の日次の値。公式文書に日付は無い。くわしくは [[新興DEXとTGE]])。2026-06-01〜02 に EDGE が数時間で最大 −71% 急落し、運営が返金と懸賞金を出した。取引所が止まった・資金が盗まれた事故は見つからなかった (無いことの確認ではない)。
- **米国・カナダの人は使えない** (二次情報。利用規約のページはいまの公式文書に無い)。

## 仕組み

- **板方式。** 照合と清算は運営のサーバー (Go で書いた照合エンジン、と公式文書)。指値どうしを当てる普通の板で、RFQ ではない。[[Variational]] (相手が運営の 1 者だけ) とはここが根本的に違う。
- **V1 → V2 の移り変わり** (公式文書・告知、L2BEAT)。

| | V1 | V2 (いま) |
|---|---|---|
| 決済 | StarkEx (Ethereum に zk 証明。データは外部の委員会 DAC が持つ) | EDGE Chain。Arbitrum Orbit の L3 で、Arbitrum One の上で決済。公式文書は「つなぎとして Arbitrum の技術を使っている」と書く |
| 証拠金 | USDT | USDC (公開 API の `collateralCoinId` が USDC) |
| 期間 | 開始時期は **未確認** (L2BEAT のページに日付が無い) | EDGE Chain は 2026-03-01 に本番開始、V2 の売買は 2026-05-26 に開始 (どちらも L2BEAT の Milestones。報道は 05-28・06-02 と割れる)。**V1 は 2026-08-14 08:00 UTC にオラクル価格で精算され、コントラクトは凍結** |

- 移行の告知 (公式、2026-07-17): 07-17〜08-14 に V1 の資金と機能を V2 へ移す。V1 に残った建玉は 08-14 08:00 UTC のオラクル価格で精算。
- **凍結の形** (L2BEAT の edgeX v1、2026-12-16 閲覧): L1 からの強制出金が 7 日処理されなかったため StarkPerpetual のコントラクトが凍結 (`isFrozen` が true) され、取引・入金・状態の更新はもうできない。残った資金は脱出口 (escape hatch) でしか取り出せない。L2BEAT は「計画どおりの終了 (EDGE の L3 への移行の一部)」と書く。V1 のコントラクトに残る資産は約 219 万ドル (L2BEAT の Value secured)。
- **自力で引き出せるかは、公式と L2BEAT で書き方が違う。** 公式文書 (V2 の Self-Custody) は「運営が止まってもコントラクトから直接引き出せる」と書く。L2BEAT の EDGE Chain のページ (2026-12-16 閲覧) は「Stage 0 にも届かない」とし、理由として、コントラクトが **遅延なしで書き換えられる** (出口の猶予が無い)、データは外部の委員会 (2-of-2) が持つ、不正の証明は許可された検証者だけ、を挙げる。運営が取引を通さないときは L1 から強制できるが最大 5 日。
- L2BEAT が EDGE Chain で数えた預かり資産は約 50 万ドル (2026-12-16 閲覧、Value secured 50.4 万ドル、前日比 −73.7%) で、建玉 (下) よりずっと小さい。利用者の証拠金がどのコントラクトにあるかは確かめていない (**未確認**)。
- **値段**: 公開 API の funding の記録では `markPrice` と `oraclePrice` が同じ値。銘柄ごとに 5 つの署名者のオラクル価格が設定されている (`oraclePriceSigners`)。清算はオラクル価格で判定する、と公式文書 (Liquidation Logic)。インデックスの作り方は [[オラクルの比較]]。
- 銘柄 (公開 API `meta/getMetaData`、2026-12-16): 199 件、すべて `enableTrade`。種類は暗号資産 96、株 100 (`isStock`)、為替 3 (`isFx`)。画面に出す設定 (`enableDisplay`) は 135 件だけで、64 件は取引できる設定なのに表示されていない (理由は **未確認**)。建値はすべて USDC (`BTCUSDC` など)。
- **金庫 eLP** が取引の相手にもなる (公式文書 eStrategy)。AMM の戦略で値を出し、預けた人が建玉を分けて持つ。収入は値付けの利益・清算の手数料・取引手数料の一部。出すときは最大 2 日待つ。
- **規模** (公開 API `quote/getTicker`、03:14 UTC): 24 時間の出来高は全体で 約 6.76 億ドル (BTC 3.60 億、ETH 1.35 億、金 XAU 0.58 億、SOL 0.44 億)。建玉 (`openInterest` × マーク価格の合計、片側) は 約 2.09 億ドル (BTC 1.17 億)。**[[新興DEXとTGE]] の DefiLlama の建玉 (12-15 に 1.0 億ドル) の約 2 倍。** 数え方の違い (片側・両側、銘柄の範囲) なのかは切り分けていない (**未確認**)。
- 現物の板もある (`SPOT_WS_HOST` という入口が画面の設定にある)。中身は調べていない (**未確認**)。

## 手数料

- 公式文書 (Trading Fees) は「30 日の出来高で段が決まり、毎日 00:00 UTC に更新。サブ口座の出来高は親口座に合算」とだけ書き、数字は VIP のページ (https://pro.edgex.exchange/vip) に回している。このページは画面の描画が要り、読めなかった。
- **公開 API の銘柄の設定は、199 銘柄すべて `defaultMakerFeeRate` 0.0004 (0.040%)、`defaultTakerFeeRate` 0.00045 (0.045%)。** 小数で書かれていると読んだ (推測)。
- 二次情報の数字は割れている (2026-12-16 に読み直した): coincodecap は基本の段を maker 0.012% / taker 0.038% ([[新興DEXとTGE]] が採った値)、cryptowinrate は先物を maker 0.04% / taker 0.07% (同じ記事の中で現物は 0.04% / 0.045% とも書き、表記が揺れている)。最上位の段 (VIP 6) が maker 0% / taker 0.024% なのは 2 つの記事で同じ。datawallet の記事は 2026-12-16 には 404。
- **[[新興DEXとTGE]] は二次情報で maker 0.012% / taker 0.038% と書いているが、公開 API の既定値は maker 0.040% / taker 0.045% で、maker が 3 倍以上違う。** API の値が「段の一番下」なのか「段を当てる前の仮の値」なのかは、約定して確かめていないので **未確認**。見積もりは高いほう (API) で置く。
- EDGE を持つ・預けると手数料が下がる、と公式のトークン文書は書く (段の数字は無い)。
- 出金: Ethereum へは手数料がガス代だけで最大 14 時間 (V1 の文書)。ほかのチェーンへは 0.1% (最低 1 ドル)。この文書は V1 の時代のもので、V2 でも同じかは **未確認**。
- ほかの場との比較は [[手数料の比較]]。

## 最小注文単位と刻み

公開 API `GET /api/v2/public/meta/getMetaData` の実値 (2026-12-16 03:14 UTC)。

| | BTCUSDC (`contractId` 30000001) | ETHUSDC (30000002) |
|---|---|---|
| 価格の刻み (`tickSize`) | 0.1 ドル | 0.01 ドル |
| 数量の刻み (`stepSize`) | 0.001 BTC | 0.01 ETH |
| 最小数量 (`minOrderSize`) | 0.001 BTC (約 45 ドル) | 0.03 ETH (約 42 ドル) |
| 1 回の注文の上限 | 100 BTC | 1,500 ETH |
| 建玉の上限 (`maxPositionSize`) | 300 BTC | 6,000 ETH |
| 成行で持てる上限 (`maxMarketPositionSize`) | 40 BTC | 600 ETH |
| 最大レバレッジ (表示) | 100 倍 (建玉 100 万ドルまで。維持証拠金 0.5%) | 100 倍 (80 万ドルまで) |
| 指値の値幅 | マーク価格 ±5% (`maxOrderBuyPriceRatio`) | ±5% |

- 証拠金の段 (`riskTierList`) は 8 段。BTC は 100 万ドルまで 100 倍・維持 0.5%、300 万ドルまで 75 倍・0.67%、500 万ドルまで 50 倍・1%、…、5,000 万ドル超は 6 倍・8.33%。
- 銘柄全体の最大レバレッジ (表示): 10 倍が 139、20 倍が 31、5 倍が 13、30 倍が 6、50 倍が 4、100 倍が 3 (BTC・ETH を含む)、3 倍が 2、75 倍が 1。
- **最小数量は BTC で約 45 ドル** と、[[Lighter]]・[[Paradex]] (10 ドル) より大きい。
- 板 (`quote/getDepth`、level 200、03:18 UTC): BTC の最良気配の幅は 0.16 bp、±0.1% 以内に買い 約 1,770 万ドル・売り 約 990 万ドル。ETH は幅 0.36 bp、買い 約 1,550 万ドル・売り 約 1,140 万ドル。1 回だけの測定。
- 口座: 1 つの財布で最大 20 の取引口座 (サブ口座) を持て、口座ごとに証拠金が分かれる。両建てはサブ口座で行う (公式文書。V1 の時代の記述)。

## API のレート制限

- 入口 (公式の API 文書 V2): REST は `https://edgex-prod-v2.edgex.exchange`、資産の API は `https://spot.edgex.exchange`、WebSocket は `wss://edgex-quote-prod-v2.edgex.exchange`。公開の読み取り (`/api/v2/public/...`) は鍵なしで使える。
- **回数の上限の数字は公式文書に無い。** 「公開 API は高め、鍵つきは鍵の段で決まる、WebSocket は接続と購読に上限、超えると HTTP 429」とだけ書いてある。数字は **未確認**。
- 古い入口 (`pro.edgex.exchange/api/v1/...`) は、いまは画面の HTML を返す (JSON が来ない)。
- **[[実測結果]] の 26 には「edgeX は公開 API の入口が見つからず、測っていない」とあるが、2026-12-16 には上の入口から鍵なしで銘柄・板・funding・足が取れた。**
- `getTicker` は `contractId` を付けないと全銘柄を 1 回で返す。funding の履歴は `getFundingRatePage` で 1 回 100 件まで、`offsetData` でページを送る。

## funding

公式文書 (Funding Fees) と公開 API (`funding/getLatestFundingRate`、`funding/getFundingRatePage`) による。

- **間隔: 公開 API では 199 銘柄すべて 4 時間 (`fundingRateIntervalMin` 240)。** 精算は 00・04・08・12・16・20 時 (UTC) で、記録の `fundingTime` もこの時刻にそろっている。
- **公式文書が 2 通りに食い違っている。** Funding Fees のページは「1 時間ごとに受け払い」と書いたすぐあとに 4 時間の例を挙げ、API 文書の `filterSettlementFundingRate` の説明は「精算は 8 時間ごと」と書く。実際の記録 (下) は 4 時間ごとで、API の値と合う。
- 式: 毎分プレミアム (インパクト気配とインデックスの差 ÷ インデックス) を取り、精算に近いほど重い加重平均 (1, 2, …, 240 の重み) で平均プレミアム P を出す。F = P + clamp(金利 − P, ±0.05%)。差が ±0.05% の中なら F は金利そのもの。
- 金利: `fundingInterestRate` は全銘柄 0.0003。1 日 0.03% と読め、4 時間では 0.005% (8 時間に直すと 0.01% で Binance などと同じ)。記録の `fundingRate` の平常値も 0.00005 (= 0.005% / 4 時間) で、読みと合う。
- **上限 (`fundingMaxRate`)**: BTC・ETH は ±0.2% / 4 時間。銘柄全体では ±2% が 122、±0.4% が 66、±0.2% が 11。
- **[[DEXの違い]] の 2 節には「edgeX は ±0.05% で切る」(二次情報) とあるが、±0.05% は金利へ寄せる幅 (dampener) で、率の上限ではない。** 上限は銘柄ごとに ±0.2%〜±2% / 4 時間。
- 支払い: 正の率で買いが払う。精算の時刻に建玉を持っている人だけが払う・受け取る (公式文書)。
- 直近の実績 (精算の回だけ、2026-11-16 04:00 〜 12-16 00:00 UTC、4 時間ごと 180 回。スクリプト `python3 -I scripts/edgex_variational_pages.py edgex_fund`):

| | 30 日の合計 | 1 回の平均 (4 時間) | 年率 | 最大 | 最小 | マイナスの回 | 金利ぶんちょうどの回 |
|---|---|---|---|---|---|---|---|
| BTC | +0.662% | +0.0037% | +8.1% | +0.0105% | −0.0100% | 12.8% | 86.1% |
| ETH | +0.575% | +0.0032% | +7.0% | +0.0100% | −0.0100% | 17.2% | 81.7% |

- 年率 = 合計 ÷ 30 日 × 365。この 30 日は BTC のインデックスが約 65,100 ドルから約 44,300 ドルへ約 −32% 下げた時期。それでも平常は金利ぶんに張り付き、マイナスは 1〜2 割。
- ほかの場との比較は [[fundingの比較]]。

## 清算

- **判定はオラクル価格** (公式文書 Liquidation Logic。「流動性の薄さや相場操縦による清算を防ぐため」)。全体証拠金では、使える残高が 0 になり、建玉の証拠金が維持証拠金まで減ると清算。文書はこの 2 行だけで、一部ずつの清算かどうかは書いていない (**未確認**)。
- [[オラクルの比較]] には「文書が 2 通り (旧: Stork で清算、V2: 自前の Multi-CEX Oracle)。どちらが今の仕組みか未確認」とある。**V2 の公開 API では `markPrice` と `oraclePrice` が同じ値で、オラクル価格がそのままマーク価格として使われている** (2026-12-16 に確認)。オラクルの中身 (Stork か自前か) は API からは分からず、未確認のまま。
- 清算手数料 (`liquidateFeeRate`) は全銘柄 0.01。1% と読んだが、何に対する 1% かは文書に無い (**未確認**)。
- **保険基金という名前のものは見つからなかった。** 破産した建玉の損は **ADL** で埋める (公式文書 ADL Rules): 同じ銘柄の反対側で含み益の大きい順に、破産価格で建玉を減らす。大きな荒れのときは運営が決めた「公正な価格」で行い、破産した建玉は ADL の待ち行列に入る。
- eLP は清算の手数料を受け取る側で、清算された建玉の引き受け手かどうかは文書にはっきり書かれていない (**未確認**)。

## トークン・ポイント

- **EDGE**: TGE は 2026-03-31。総量 10 億。配布 30% (25% + TGE 前の期 5%)、流動性 5% は TGE で動かせる。チーム・投資家 25% は 24 か月動かせず、その後 24 か月で解放。将来の準備 30% は 18 か月 + 24 か月。エコシステム 5%・財団 5% は 12 か月 + 24 か月 (公式のトークン文書)。値動きと配布への批判は [[新興DEXとTGE]]。
- 2026-12-16 03:16 UTC の値段は 0.179 ドル (CoinGecko の公開 API)、時価総額 約 6,300 万ドル、24 時間の売買 約 320 万ドル。初日 (CoinGecko の 2026-03-31 の日次の値) の 0.533 ドルから約 −66%。
- 正味の収入で EDGE を買い戻して燃やすことがある、と公式のトークン文書 (「may」)。
- **ポイント**: TGE の前は XP という形 (配布の 5% が「TGE 前の期」)。いまは「Trade to Own」で、払った手数料の一部を USDC と EDGE で返す。返した分は 14 日以内に受け取らないと流動性の基金に戻る (公式ページ。検索結果の要約で確認)。2026-07-30〜09-10 には株などの銘柄で手数料の 110% を返す期もあった (公式の記事。同じく要約で確認)。XP の公式文書のページはいまは消えている。

## 既知の障害・事故

- **2026-06-01〜02: EDGE の急落。** 数時間で最大 −71% (報道で −47%〜−77% と割れる)。運営は「ハッキングではなく、外部の参加者による意図的な操作」と説明し、のちの報告では薄い流動性・偏った買い建玉・清算の連鎖を挙げた。影響を受けた利用者 (V1・V2 とも) の確定した損への返金 (1 人 10 万 USDC まで) と、20 万 USDC の懸賞金を出した。運営の説明では 174 のアドレスが PancakeSwap のプールに売りを浴びせた。CoinGecko の日次の値は 06-01 の 1.30 ドルから 06-02 の 0.71 ドル (−45%)。オンチェーンの調査者 ZachXBT は「内部の人間が供給のほとんどを握っていた」と指摘し、食い違ったまま。**取引所そのものや利用者の資金には影響が無かった、と運営は書いている** (どれも報道。The Block・Cointelegraph)。
- 取引所が長く止まった事故・資金が盗まれた事故は、今日の検索では見つからなかった (無いことの確認ではない)。
- [[トークン化株の比較]] の事例の表には「Hyperliquid xyz の XYZ100 の件を、別の報道は EdgeX の話としている」とある。この件はこのページでは確かめていない。

## 使えない国

- **米国・カナダの人 (住んでいる・いる・法人がある) は画面を使えない。** 米国の包括的な制裁の対象の地域の人は、どのサービスも使えない。VPN で回り込むのも禁止。ただしこれは **検索結果に出た旧い利用規約の抜粋** で、利用規約のページはいまの公式文書には無い (2026-12-16、`about/terms-of-use` は「ページが無い」)。公式サイトの規約のページは画面の描画が要って読めなかった。**二次情報**。
- 日本が対象かどうかは書かれていない。日本から正規に使えるかは **未確認** ([[国の違い]])。

## bot で使うときの注意

- **funding は 4 時間ごと。** 公式文書の「1 時間」「8 時間」は当てにしない。間隔は銘柄ごとに `fundingRateIntervalMin` を読む。8 時間ごとの場と比べるときは 2 倍、1 時間ごとの場とは 1/4 にそろえる。
- **手数料は API の既定値 (maker 0.040% / taker 0.045%) で見積もる。** maker でも 0.04% かかる設定で、Lighter や Paradex の個人枠 (0%) より高い。実際に引かれた額は約定の記録で確かめる。
- **最小数量が大きい** (BTC 0.001 = 約 45 ドル)。小さく刻む作りには向かない。
- **清算はオラクル価格で決まる。** 板の値だけを見ていると、清算の値と合わない。
- **チェーンの作りは移行の途中。** 公式は「つなぎとして Arbitrum の技術」と書き、L2BEAT は「Stage 0 にも届かない、コントラクトは即時に書き換えられる」と評価している。置く資金は必要なぶんだけにする。
- 株の銘柄 (100) の出来高は合計 約 1,700 万ドル / 24 時間と薄い。61 銘柄は 24 時間の出来高が 0。
- レート制限の数字が無い。429 が来たら間を空ける作りにしておく。
- 照合は運営のサーバーで、約定の順番は運営が決める。

## 出典

すべて 2026-12-16 に確認。

- 公式文書の目次: https://edgex-1.gitbook.io/edgex-documentation/llms.txt
- 仕組み: https://edgex-1.gitbook.io/edgex-documentation/edgex-v2.md 、 https://edgex-1.gitbook.io/edgex-documentation/edgex-v2/v2-technical-architecture.md 、 https://edgex-1.gitbook.io/edgex-documentation/edgex-v2/self-custody.md 、 https://edgex-1.gitbook.io/edgex-documentation/edgex-v1/v1-technical-architecture.md
- 手数料: https://edgex-1.gitbook.io/edgex-documentation/trading/trading-fees.md
- funding: https://edgex-1.gitbook.io/edgex-documentation/trading/funding-fees.md 、 https://edgex-1.gitbook.io/edgex-documentation/api-v2/public-api/funding-api.md
- 清算・ADL・口座: https://edgex-1.gitbook.io/edgex-documentation/trading/liquidation-logic.md 、 https://edgex-1.gitbook.io/edgex-documentation/trading/adl-rules.md 、 https://edgex-1.gitbook.io/edgex-documentation/trading/trading-accounts-and-margin.md
- eLP: https://edgex-1.gitbook.io/edgex-documentation/estrategy.md
- 出金: https://edgex-1.gitbook.io/edgex-documentation/getting-started/deposits-and-withdrawals/withdrawals.md
- API の入口とレート制限: https://edgex-1.gitbook.io/edgex-documentation/api-v2.md 、 https://edgex-1.gitbook.io/edgex-documentation/api-v2/public-api.md
- トークン: https://edgex-1.gitbook.io/edgex-documentation/community/edge-usdedge-token-allocation-utility-rights-and-risk-disclosures.md
- V1 から V2 への移行 (公式の告知、2026-07-17): https://pro.edgex.exchange/en-US/announcement/ann_5N23doZ4
- 公開 API (鍵なし): https://edgex-prod-v2.edgex.exchange/api/v2/public/meta/getMetaData 、 https://edgex-prod-v2.edgex.exchange/api/v2/public/quote/getTicker 、 https://edgex-prod-v2.edgex.exchange/api/v2/public/quote/getDepth?contractId=30000001&level=200 、 https://edgex-prod-v2.edgex.exchange/api/v2/public/funding/getFundingRatePage?contractId=30000001&size=100&filterSettlementFundingRate=true
- L2BEAT (l2beat.com は ethbeat.org に転送される): https://ethbeat.org/scaling/projects/edgex (V1、凍結の日付と形、V2 の開始日) 、 https://ethbeat.org/scaling/projects/edgechain (EDGE Chain の評価)
- EDGE の値段: https://api.coingecko.com/api/v3/simple/price?ids=edgex&vs_currencies=usd&include_24hr_vol=true&include_market_cap=true
- 手数料の二次情報: https://www.cryptowinrate.com/edgex-review 、 https://coincodecap.com/edgex-review 、 https://www.datawallet.com/crypto/edgex-review (2026-12-16 には 404)
- ポイント・Trade to Own (検索結果の要約): https://pro.edgex.exchange/trade-to-own 、 https://pro.edgex.exchange/en-US/news/article/edgex-tradfi-trading-season-rewards
- 2026-06 の EDGE の急落 (報道): https://api.coingecko.com/api/v3/coins/edgex/market_chart?vs_currency=usd&days=365&interval=daily (日次の値) 、 https://www.theblock.co/news/defi/2026-06-03-edgex-offers-refunds-200000-usdc-bounty-71-token-flash-crash-403567 、 https://cointelegraph.com/news/edgex-blames-external-party-for-token-crash-as-zachxbt-points-to-insider-manipulation
- 利用規約 (旧い版の抜粋。検索結果で見ただけ): https://edgex-1.gitbook.io/edgeX-documentation/about/terms-of-use
- スクリプト: `scripts/edgex_variational_pages.py` (`edgex`、`edgex_fund`)

関連: [[新興DEXとTGE]] (トークン・配布・規模)、[[オラクルの比較]]、[[Variational]]、[[Lighter]]、[[Paradex]]、[[Extended]]

## 検証

検証日: 2026-12-16 (書いた担当とは別の担当が、公式文書・公式の告知・L2BEAT・報道・公開 API を取り直して照合。API は 2026-12-16 03:21〜03:25 UTC に取得)。スクリプト `python3 -I scripts/edgex_variational_pages.py edgex` と `edgex_fund`。

**照合した 94 件のうち 90 件が一致。直した・書き足したのは 4 件。**

- 一致 (公開 API): 銘柄 199 (暗号資産 96・株 100・為替 3)、表示 135、建値と証拠金が USDC、funding の間隔 240 分が全銘柄、手数料の既定値 0.0004 / 0.00045、funding の上限の内訳 (±2% 122・±0.4% 66・±0.2% 11)、金利 0.0003、清算手数料 0.01、最大レバレッジの内訳 8 種、BTC・ETH の刻み・最小数量・注文と建玉と成行の上限・100 倍・値幅 ±5%、BTC の証拠金の段 8 段 (100 / 75 / 50 倍、0.5% / 0.67% / 1%、最後は 6 倍・8.33%)、24 時間の出来高 6.74 億ドルと上位 4 銘柄、建玉 2.08 億ドル (BTC 1.17 億)、株の出来高 1,731 万ドル、出来高 0 が 61、最良気配の幅 (BTC 0.16 bp・ETH 0.36 bp)、`markPrice` と `oraclePrice` が同じ値、署名者 5、funding の 30 日の実績 (BTC・ETH とも 180 回、合計・平均・年率・最大・最小・マイナスの割合・金利ぶんの割合がすべて同じ値。インデックス 65,077 → 44,261 ドル)、旧い入口が HTML を返すこと。
- 一致 (公式文書・告知): V2 の作り (つなぎとして Arbitrum の技術、Go の照合エンジン、Multi-CEX Oracle)、Self-Custody の書き方、手数料の文書 (30 日・00:00 UTC・サブ口座の合算・数字は VIP のページ)、funding の文書の「1 時間ごと」と 4 時間の例・API 文書の「8 時間ごと」、式と ±0.05%、清算はオラクル価格、ADL と「公正な価格」、eLP (AMM、収入 3 つ、48 時間)、出金 (14 時間、0.1%・最低 1 ドル)、サブ口座 20・両建て・V1 の文書は USDT、EDGE の配分と解放の 6 行、買い戻しは「may」、EDGE で手数料が下がる、移行の告知 (07-17〜08-14、08-14 08:00 UTC のオラクル価格で精算)、利用規約のページが「Page Not Found」。
- 一致 (L2BEAT・CoinGecko・報道): EDGE Chain は Arbitrum Orbit の L3 で Arbitrum One の上、USDC (CCTP)、Stage 0 に届かない、遅延なしの書き換え・出口の猶予なし、委員会 2/2、強制は最大 5 日、Value secured 約 50 万ドル。V1 の凍結は 2026-08-14、V2 の開始は 2026-05-26。EDGE の値段・時価総額・24 時間の売買、初日 0.533 ドル (CoinGecko の最初の日次の値が 2026-03-31)。急落は The Block の記事 (71%、20 万 USDC の懸賞金、返金、「利用者の資金に危険は無かった」、ZachXBT の指摘) と合う。
- 相場で動く値は取得時刻の違いで説明できた: 出来高 (6.76 億 → 6.74 億ドル)、建玉 (2.09 億 → 2.08 億ドル)、板の厚さ (BTC の ±0.1% 以内は買い 1,770 万 → 1,546 万ドル・売り 990 万 → 1,523 万ドル、ETH は買い 1,550 万 → 1,197 万ドル・売り 1,140 万 → 798 万ドル。1 回だけの測定で、数分で大きく変わる)。

直した・書き足した点 (2026-12-16)

1. **手数料の二次情報**: 「0.015% / 0.038%、0.018% / 0.038%」は読み直した記事に見当たらなかった。cryptowinrate は先物 0.04% / 0.07% (現物は 0.04% / 0.045% とも書き揺れている)、coincodecap は 0.012% / 0.038%、最上位の段 0% / 0.024% は 2 つで同じ、に直した。datawallet の記事は 404。
2. **V1 の開始「2024-08」**: 出典 (L2BEAT・公式文書) で確かめられず「未確認」に。V2 の行に EDGE Chain の本番開始 (2026-03-01、L2BEAT) を足した。
3. **V1 の凍結の形** を足した: L1 の強制出金が 7 日処理されずコントラクトが凍結、残りは脱出口でだけ取り出せる、V1 に約 219 万ドルが残る (L2BEAT)。
4. **EDGE の急落** に、返金の上限 (1 人 10 万 USDC)、174 アドレスの売り (運営の説明)、CoinGecko の日次の値 (06-01 → 06-02 で −45%) を足した。TGE の日付が公式文書に無く、二次情報と CoinGecko によることを明記した。

既存のページとの食い違いの注記 (4 つ) は、どれも確かめて正しかった: [[新興DEXとTGE]] の手数料 (二次情報 0.012% / 0.038%) と API の既定値の差、同じページの DefiLlama の建玉 1.0 億ドルと API の 2.08 億ドルの差 (数え方は未確認のまま)、[[実測結果]] の 26 の「edgeX は公開 API の入口が見つからず」(12-16 には鍵なしで取れた)、[[DEXの違い]] の 2 節の「±0.05% で切る」(寄せる幅で上限ではない)、[[オラクルの比較]] の「どちらが今の仕組みか未確認」(V2 の API では `markPrice` = `oraclePrice`。中身は未確認のまま。トークンの文書のリスクの説明には Stork の名前がまだある)。

残った未確認: 米国・カナダが使えないこと (旧い規約の抜粋だけ。公式サイトの規約のページ `/userterms` は画面の描画が要って読めなかった)、実際に引かれる手数料、レート制限の数字、Trade to Own と 110% の返金の期 (検索結果の要約だけ)、Cointelegraph の記事 (開いていない)、現物の板、V1 の開始時期。
