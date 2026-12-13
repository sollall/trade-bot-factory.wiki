# 新興 DEX と TGE (トークンの発行)

確認日: 2026-12-11 (数字はこの日までに公式文書か公開 API で確かめたもの。二次情報だけのものは「二次情報」、確かめられなかったものは「未確認」と書いてある)

2025 年末から 2026 年にかけてトークンを出した (TGE した)、またはこれから出す無期限先物 DEX を横に並べたページです。前半は TGE の日付と値動き、後半は取引の仕組みと目立つ機能の一覧。
売買の推奨ではありません。

## ひとことで

- **この 1 年でトークンを出した主な無期限 DEX は 5 つ**: Lighter (LIT、2025-12-30)、Paradex (DIME、2026-03-05)、edgeX (EDGE、2026-03-31)、GRVT (2026-07-30)、Extended (XTEN、2026-11-30)。
- **次は Variational (VAR)**。出来高で 2〜3 番手の DEX で、配布の登録が 2026-12-01 に始まった。TGE は「2026 年 Q4」とだけ公表され、**日付は 12-11 時点で未発表**。
- **配り方はほぼ同じ形**: 総量 10 億、25〜32% をポイントの持ち主に配って TGE で全部動かせる、チームと投資家の約 50% は 12 か月以上動かせない (GRVT だけは配布ぶんも段階的に解放)。
- **上場後の値段は、XTEN (上場 11 日目) 以外すべて初日の値を下回っている** (−28%〜−68%)。同じ期間に BTC も −26%〜−46% 下げているので、相場全体の下げと切り分けられてはいない。最高値からは −61%〜−89%。
- **取引の仕組みは 4 つの型に分かれてきた**: (1) 板、(2) 板を持たず運営側の 1 者が値段を出す RFQ (Variational)、(3) 板と RFQ の併用 (Extended)、(4) Hyperliquid の上に市場だけを作る HIP-3 型 (trade.xyz、Entropy)。
- **目立つ機能**: 個人は手数料 0 で代わりに遅延が入る (Paradex・Lighter)、損失の払い戻しの抽選 (Variational)、建玉を外から見えなくする (Paradex・GRVT・Aster)、証拠金に利回りが付く (GRVT・Aster)、株・為替・Pre-IPO の perp (ほぼ全部)。
- **トークンを出さずに畳んだ例もある**: StandX は 2026-10 にトークンを取りやめ、取引を減らすだけに制限した (二次情報)。

## TGE の年表

| DEX | トークン | TGE | 総量 | 配布 (エアドロップ) | チーム・投資家 | 出典の強さ |
|---|---|---|---|---|---|---|
| Aster | ASTER | 2025-09 (CoinGecko の最安値の日付は 2025-09-17) | 未確認 | 未確認 | 未確認 | 公開 API のみ |
| Lighter | LIT | 2025-12-30 | 約 10 億 (CoinGecko の総量 9.82 億) | 25% (二次情報) | 未確認 | 公開 API + 二次情報 |
| Paradex | DIME | 2026-03-05 | 10 億 | 25%、TGE で全部解放 (二次情報) | 未確認 | 二次情報 (公式文書は用途と買い戻しだけ確認) |
| edgeX | EDGE | 2026-03-31 (二次情報) | 10 億 | 30% (うち流動性を出した業者の取り分は 12 か月ロック) + 流動性 5% | 25% (24 か月動かせず、その後 24 か月で解放) | 公式文書 |
| GRVT | GRVT | 2026-07-30 | 10 億 | 28% (第 1 期 1 億、第 2 期 1.8 億)。12 か月かけて段階的に解放 | 未確認 | 二次情報 (公式文書は読めなかった) |
| Extended | XTEN | 2026-11-30 | 10 億 | 30%、TGE で全部解放 | 50% (12 か月動かせず、48 か月目まで) | 公式文書 |
| TRUE | TRUE | 2026-12-01 の予定 (実際に上場したかは未確認) | 未確認 | 未確認 | 未確認 | 二次情報 |
| Variational | VAR | **2026 年 Q4、日付は未発表** | 未公表 | 32%、TGE で全部解放 | 50% (12 か月動かせず、その後 3 年以上) | 公式ブログ |

補足:

- **Variational**: 公式ブログ (2026-09-24) で「TGE は 2026 年 Q4」。もとは Q3 の予定だった (二次情報)。配布の登録は 12-01 開始、締め切りは **2027-02-27 00:00 UTC**。それより前の「最初の締め切り」までに登録すると TGE 当日に届く。最初の締め切りの日付は未発表。米国・カナダ・中国・台湾は対象外 (CoinDesk 2026-12-02)。残りは「エコシステム 18%」。財務に入る収入の 100% で買って燃やす意向と書かれている。
- **Extended**: 発行体の開示 (CySEC に届け出た白書 v1.1、2026-11-28 付) で TGE は 2026-11-30。最初の予定は 11-02 だった。配布の受け取りには規約への同意が要り、期限は **2026-12-31 23:59 UTC**。TGE で動かせるのは約 32.9%。EU の利用者は上場時に Extended で XTEN の現物を売買できない。上場後の開示: バリデーター用に 1,000 万 XTEN を約 125 万ドルで買い付け、財務の買い戻し (予算 750 万ドルからその額を引いたもの、2027-04-30 まで、買ったぶんは燃やす)、Circle が 2 年かけて 750 万ドルぶんを買う約束 (2 年ロック)。
- **Extended のチーム分の解放の形は、公式の 2 つのページで食い違う** (トークンのページは「12 か月目に崖、その後 36 回の月割り」、発行体のページは「崖なしの月割りに変えた」)。12 か月目までは何も動かない点は同じ。
- **edgeX**: 公式のトークンのページでは、流通 35%・ロック 65%。買い戻して燃やした量は総量の 5.14% と表示されていた (閲覧時点)。配布については「一般の利用者に渡ったのは約 4% で、約 14% は提携先の財布に入った」という批判が報じられている (二次情報、未検証)。公式も「流動性を出した業者も配布を受け、12 か月のロックに同意した」と書いている。
- **Paradex**: 公式文書によると、手数料の純収入で DIME を買い戻すか、エコシステムの育成に使う。買い戻し用の口座は公開されている。
- **CoinGecko には VAR を名乗る別のトークンがある** (`variational-x`、時価総額 約 40 万ドル)。本物の VAR はまだ出ていない。名前だけで見分けない。

## 上場後の値動き

CoinGecko の公開 API、日次 (00:00 UTC) の値。取得は 2026-12-10 22:02 UTC。スクリプトは `scripts/new_dex_tokens.py`。
この期間は BTC が大きく下げた時期 (12-10 時点で約 47,000〜50,000 ドル)。

| トークン | 最初の日次の値 (日付) | 7 日後 | 30 日後 | いま | 期間中の最高値 (日次) から | 同じ期間の BTC | 時価総額 | FDV |
|---|---|---|---|---|---|---|---|---|
| LIT | 2.73 ドル (2025-12-30) | +10.1% | −27.6% | 1.96 ドル (−28.1%) | −63.1% (最高 5.32、2026-09-24) | −45.7% | 4.9 億ドル | 19.2 億ドル |
| DIME | 0.0503 ドル (2026-03-05) | −16.3% | −46.0% | 0.0195 ドル (−61.3%) | −72.1% (最高 0.0698、2026-10-11) | −34.9% | 400 万ドル | 1,900 万ドル |
| EDGE | 0.533 ドル (2026-03-31) | +73.2% | +122.3% | 0.169 ドル (−68.2%) | −88.8% (最高 1.51、2026-05-22) | −29.0% | 5,900 万ドル | 1.69 億ドル |
| GRVT | 0.276 ドル (2026-07-30) | +8.8% | −40.3% | 0.128 ドル (−53.8%) | −61.1% (最高 0.328、2026-08-11) | −25.9% | 1,500 万ドル | 1.28 億ドル |
| XTEN | 0.130 ドル (2026-11-30) | −23.1% | まだ | 0.165 ドル (+26.9%) | 0% (いまが最高) | −21.0% | 4,900 万ドル | 1.64 億ドル |

読み方と限界:

- **「最初の日次の値」は上場直後の高値ではない。** 上場当日の瞬間の高値はもっと高いことが多い (CoinGecko の最高値は LIT 7.86 ドル、GRVT 0.454 ドルで、どちらも上場当日)。配布を受けてすぐ売った人の値段とも違う。
- **5 銘柄しかなく、相場全体が下げた時期と重なる。** 「TGE のあとは下がる」と言い切れる数ではない。BTC より大きく下げたのは DIME・EDGE・GRVT、BTC より下げが小さいのは LIT、上がっているのは XTEN (ただし 11 日目)。
- **EDGE は 30 日で 2 倍以上になってから 9 割近く下げた。** 2026-06-02 に 1.14 ドルから 0.32 ドルへ急落したとの報道がある (運営は外部の相場操縦の可能性と説明。二次情報、未検証)。
- **DIME は 24 時間の売買が約 1 万ドルしかない** (CoinGecko、12-10)。値段はあっても売り買いはほぼできない。
- **XTEN は上場後に運営と Circle の買いが入っている** (上の補足)。11 日目の値はその影響を含む。
- 参考: 同じ API で直近 365 日 (2025-12-11 から) を見ると、ASTER は −58.1%、HYPE は +109.7%、BTC は −48.5%。ASTER と HYPE の上場はこの窓より前なので、上の表とは比べ方が違う。

## いまの規模

建玉は DefiLlama の公開 API (`/overview/open-interest`、2026-12-10 22 時 UTC ごろ取得)。出来高の API は有料になっていて取れなかったので、出来高は二次情報 (dexwatch の 12-10 の集計、CoinDesk)。

| DEX | 建玉 | 24 時間の出来高 (二次情報) | トークン |
|---|---|---|---|
| Hyperliquid | 50.1 億ドル | 約 119 億ドル | HYPE |
| trade.xyz (Hyperliquid の HIP-3) | 39.0 億ドル | 約 43.6 億ドル | 無し |
| Aster | 8.2 億ドル | 約 22.9 億ドル | ASTER |
| Variational | 5.3 億ドル | 約 28.9 億ドル (12-02 の CoinDesk は 35.8 億ドル) | VAR (未発行) |
| Lighter | 3.2 億ドル (Robinhood Chain 版が別に 1.2 億ドル) | 約 20.8 億ドル | LIT |
| GRVT | 2.6 億ドル | 未確認 | GRVT |
| QFEX | 1.8 億ドル | 未確認 | 無し |
| PopDEX | 1.2 億ドル | 約 2.4 億ドル | 無し |
| edgeX (V2) | 1.1 億ドル | 未確認 | EDGE |
| Ondo Perps | 0.99 億ドル | 約 5.4 億ドル | 無し |
| Extended | 0.64 億ドル (二次情報) | 約 2.6 億ドル | XTEN |
| Pacifica | 0.66 億ドル (二次情報) | 約 5.2 億ドル | 無し |

- **出来高 ÷ 建玉が大きい場は、ポイント目当ての回転売買が混ざっている可能性がある** (推測)。Variational は約 5 倍、Lighter は約 6.5 倍、Hyperliquid は約 2.4 倍。配布の前は出来高が膨らみ、配布のあとに減るかどうかは、このページでは測っていない (未測定)。
- DefiLlama の建玉の一覧には予測市場 (Kalshi、Polymarket) やオプション (Derive) も同じ表に入っている。上の表からは外した。

## 取引の仕組みと目立つ機能

### トークンを出した・出す DEX

**Variational (Omni)** — 公式文書で確認

- **板が無い。** 利用者が値段を求めると、運営側の資金プール (OLP) が 1 者だけで値段を返す (RFQ)。OLP がすべての取引の相手になる。
- **双方に「最後の確認」がある。** OLP は自分のリスクの上限に照らして断れる。利用者は自分で決めた滑りの上限を超えたら成立しない。指値は「OLP の出す値が指値を越えたら約定」という形。
- **売買の手数料は 0。** 収入は OLP の売り買いの幅 (スプレッド)。幅の 20% が運営の財務に入る (変わりうる)。入出金は 1 回 0.1 USDC。
- **損失の払い戻しの抽選**がある (1 ドルを超える損を確定するたびに一定の確率で戻る。確率は 2〜4%、原資はスプレッド収入の 10%)。この規則のページは読めず、数字は検索結果からの **二次情報**。
- OLP は外の取引所で持ち高を打ち消す (どこでかは書いていない)。外部からの預け入れはまだ受けていない (運営の資金だけ。将来ひらく意向)。
- Arbitrum 上、証拠金は USDC。550 以上の市場 (暗号資産・株・商品・為替・指数・Pre-IPO)。最大 50 倍。
- **funding の間隔が銘柄で違う** (1〜8 時間)。Bybit に上場していれば Bybit の間隔、無ければ Binance、どちらにも無ければ 1 時間。上限は 1 時間 2%。
- 清算は気配から 0.5% 不利な値で行われる。
- **売買の API は「先行公開」の段階。** 本番の入口は「近日」と書かれている。

**Extended** — 公式文書で確認。くわしくは [[Extended]]

- **板と RFQ の併用。** BTC・ETH・金などは板、ほとんどのアルトと個別株は RFQ (画面の板は参考表示で、業者が求めに応じて約定させる)。RFQ はいつも taker 手数料。
- **maker 手数料は全市場で 0。** taker は暗号資産 0.035%〜0.021%、株など (RWA) 0.015%〜0.0085%、現物 0.055%〜0.025% (30 日の出来高で下がる)。XTEN を預けると 5〜30% 引き。
- **USDC 以外も証拠金にできる** (cirBTC、wETH、EURC、金庫の持ち分 XVS)。現物と貸し借りもある。
- **金庫 (Vault) は保険基金と貸し手を兼ねる。** 値付けはしない (以前の値付けの役目は「終了」と書かれている)。最低 5 USDC、預けて 24 時間は出せない、上限 2 億 USDC。
- funding は 1 時間ごと。RFQ の銘柄は Binance か Hyperliquid の率に合わせる。
- 300 以上の市場、最大 100 倍。運営は元 Revolut の人たち。
- 決済のチェーンは Starknet から Circle の Arc に移った (2026-10-22)。**2026-12-14 に直した**: 前は「二次情報。公式の概要ページには Arc の名前が出てこない」と書いていたが、公式文書の移行の告知 (2026-10-26 更新) と技術解説・API の文書が Arc と日付を明記している。

**Paradex** — 公式文書で確認。くわしくは [[Paradex]]

- **個人 (画面から手で出す注文) は手数料 0。** perp・現物・オプションとも。代わりに **300 ms の遅延** と、1 秒 3 回・1 分 30 回の制限。
- **API などのプロ口座は有料で遅延なし。** maker 0.005%、taker 0.045%〜0.035% (14 日の出来高で下がる。公開 API の銘柄の設定は maker 0 / taker 0.02% で文書と合わず、どちらが引かれるかは未確認。2026-12-14 に足した。[[Paradex]])。DIME を預ける・DIME で払うなどの割引を重ねても下限は 0.0175%。制限は 1 秒 800 回。
- **RPI (個人向けの価格改善)**: 流動性を出す業者が、個人の成行とだけ当たる指値を置ける。約定の優先順位はいちばん低い。
- **注文・建玉・約定が外から見えない。** 運営のサーバー、自前のチェーン、Ethereum に載せるデータのどの段でも隠す。非常時に復号する鍵は「プライバシー評議会」(Paradex 財団、Paradex、Karnot) が持つ。
- 期日つきのオプション (ヨーロッパ型、USDC 決済、日・週・月の満期) がある。「無期限オプション」は公式文書では確かめられなかった (未確認)。
- 金庫は VTF と呼び、運用者が利益の 0〜20% を取る。perp・オプション・現物を 1 つの口座で運用する。
- Starknet の技術を使った自前のチェーン (zk ロールアップ)。funding の式は公式文書 (https://docs.paradex.trade/risk/funding-mechanism) にある: 6 か所の板で測ったプレミアムの重み付き中央値を、毎秒計算し直す ([[Paradex]])。**2026-12-14 に直した** (前は「式のページは見つからなかった」)。

**edgeX** — 公式文書で確認 (手数料の数字だけ二次情報)

- 板方式。V1 は StarkEx の仕組み、V2 は自前のロールアップ (EDGE Chain) で、**つなぎとして Arbitrum の技術を使っている** と公式が書いている。
- **eLP (金庫) が取引の相手になる。** 預けた人は、値付けの利益・清算の手数料・取引手数料の一部を受け取る。出すときは最大 2 日待つ。
- 手数料は 30 日の出来高で決まる。数字は公式の表が読めず、二次情報で maker 0.012% / taker 0.038%。
- Amber Group が育てた DEX。スマホのアプリに力を入れている (二次情報)。米国の人は使えない (二次情報)。

**GRVT** — くわしくは [[GRVT]]。**2026-12-14 に直した**: 前は「公式文書が読めず、すべて二次情報」と書いていたが、公式ヘルプ (help.grvt.io) は読めた。下の 1 つ目は公式ヘルプで確かめた。2 つ目と 3 つ目は二次情報のまま

- **照合は運営のサーバー、決済は zkSync の技術を使った自前のチェーン (Validium)。** 取引の中身は外から見えない。
- perp とオプションの板に加えて、組み合わせ取引の RFQ がある。
- **証拠金に利回りが付く**のを標準にしている。
- 本人確認 (KYC) の要否は未確認。

**Lighter** — くわしくは [[Lighter]]

- 板方式、zk ロールアップ。**標準口座は手数料 0 で、成行と取り消しに 300 ms の遅延。**
- Robinhood Chain 版が別にあり、DefiLlama では別の場として数えられている (建玉 1.2 億ドル)。

**Aster** — くわしくは [[Aster]]。**2026-12-14 に直した**: 前は「公式文書が読めず (403)、すべて二次情報」と書いていたが、公式文書は docs.asterdexcorp.com で読めた。隠し注文、Shield Mode (20〜1001 倍)、下のチェーンと買い戻しは公式文書で確かめた。開始の年月と、利回りの付く証拠金の銘柄名は二次情報のまま

- **隠し注文**: 指値が板に出ず、約定してから見える (2025-06 開始)。
- **Shield Mode**: 板に注文を出さない取引。BTC・ETH で最大 1001 倍 (2025-12 開始)。
- **利回りの付く資産を証拠金にできる** (asBNB、USDF)。
- 自前のチェーン (Aster Chain) の稼働は、公式のロードマップでは 2026-03-16 (予定日と断り書きがある)、告知の投稿は 03-17。実際に動き出した時刻は未確認。**手数料の 99% で ASTER を買い戻し、買った分は全部、預けた人 (veASTER) に配る。同じ量を運営の持ち分 (チームの割り当てから先) から燃やす** (2026-06-17 の変更、公式のトークンのページ)。買ったものを燃やすのではない。**2026-12-14 に直した** (前は「2026-03-17 稼働。手数料の 99% を買い戻しと焼却に回している」)。

**TRUE** — 二次情報

- Solana。照合は運営のシーケンサー、ブロックごとに zk の証明で Solana に決済する。
- perp・現物・株のトークン・予測市場・コピー取引を 1 つにまとめ、AI の道具を売りにしている。
- 監査の公開も報奨金制度も無いと、集計サイトが指摘している。

### まだトークンの無い DEX

| DEX | 仕組みと目立つ点 | 確認 |
|---|---|---|
| trade.xyz | **Hyperliquid の上に市場だけを作る (HIP-3)。** 株・指数・商品・為替・Pre-IPO の perp。USDC 建てで、為替の換算をしない。手数料は Hyperliquid の通常の 2 倍 (taker 0.09% / maker 0.03%) で、Hyperliquid と半分ずつ。「グロースモード」の市場はその 1/10。funding は 1 時間ごと、倍率 0.5。2026-10-29 に ICE と米国の規制下の perp 市場を作る計画を発表 (二次情報) | 公式文書 |
| Pacifica | Solana。板方式。maker 0.015% / taker 0.04% から。**自己資金だけで運営**。週 1,000 万ポイント (2025-09-04 から、式は非公開)。Print (仕組み商品)、Swarm・Atomic・Chase という注文の出し方、統合証拠金、金庫 | 公式文書 |
| Nado | Ink (Kraken の L2)。**現物・perp・貸し借りを 1 つの証拠金口座で**。照合は運営のサーバー (5〜15 ms)、決済は Ink にまとめて送る。taker 3.5 bp / maker 1 bp から、上位は maker に払い戻し。最大 20 倍。株のトークンを証拠金にできる。ポイントは第 2 期まで終了 | 公式文書 |
| Polymarket Perps | 予測市場の Polymarket の perp。指数・商品・暗号資産・株、Pre-IPO、**GPU の貸出料の perp**。taker 0.05% / maker 0.02% から、上位は maker に払い戻し。照合は運営。2026-09-03 開始 (二次情報)。2026-12-10 付の上場廃止の告知がある (中身は未読) | 公式文書 |
| Ondo Perps | 株・ETF の perp。**照合は Intel SGX の中、資金は自己管理ではない**。運営は Ondo Finance とは別の会社。米国・カナダ・パナマは不可。公式の文書に perp のページは無い | 二次情報 |
| Entropy | HIP-3。Pre-IPO・株・ETF の perp。2026-08 に 1,400 万ドルを調達 | 二次情報 |
| Arcus | Robinhood Chain。dYdX の人たちが作った。株のトークンの現物と、暗号資産・株の perp | 二次情報 |
| PopDEX | 自前のチェーン (Morph Tachyon) に板をまるごと載せる。バリデーターは許可制。監査はブリッジだけ | 二次情報 |
| SoDEX | 自前の L1。預かり資産は外部の保管業者 (Cobo、Ceffu、Coinbase Prime) | 二次情報 |
| Phoenix | Solana に板をまるごと載せる (Ellipsis Labs)。暗号資産と株で 94 市場 | 二次情報 |
| RISEx | RISE (Ethereum の L2) に板をまるごと載せる。招待制 | 二次情報 |
| TxFlow | 自前の L1 の Hyperliquid 型。チームは匿名、バリデーターは非公開。招待制 | 二次情報 |
| Bulk | Solana の板の perp。2026-09 から招待制で本番 | 二次情報 |
| QFEX | 建玉 1.8 億ドル (DefiLlama)。仕組みは未確認 | 未確認 |
| StandX | 証拠金が利回り付きの合成ドル (DUSD)。**2026-10-15 にトークンを取りやめ、10-20 から減らすだけ**。請求は 12-31 まで | 二次情報 |

### 機能を型で並べる

| 型 | 中身 | 例 |
|---|---|---|
| 板を持たない RFQ | 運営側の 1 者が値段を出し、全取引の相手になる。手数料 0、収入はスプレッド | Variational |
| 板と RFQ の併用 | 大きい銘柄は板、小さい銘柄と個別株は業者が求めに応じて約定 | Extended |
| 金庫が相手になる | 預けた資金が利用者の反対側に立つ | edgeX (eLP)、Hyperliquid (HLP)、Lighter (LLP) |
| 手数料 0 と遅延の引き換え | 個人は 0、代わりに 300 ms 遅らせる。速さが要る人は手数料を払う | Paradex、Lighter |
| 個人とだけ当たる指値 | 業者が個人の成行にだけ良い値を出せる | Paradex (RPI) |
| 損失の払い戻し | 損を確定すると抽選で戻る | Variational |
| 見えない取引 | 建玉・注文・清算の値段を外から読めない | Paradex、GRVT、Aster (隠し注文・Shield Mode) |
| 利回りの付く証拠金 | 証拠金のまま利回りが付く、利回り付きの資産を証拠金にする | GRVT、Aster、StandX |
| 何でも証拠金 | 現物・貸し借り・perp を 1 口座で | Nado、Extended、Pacifica |
| 他人の基盤に市場だけ作る | Hyperliquid の HIP-3 | trade.xyz、Entropy |
| 板をまるごとチェーンに載せる | 照合まで自前のチェーンで | PopDEX、Phoenix、RISEx、TxFlow |
| 株・為替・Pre-IPO・変わり種の perp | 暗号資産以外が主力になってきた | trade.xyz、Variational、Extended、Polymarket Perps (GPU の貸出料) |
| トークンを預けると手数料が下がる | 預ける量で段階的に | Extended、Paradex、Lighter |
| 収入で買い戻し | 買って燃やす、または育成に使う | Variational (意向)、Extended、Paradex、edgeX、Aster |

## bot で見るときの注意

- **「DEX」でも、照合は運営のサーバーという所がほとんど。** 約定の順番は運営が決める。止まったときに自分で引き出せる仕組み (脱出口) があるかは場ごとに違い、このページでは確かめていない (未確認)。
- **RFQ 型は板が無いので、板を前提にした作りはそのまま使えない。** Variational は相手が 1 者で、断られることがあり、値段の幅は相手が決める。売買の API もまだ先行公開。
- **手数料 0 の口座には遅延と回数の制限が付く。** Paradex の個人枠は 1 分 30 回で、画面から手で出す注文が前提。API の注文は既定でプロの扱い (手数料あり) になる。API でも、対話用のトークン (`POST /v1/auth?token_usage=interactive`) で出せば個人の扱い (手数料 0、300 ms の遅延、同じ回数の制限) で、回数を超えるとプロの扱いに切り替わる (**2026-12-14 に直した**。前は「API で動かすとプロ口座の手数料になる」)。
- **funding の間隔と式が場で違う。** Variational は銘柄ごとに 1〜8 時間、Extended の RFQ 銘柄は他所の率をなぞる。場をまたいで比べるときは時間あたりにそろえる ([[fundingの比較]])。
- **配布前の出来高は当てにしない。** ポイント目当ての売買が混ざる。板の厚みや値幅は、自分で測ってから使う。
- **新しいトークンは薄い。** DIME は 1 日 1 万ドル、GRVT・EDGE も 1 日 200 万ドル前後 (CoinGecko、12-10)。perp が他所にあるかも銘柄ごとに確かめる。
- **使える国が場ごとに違う。** Variational の配布は米国・カナダ・中国・台湾が対象外、Extended の XTEN の現物は EU で不可、Ondo Perps は米国・カナダ・パナマが不可。日本から正規に使えるかは、どの場も未確認。
- **偽物に注意。** TGE の前後は、同じ名前の別トークンや偽の請求ページが出る (上の VAR の例)。
- **新しい場は消えることがある。** StandX は 1 年たたずに畳んだ。Ostium の流出 ([[DEXの違い]]) のような事故もある。

## まだ調べていないこと

- TGE の前後で、その DEX の出来高・建玉・funding がどう変わるか (DefiLlama の出来高の API が有料になり、今回は取れなかった)。
- 上場当日の分足での値動き (このページは日次だけ)。
- 各トークンの perp がどこにあり、funding がどうなっているか。
- ロック解除の日程と値動きの関係 ([[実測結果]] の「大きいアンロックの直前」と同じ見方)。
- Variational の TGE の日付 (発表されたらこのページを直す)。

## 出典

特に書いていないものは 2026-12-11 に確認。

- 値段・時価総額・最高値 (公開 API): https://api.coingecko.com/api/v3/coins/{id} 、 https://api.coingecko.com/api/v3/coins/{id}/market_chart?vs_currency=usd&days=365&interval=daily (id は `lighter`、`paradex`、`edgex`、`grvt`、`extended-2`、`aster-2`、`hyperliquid`)
- 建玉 (公開 API): https://api.llama.fi/overview/open-interest
- Variational: https://www.variational.io/blog/var-tokenomics-and-tge-timing 、 https://docs.variational.io/variational-protocol/key-concepts/trading-via-rfq.md 、 https://docs.variational.io/omni/getting-started-with-omni.md 、 https://docs.variational.io/omni/trading/fees 、 https://docs.variational.io/omni/the-omni-liquidity-provider-olp.md 、 https://docs.variational.io/omni/trading/funding-rates.md 、 https://docs.variational.io/api-documentation/overview.md
- Variational の配布の登録 (報道): https://www.coindesk.com/markets/2026/12/02/world-s-second-largest-perp-dex-opens-registrations-for-its-var-token-airdrop 、 https://panews.io/articles/01a23425-c707-71ab-a03e-ee21282650b5
- Extended: https://docs.extended.exchange/xten/issuer-and-white-paper.md 、 https://docs.extended.exchange/xten/tokenomics.md 、 https://docs.extended.exchange/xten/airdrop-distribution.md 、 https://docs.extended.exchange/trading/overview.md 、 https://docs.extended.exchange/trading/trading-fees-and-rebates.md 、 https://docs.extended.exchange/earn/vault.md 、 https://docs.extended.exchange/trading/funding-payments.md
- Extended の Arc への移行 (報道): https://cryptobriefing.com/extended-migrates-arc-usdc-cirbtc-collateral/
- Extended の Arc への移行 (公式、2026-12-14 に足した): https://docs.extended.exchange/about-extended/migration-from-starknet-to-arc.md
- Paradex: https://docs.paradex.trade/trading/trading-fees 、 https://docs.paradex.trade/trading/trader-profiles 、 https://docs.paradex.trade/trading/rpi 、 https://docs.paradex.trade/trading/privacy 、 https://docs.paradex.trade/trading/dated-options/overview 、 https://docs.paradex.trade/vtfs/introduction.md 、 https://docs.paradex.trade/docs/getting-started/dime-utility 、 https://docs.paradex.trade/risk/funding-mechanism (2026-12-14 に足した)
- Paradex の TGE (発表文の転載): https://decrypt.co/359780/paradex-signals-upcoming-dime-token-generation-event
- edgeX: https://pro.edgex.exchange/en-US/tokenomics 、 https://edgex-1.gitbook.io/edgeX-documentation/community/edge-usdedge-token-allocation-utility-rights-and-risk-disclosures.md 、 https://edgex-1.gitbook.io/edgeX-documentation/edgex-v2/v2-technical-architecture.md 、 https://edgex-1.gitbook.io/edgeX-documentation/estrategy.md 、 https://edgex-1.gitbook.io/edgeX-documentation/trading/trading-fees.md
- edgeX の TGE と配布への批判 (報道): https://thedefiant.io/news/defi/amber-group-backed-perp-dex-edgex-to-launch-token-on-march-31 、 https://crypto.news/edgex-set-to-launch-edge-token-amid-transparency-concerns/ 、 https://www.kucoin.com/news/flash/edge-token-plummets-77-amid-suspected-market-manipulation
- GRVT (報道): https://www.kucoin.com/news/flash/grvt-announces-tge-details-grvt-airdrop-claims-open-on-july-30 、 https://www.kucoin.com/news/flash/grvt-announces-grvt-token-distribution-plan-boosts-community-airdrop-to-28 、 https://cryptobriefing.com/grvt-tge-unlock-schedule-disappointment/ 、 https://www.theblock.co/post/407075/grvt-and-the-rise-of-composable-onchain-wealth
- GRVT (公式ヘルプ、2026-12-14 に足した): https://help.grvt.io/en/articles/9588408-getting-started-with-grvt 、 https://help.grvt.io/en/articles/15885124-what-does-self-custody-of-funds-mean-on-grvt
- Aster (発表文の転載): https://www.theblock.co/press-releases/aster-launches-hidden-orders-invisible-orders-visible-advantage-359178 、 https://cointelegraph.com/press-releases/aster-launches-shield-mode-a-protected-high-performance-trading-mode-for-on-chain-traders
- Aster (公式文書、2026-12-14 に足した): https://docs.asterdexcorp.com/overview/roadmap.md 、 https://docs.asterdexcorp.com/usdaster-token/tokenomics.md 、 https://docs.asterdexcorp.com/trading/perpetuals/order-types/hidden-order-and-hidden-position.md 、 https://docs.asterdexcorp.com/trading/shield-mode/user-tutorial.md
- trade.xyz: https://docs.trade.xyz/perpetuals 、 https://docs.trade.xyz/perpetuals/mechanics/fees 、 https://docs.trade.xyz/perpetuals/mechanics/funding
- Pacifica: https://docs.pacifica.fi/ 、 https://docs.pacifica.fi/trading-on-pacifica/trading-fees.md 、 https://docs.pacifica.fi/programs/points-program.md
- Nado: https://docs.nado.xyz/ 、 https://docs.nado.xyz/core/fees-and-rebates.md
- Polymarket Perps: https://docs.polymarket.com/perps/overview.md 、 https://docs.polymarket.com/perps/learn-about-trading/fees.md
- TRUE: https://github.com/DefiLlama/dimension-adapters/pull/9292 、 https://www.coindesk.com/press-release/2025/09/10/true-announces-usdtrue-token-sale-to-build-the-first-ai-native-perpetuals-dex-on-solana
- 新しい DEX の集計 (二次情報、紹介料のリンクがあるサイト。12-10 の集計): https://dexwatch.com/new-dexes/
- ポイントと配布の集計 (二次情報、11-10 の集計): https://fundingview.app/airdrops

読めなかったもの: GRVT の公式文書 (docs.grvt.io は名前が引けず、GitBook は中身が返らなかった。2026-12-14 に help.grvt.io で読めた)、Aster の公式文書 (403。2026-12-14 に docs.asterdexcorp.com で読めた)、Variational の損失の払い戻しのページ (404)、edgeX の手数料の表 (画面の描画が要る)、DefiLlama の出来高の API (有料)。

## 検証

未検証 (書いた本人だけ)。
