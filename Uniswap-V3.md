# Uniswap V3

確認日: 2026-12-06 (数字はこの日に公式文書か公開 RPC で確かめたもの。確かめられなかったものは「未確認」と書いてある)

## ひとことで

- オンチェーンの現物 DEX。板ではなく **AMM (集中流動性)**。プールの手数料は段階制で、払うのは取る側だけ。
- このリポジトリのコードは、Arbitrum・Base・Optimism の **WETH/USDC (手数料 0.05% のプール) の見積もりを QuoterV2 から読むだけ** (`tbf/arb`、`docs/arb.md`)。発注はしていない。
- **プロトコル手数料は 3 チェーンとも有効** (プールの手数料の 4 分の 1 か 6 分の 1。LP の取り分から出るので、取る側の負担は変わらない)。
- **一番厚いプールはチェーンで違う。** 確認時、Arbitrum は 0.05%、Base と Optimism は 0.3% が厚かった。Optimism の 0.05% は 1 WETH で約 0.26% 滑った。
- 取引の順番は 3 チェーンとも **優先手数料の高い順**。Arbitrum の Timeboost は廃止済み、Base の Flashblocks も 2026-11-05 に廃止 (200ms ブロックに)。
- 最小注文は無く、実質の下限はガス代。公開 RPC のレート制限は 3 チェーンとも数字が非公表。
- funding も清算も無い (現物の交換だけ)。
- エッジがあるかどうかの話は [[DEXの違い]]・[[チェーンの違い]]・[[プロトコル固有の取りこぼし]] にある。このページは仕様だけ。

## 仕組み

- **AMM で、全部オンチェーン。** 板も注文も無い。プール (トークン 2 つ + 手数料の段階 1 つごとに 1 個のコントラクト) に流動性の提供者 (LP) が資金を置き、取る側はそのプールと交換する。
- **集中流動性:** LP は「この価格の範囲だけ」と決めて資金を置く。いまの価格がその範囲に入っている資金だけが交換に使われ、手数料をもらう。だから厚みは価格の場所によって違い、価格が動くと変わる。
- **tick:** 価格は `1.0001^tick` で表す。tick 1 つで価格が約 0.01% 動く。LP が範囲の端に使える tick は `tickSpacing` の倍数だけ。
- **手数料の段階と tickSpacing** (3 チェーンの Factory の `feeAmountTickSpacing` を読んだ実値、2026-12-06):

| 手数料 | コード上の値 (`fee`) | tickSpacing | 範囲の端の刻み (価格) |
|---|---|---|---|
| 0.01% | 100 | 1 | 約 0.01% |
| 0.05% | 500 | 10 | 約 0.10% |
| 0.3% | 3000 | 60 | 約 0.60% |
| 1% | 10000 | 200 | 約 2.0% |

  公式文書は「標準は 0.05% / 0.3% / 1%、追加の段階はガバナンスが有効にできる」と書く。0.01% は後から足された段階で、3 チェーンとも有効だった。
  **Base だけ、さらに 0.02% (tickSpacing 4)・0.03% (6)・0.04% (8) が有効** (Factory の実値。Arbitrum と Optimism では無効)。Base の WETH/USDC にもこの 3 段階のプールはあるが、残高は数百ドル分でほぼ空だった。試した範囲 (0.001%〜2% の 10 通り) の外に段階があるかは未確認。
- **同じ組でも段階ごとに別のプール**で、価格も厚みも少しずつ違う。裁定する人がそろえているだけ。

### 見積もり (QuoterV2)

- QuoterV2 は「この量を交換したらいくら返るか」を、実際のプールで交換を試して巻き戻すことで答えるコントラクト。状態は変えないので `eth_call` で呼ぶ (トランザクションは送らない、ガス代もかからない)。
- コードが使っているのは `quoteExactInputSingle((tokenIn, tokenOut, amountIn, fee, sqrtPriceLimitX96))` (売る量を決める) と `quoteExactOutputSingle((tokenIn, tokenOut, amount, fee, sqrtPriceLimitX96))` (受け取る量を決める)。`sqrtPriceLimitX96 = 0` は「価格の制限なし」。
- 返り値は 4 つ: 交換後の量、交換後の価格 (`sqrtPriceX96After`)、またいだ tick の数 (流動性の端になっている tick だけ数える)、ガスの見積もり。**プールの手数料と価格の滑りは返り値に含まれている。** 含まれていないのはガス代と、ルーターを通す分の上乗せのガス。
- 見積もりは「そのブロックの時点」の値。次のブロックで誰かが先に交換すれば変わる。

実際に呼んだ例 (WETH を売って native USDC を受け取る。2026-12-06 22:50 日本時間、ETH 約 1,411 ドル):

| チェーン | 段階 | 0.1 WETH | 1 WETH | 3 WETH | 10 WETH | ガスの見積もり (1 WETH) |
|---|---|---|---|---|---|---|
| Arbitrum | 0.05% | 1,411.66 | 1,411.57 | 1,411.37 | 1,410.69 | 106,013 |
| Arbitrum | 0.3% | 1,408.17 | 1,407.10 | 1,404.72 | 1,396.41 | 106,110 |
| Base | 0.05% | 1,411.76 | 1,411.58 | 1,411.17 | 1,409.75 | 111,610 |
| Base | 0.3% | 1,408.25 | 1,408.25 | 1,408.24 | 1,408.21 | 72,966 |
| Optimism | 0.05% | 1,411.00 | 1,407.32 | 1,398.55 | 1,367.11 | 98,574 |
| Optimism | 0.3% | 1,408.37 | 1,408.21 | 1,407.87 | 1,406.67 | 98,562 |

(数字は 1 WETH あたりの受け取り USDC。1 回だけの観測)

- **Optimism の 0.05% は薄い。** 1 WETH で約 0.26%、10 WETH で約 3.1% 滑った。同じ時刻の 0.3% のプールは 10 WETH でも約 0.12%。3 WETH 以上なら 0.3% のほうが手取りが多かった。
- Base も 10 WETH では 0.05% と 0.3% の手取りがほぼ並ぶ。小さいサイズは 0.05% が有利。

## 手数料

払うのは取る側だけで、maker / taker の区別は無い (LP が maker に当たり、手数料をもらう側)。

| 何に | いくら | 誰に |
|---|---|---|
| プールの手数料 | 段階のとおり 0.01 / 0.05 / 0.3 / 1% (入れる側のトークンから引かれる) | LP とプロトコル |
| プロトコル手数料 | **有効。** プールの手数料の中から取る (取る側の負担は増えない) | Uniswap のプロトコル |
| ガス代 | チェーンごと (下の節) | チェーン |
| フロントエンドの手数料 | 0% と報じられている (下) | Uniswap Labs |

- **プロトコル手数料 (公式の表):** 0.01% の段階は LP 0.0075% + プロトコル 0.0025%、0.05% は 0.0375% + 0.0125%、0.3% は 0.25% + 0.05%、1% は 0.8334% + 0.1666%。つまり 0.01% と 0.05% は 4 分の 1、0.3% と 1% は 6 分の 1 がプロトコルの取り分。公式は「現在の展開では v3 の全プールで有効」と書く。
- **オンチェーンで確かめた:** 上の表の native USDC のプールは 3 チェーンとも `slot0.feeProtocol` が 4 (0.01% と 0.05%) か 6 (0.3% と 1%) で、公式の表と合う。ただし Optimism の USDC.e の 0.05% / 0.3% / 1% のプールは 0 (取られていない) だった。段階の既定値をプールに反映する操作がプールごとに要るらしい (理由は未確認)。
- **取る側の見積もりには影響しない。** 影響するのは LP の取り分 (4 分の 1 か 6 分の 1 減る) で、長い目では流動性が他へ移る理由になる。
- 段階の料率はプールごとに固定で、v3 では動かない (相場で変わる手数料は v4 の話)。
- **フロントエンドの手数料:** Uniswap Labs の画面・ウォレット・API が上乗せしていた手数料は、2025-12-27 から 0% と報じられている。公式のサポートページは自動取得を拒まれて原文を読めておらず、**検索の要約でしか確かめていない**。コントラクトを直接呼ぶ bot には、もともと関係が無い。

## 公式アドレス (3 チェーン)

出典は公式のデプロイ一覧 (末尾)。**チェーンごとにアドレスが違う** (公式も「同じだと思い込むな」と書いている)。Base は Factory も QuoterV2 も別。

| | Arbitrum (42161) | Base (8453) | Optimism (10) |
|---|---|---|---|
| UniswapV3Factory | `0x1F98431c8aD98523631AE4a59f267346ea31F984` | `0x33128a8fC17869897dcE68Ed026d694621f6FDfD` | `0x1F98431c8aD98523631AE4a59f267346ea31F984` |
| QuoterV2 | `0x61fFE014bA17989E743c5F6cB21bF9697530B21e` | `0x3d4e44Eb1374240CE5F1B871ab261CD16335B76a` | `0x61fFE014bA17989E743c5F6cB21bF9697530B21e` |
| SwapRouter02 | `0x68b3465833fb72A70ecDF485E0e4C7bD8665Fc45` | `0x2626664c2603336E57B271c5C0b26F421741e481` | `0x68b3465833fb72A70ecDF485E0e4C7bD8665Fc45` |
| UniversalRouter | `0xa51afafe0263b40edaef0df8781ea9aa03e381a3` | `0x6fF5693b99212Da76ad316178A184AB56D299b43` | `0x851116d9223fabed8e56c0e6b8ad0c31d98b3507` |
| Permit2 | `0x000000000022D473030F116dDEE9F6B43aC78BA3` | 同じ | 同じ |

- QuoterV2 の 3 つは、リポジトリの `arb.toml` に書いてある値と一致した。
- 公式は UniversalRouter を「いまの推奨の入口」としている。UniversalRouter は版が上がるとアドレスが変わるので、使う前に公式の一覧を見直す。

## WETH/USDC のプール (実測)

公開 RPC で Factory の `getPool` と各プールの `slot0` / `liquidity` / `tickSpacing`、トークンの `balanceOf` を読んだ値。
取得: 2026-12-06 22:49 (日本時間)、各チェーンの最新ブロック。ETH は約 1,411 ドル。相場の状況 (急変の直後かどうか) は確かめていない。
「残高」はプールが持っているトークンの量で、いまの価格の近くにある厚みそのものではない (目安)。

Arbitrum (WETH `0x82aF…Bab1`)

| 相手 | 手数料 | プール | 残高 WETH | 残高 USDC |
|---|---|---|---|---|
| native USDC `0xaf88…5831` | 0.01% | `0x6f38e884725a116c9c7fbf208e79fe8828a2595f` | 51.5 | 5,370 |
| native USDC | **0.05%** | `0xc6962004f452be9203591991d15f6b388e09e8d0` | 10,991 | 2,054,919 |
| native USDC | 0.3% | `0xc473e2aee3441bf9240be85eb122abb059a3b57c` | 1,671 | 107,746 |
| native USDC | 1% | `0x42fc852a750ba93d5bf772ecdc857e87a86403a9` | 40.6 | 3,794 |
| USDC.e `0xFF97…5CC8` | 0.05% | `0xc31e54c7a869b9fcbecc14363cf510d1c41fa443` | 281 | 124,455 |
| USDC.e | 0.3% | `0x17c14d2c404d167802b16c450d3c99f88f2c4f4d` | 99.9 | 55,352 |

Base (WETH `0x4200…0006`)

| 相手 | 手数料 | プール | 残高 WETH | 残高 USDC |
|---|---|---|---|---|
| native USDC `0x8335…2913` | 0.01% | `0xb4cb800910b228ed3d0834cf79d697127bbb00e5` | 133 | 28,987 |
| native USDC | **0.05%** | `0xd0b53d9277642d899df5c87a3966a349a798f224` | 2,528 | 552,461 |
| native USDC | 0.3% | `0x6c561b446416e1a00e8e93e221854d6ea4171372` | 35,602 | 20,942,176 |
| native USDC | 1% | `0x0b1c2dcbbfa744ebd3fc17ff1a96a1e1eb4b2d69` | 116 | 49,349 |
| USDbC `0xd9aA…b6CA` | 0.05% | `0x4c36388be6f416a29c8d8eee81c771ce6be14b18` | 12.2 | 8,512 |

Optimism (WETH `0x4200…0006`)

| 相手 | 手数料 | プール | 残高 WETH | 残高 USDC |
|---|---|---|---|---|
| native USDC `0x0b2C…Ff85` | 0.01% | `0xeb0d8d9e19b749efb20c67d71ee50b46dfe5755f` | 0.0 | 17 |
| native USDC | **0.05%** | `0x1fb3cf6e48f1e7b10213e7b6d87d4c073c7fdb7b` | 112 | 32,466 |
| native USDC | 0.3% | `0xc1738d90e2e26c35784a0d3e3d8a9f795074bca4` | 882 | 529,466 |
| native USDC | 1% | `0xd4cb5566b5c16ef2f4a08b1438052013171212a2` | 4.9 | 2,680 |
| USDC.e `0x7F5c…1607` | 0.05% | `0x85149247691df622eaf1a8bd0cafd40bc45154a9` | 39.3 | 29,143 |
| USDC.e | 0.3% | `0xb589969d38ce76d3d7aa319de7133bc9755fd840` | 49.3 | 46,664 |

(太字はコードが見積もりを取っている段階。残高の小さい bridged 側のプールは一部省いた)

- **厚いプールはチェーンで違う。** Arbitrum は 0.05% が一番厚いが、Base と Optimism は 0.3% のほうがずっと厚い (残高で見て Base は約 14 倍、Optimism は約 8 倍)。0.05% だけを見ると、Base と Optimism では大きめのサイズで価格が滑りやすい。
- **native USDC と bridged USDC は別のトークンで、プールも別。** Arbitrum と Optimism の bridged は「USDC.e」、Base は「USDbC」。どのチェーンでも流動性は native 側に寄っている。アドレスを取り違えると薄いプールの見積もりを読むことになる。
- リポジトリの `arb.toml` の USDC は 3 チェーンとも native 側のアドレスだった。

## 最小注文単位と刻み

- **最小の注文量は無い。** コントラクトはトークンの最小単位 (WETH は 1e-18、USDC は 1e-6) まで受ける。実質の下限はガス代で、ガス代より小さい利益の交換は損になる。
- **価格の刻みも板のような意味では無い。** 価格は連続に動く。あるのは LP の範囲の端の刻み (tickSpacing、上の表) だけで、取る側には「tick をまたぐとその先の厚みが変わり、ガスが少し増える」という形で効く (上の見積もりの例で、またいだ tick が増えるとガスの見積もりが約 10.6 万 → 13.6 万 → 18.4 万と増えている)。
- 指値注文は無い。受け取りの下限 (`amountOutMinimum`) か価格の上限 (`sqrtPriceLimitX96`) を付けて、条件を満たさなければ失敗させる。失敗してもガス代は取られる。

## チェーンごとのブロック・並び順・ガス代

3 チェーンとも、1 社が動かすシーケンサーが取引の順番を決める。いまは 3 つとも **優先手数料 (priority fee) の高い順** で、先着順ではない。

| | Arbitrum One | Base | OP Mainnet |
|---|---|---|---|
| ブロックの間隔 (公式) | 250ms (混むと最大で毎秒 8 ブロック) | 200ms | 2 秒 (公式の数字は未確認。下は実測) |
| 実測 (直近 1,000 ブロックの平均、2026-12-06 22:49) | 0.253 秒 | 0.200 秒 | 2.000 秒 |
| 並び順 | 優先手数料の競り (PGA)。125ms の回を 1 ブロックに 2 回。同額なら到着順 | 優先手数料の高い順。ブロックを作り始めた時点で届いていた取引だけが対象 | 優先手数料の高い順 |
| 公開の待ち行列 (mempool) | 非公開 | P2P では流れない (ただし送り先の RPC 業者には見える) | 未確認 |
| base fee (実測、同じ時刻) | 0.021 gwei | 0.005 gwei (公式の下限と同じ値) | ほぼ 0 (0.0000078 gwei) |
| ガス代のほかにかかるもの | L1 に書く分 | L1 に書く分 (公式: ふつう L2 の実行分より高い) | L1 に書く分 + operator fee |

- **Arbitrum の Timeboost は廃止済み。** 2025-04 から使っていた「60 秒ごとの優先レーンを競り落とす」方式 (それ以外は先着順 + 200ms の遅れ) をやめ、優先手数料の競り (PGA) に替えた。公式文書に「PGA は Arbitrum One で有効。優先レーンと遅れは廃止」とある。切り替えの日付は未確認。古い記事の「Arbitrum は先着順」「Timeboost」という説明は、もう当てはまらない。
- Arbitrum の PGA には、優先手数料ゼロの取引も数ブロックで入るように順位を少しずつ上げる仕組みがある (払う額は変わらない)。
- **Base は Flashblocks をやめた。** 2026-11-05 の Denim で「2 秒のブロック + 200ms の先出し」から「200ms ごとに普通のブロック」に変わった。Flashblocks 用の接続先は 2026-11-19 に閉じられた。`"pending"` を指定した読み取りも使えなくなったと公式にある。
- Base は前のブロックが届いてから次のブロックの締め切りまで約 80ms (公式の説明)。米国東部 (us-east-1) に近いほど有利と公式が書いている。日本の VPS からは、前のブロックを見て次のブロックに入れる競争には間に合わない前提で考える。
- OP Mainnet は 2026-05-26 から最長 4 週間、「預けた量 (stake) で順番が決まる」実験をしたと公式にある。終わった後は優先手数料順に戻ると書かれているが、いまどちらかは公式が「告知を確かめよ」としている。
- **ガス代の目安 (実測の値からの計算。1 回だけの観測):** 交換 1 回を 16 万ガス (QuoterV2 の見積もり約 10 万 + ルーターなどの上乗せ) とすると、L2 の実行分は Arbitrum で約 0.005 ドル、Base で約 0.001 ドル、OP でほぼ 0。これに L1 に書く分が乗る (L1 の混み具合で変わる。今回は測っていない)。平時はどれも 1 回数セント以下だが、混むと base fee は上がる (Base は倍になるのに最短で約 35 秒と公式にある)。
- Base の公式は base fee の下限を 0.005 gwei としている。Arbitrum の下限は未確認。

## API のレート制限

Uniswap V3 自体に API は無い。読むのはチェーンの RPC (か、索引サービスのサブグラフ) で、制限はそちら側のもの。

| 読み先 | 公式の言い方 | 数字 |
|---|---|---|
| Arbitrum の公開 RPC `arb1.arbitrum.io/rpc` | 開発と少量の読み取り向け。稼働・遅延・レート制限の保証は無い。頼るなら業者か自前のノードを | 公表なし |
| Base の公開 RPC `mainnet.base.org` | 無料、レート制限あり、ベストエフォート。本番には向かない。2026-10-08 に読み取りの制限を下げ、`debug` / `trace` / `txpool` を外した | 公表なし (未確認) |
| OP Mainnet の公開 RPC `mainnet.optimism.io` | 「厳しくレート制限」。WebSocket は使えない。本番には向かない | 公表なし |
| サブグラフ (The Graph) | 無料の hosted 版は廃止。分散ネットワーク経由で API キーが要る。公式が挙げる公開の配置は「公式のものではなく、保守されているとは限らない」 | 料金・制限は The Graph 側 (未確認) |

- **3 つとも制限の数字を公表していない。** 「何秒おきなら安全」とは言えない。公開 RPC に頼る監視は、429 や時間切れが返る前提で作り、長く回すならキー付きの業者の RPC にする (`arb.toml` のコメントも同じことを書いている)。
- 2026-12-06 に各 RPC を数十回たたいた範囲では 3 つとも失敗しなかった (1 回の観測で、上限を測ったものではない)。応答ヘッダにレート制限の残量は出ていなかった。
- 見積もりは 1 回の JSON-RPC にまとめて送れる (コードもまとめて送っている)。まとめた件数がどう数えられるかは未確認。
- サブグラフは索引が数ブロック遅れることがあるので、いまの価格を読む用途には RPC を使う。過去の出来高や約定の集計に向く。

## funding

**無い。** 現物の交換だけで、持ち高にかかる定期の支払いは無い。

## 清算

**無い。** 証拠金もレバレッジも無い。交換は 1 つのトランザクションの中で全部成立するか、全部取り消されるかのどちらか。

(LP として資金を置く側には、価格が動くと不利な側のトークンが増える損がある。清算ではないが、取る側のこのページの対象外。[[DEXの違い]] の 6)

## V4・UniswapX との関係

- **V3 のコントラクトは変えられない** ので、V4 が出ても V3 のプールはそのまま動き続ける。流動性がどちらにあるかはプールごとに違う。
- **V4:** 手数料の段階が無く、0〜100% を 0.0001% 刻みで決められ、hook で動的にもできる。プロトコル手数料は取る側に上乗せ (V3 は LP の取り分から)。全プールを 1 つのコントラクト (PoolManager) が持つ。見積もりは V4 用の Quoter で、V3 の QuoterV2 では読めない。3 チェーンとも配置済み (公式のデプロイ一覧に PoolManager がある)。
- **WETH/USDC の流動性が V4 にどれだけ移ったかは未確認。** V3 だけを見ていると、そのチェーンで一番良い価格を見ていない可能性がある。
- **UniswapX:** プールではなく、注文を業者 (フィラー) が埋める方式。公式の表では Arbitrum と Base は「RFQ + 独占時間つきの値下がり式の競り」(ブロック数で時間を測る)。OP Mainnet はこの表に載っていない。Uniswap の画面から出た注文の一部はプールを通らずこちらで約定するので、プールの出来高 = 全部の出来高ではない。個人がフィラーになれるかは [[DEXの違い]] の 5。
- **ルーター:** 公式の推奨は UniversalRouter (V2・V3・V4 をまとめて通せる)。SwapRouter02 は V3 までの古い入口で、動きはする。

## 既知の障害・事故

Uniswap V3 のコントラクト自体が止まった・破られたという公式の記録は、今回の調査では見つけていない (「無かった」と確かめたわけではない。未確認)。止まるのはチェーンの側で、シーケンサーが止まるとそのチェーンのプールは誰も触れなくなる。

| 日付 (UTC) | チェーン | 何が起きたか | 止まった長さ | 出典 |
|---|---|---|---|---|
| 2021-09-14 | Arbitrum | シーケンサーが停止 | 約 45 分 | Offchain Labs の報告 (原文は取得を拒まれ、検索の要約で確認) |
| 2022-01-09 | Arbitrum | シーケンサーの機械の故障。予備も更新中で切り替わらず | 記事は「約 7 時間」(公式の数字は未確認) | Cointelegraph (二次) |
| 2023-04-14 | OP Mainnet | 読み取り用の複製が落ち、ブロックの配信が停滞 (シーケンサー自体は無事) | 17 分 (一部停止) | Optimism の status |
| 2023-12-15 | Arbitrum | inscription の急増でシーケンサーが取引を中継できなくなった | 停止は約 88 分 (米東部 10:29〜11:57)。ガス代が落ち着くまで含めると status 上は 4 時間 7 分 | Arbitrum の status |
| 2024-02-15 | OP Mainnet | 最新ブロック (unsafe head) が進まなくなった | 2 時間 13 分 | Optimism の status |
| 2024-05-26 | OP Mainnet | L1 のノードが不安定で blob が読めず、最新ブロックが停滞 | 一部停止 32 分 (収束まで 1 時間 22 分) | Optimism の status |
| 2025-08-05 | Base | シーケンサーの自動交代に失敗 | 33 分 | The Block (二次。Base の事後報告の引用) |
| 2026-03-04 | OP Mainnet | ブロック作りの部品の間の通信の不調で、遅延と断続的な停止 | 10 分 | Optimism の status |
| 2026-06-25・26 | Base | シーケンサーのブロック作りのバグで、他のノードが受け取れないブロックができた | 116 分と、翌日 20 分 | Base の事後報告 |

- この表は見つけた分だけで、全部ではない (2023-06 の Arbitrum、2023-09 の Base など、一次情報で日付と長さを確かめられなかったものは載せていない)。
- **止まっている間:** 取引を送ってもエラーになる (Base の報告では、待ち行列があふれて `eth_sendRawTransaction` が拒まれた)。プールの価格はその間動かず、再開した瞬間に外の相場との差が一気に埋められる。
- **見積もりは止まっていても返る。** RPC は最後のブロックの状態で `eth_call` に答えるので、QuoterV2 の値は古いまま出続ける。ブロック番号かブロックの時刻が進んでいるかを一緒に見ないと、止まったチェーンの古い価格を「差がある」と読んでしまう。
- 公開 RPC の仕様も変わる: Base は 2026-10-08 に公開 RPC の読み取り制限を下げ、2026-11-05 に Flashblocks をやめた。Arbitrum は取引の送り方 (シーケンサーの窓口の待ち行列・時間切れ) を新しくする途中と公式にある。
- 各チェーンの状況: [status.arbitrum.io](https://status.arbitrum.io) / [status.base.org](https://status.base.org) / [status.optimism.io](https://status.optimism.io)

## bot で使うときの注意

- **アドレスはチェーンごとに確かめる。** Base は Factory も QuoterV2 もルーターも他の 2 つと違う。USDC は native と bridged で別物。
- **一番厚い段階はチェーンで違い、時期でも変わる。** 0.05% に決め打ちすると、Base と Optimism では薄い側を見ていることがある (上の実測)。複数の段階を見積もって比べるほうが安全。V4 のプールは QuoterV2 では見えない。
- **見積もりは約束ではない。** そのブロックの時点の計算で、自分の取引が入るまでに他人の取引が先に入れば変わる。発注するなら受け取りの下限 (`amountOutMinimum`) を必ず付ける。下限を割ると取引は失敗し、ガス代だけ払う。
- **見積もりにはプールの手数料と滑りが入っているが、ガス代は入っていない。** L2 では L1 に書く分が別にかかり、`eth_gasPrice` × ガス量には出てこない (Base と OP は `GasPriceOracle` (`0x4200…000F`) の `getL1Fee` で見積もれる)。
- **順番は優先手数料で決まる (3 チェーンとも)。** 同じ差を狙う相手は優先手数料を積んでくる。先着順を前提にした古い説明や、Arbitrum の Timeboost を前提にした設計は、いまは当てはまらない。
- **待ち行列は見えにくいが、守られているわけではない。** Base の公式は「P2P では流れないが、送り先の RPC 業者には見え、業者によっては注文の流れを外に渡す」と書く。信頼できる送り先を選ぶ。
- **サンドイッチ (前後を挟まれる) の危険:** 下限をゆるく付けた大きめの交換は、挟まれると下限いっぱいまで悪い価格で約定する。下限はきつめに、サイズは厚みに対して小さく。
- **巻き戻り (リオーグ):** L2 のブロックは、まずシーケンサーが出した段階 (unsafe)、次に L1 に書かれた段階 (safe)、最後に L1 で確定した段階 (finalized) と進む。ふだんはシーケンサーの出したとおりになるが、OP の公式は「L1 への書き込みが期限に間に合わないと L2 が組み直される」と書く。2 つのチェーンで片方ずつ約定させる形だと、片方だけ消える危険が残る。
- **片方だけ約定する危険:** チェーンをまたぐ 2 つの交換は同時には成立しない (1 つのチェーンの中の交換は「全部か無か」だが、またぐと別々)。片方が失敗・遅延すると、持ち高が残る。
- **シーケンサーが止まると何もできない。** 止まったチェーンのプールでは、損切りも手仕舞いもできない。L1 から強制的に取引を入れる道は公式にあるが、遅く、bot の手段にはならない。
- **トークンの承認:** 発注するにはルーター (または Permit2) にトークンを使う許可を出す。許可は必要な分だけにする。
- **公開 RPC は制限の数字が非公表で、予告つきで絞られることがある。** 止まって困る監視はキー付きの RPC に。RPC が返すブロック番号が進んでいるかを常に確かめる。
- エッジがあるか (L2 間の価格差が個人に残っているか) は [[チェーンの違い]] の「対象外」と [[実測結果]] を見る。このページの仕様からは、Base は 200ms・優先手数料順・米国東部が有利で、遠い場所の秒単位の bot が前のブロックに反応して勝つ余地は小さい、ということまでは言える。

## 未確認のまま残したこと

- Uniswap Labs のフロントエンドの手数料の現在値 (公式サポートページの原文を読めていない)
- 3 チェーンで v3 のプロトコル手数料が有効になった日付と、Optimism の USDC.e のプールで 0 のままになっている理由
- Arbitrum が Timeboost から PGA に切り替えた日付、Arbitrum の base fee の下限
- OP Mainnet のブロック間隔の公式の数字 (実測は 2.000 秒)、いまの並び順が優先手数料順に戻っているか、待ち行列が公開かどうか
- 公開 RPC・サブグラフのレート制限の具体的な数字 (3 チェーンとも非公表)。まとめて送る JSON-RPC の数え方
- L1 に書く分のガス代の実額 (今回は測っていない)
- WETH/USDC の流動性と出来高が V3・V4・UniswapX のどこにどれだけあるか。プールごとの出来高
- Uniswap V3 のコントラクト自体の事故の有無 (探した範囲では見つからなかった、まで)
- 2021-09・2022-01 の Arbitrum、2025-08 の Base の障害は二次情報。2023-06 の Arbitrum、2023-09 の Base は確かめられず表に入れていない

## 出典

すべて確認日 2026-12-06。docs.uniswap.org は developers.uniswap.org に転送される。

Uniswap (公式)
- デプロイ一覧: [Arbitrum](https://developers.uniswap.org/docs/protocols/v3/deployments/v3-arbitrum-deployments) / [Base](https://developers.uniswap.org/docs/protocols/v3/deployments/v3-base-deployments) / [Optimism](https://developers.uniswap.org/docs/protocols/v3/deployments/v3-optimism-deployments) / [v4](https://developers.uniswap.org/docs/protocols/v4/deployments)
- 手数料: [Fees](https://developers.uniswap.org/docs/get-started/concepts/fees) / [Protocol Fee Configuration](https://developers.uniswap.org/docs/protocols/protocol-fee/concepts/fees)
- QuoterV2: [IQuoterV2.sol](https://github.com/Uniswap/v3-periphery/blob/main/contracts/interfaces/IQuoterV2.sol) (引数と 4 つの返り値はこの原文と、実際に呼んだ結果の両方で確かめた)
- [Subgraphs Overview](https://developers.uniswap.org/docs/ecosystem/subgraphs/overview) / [UniswapX Auction Types](https://developers.uniswap.org/docs/liquidity/uniswapx/concepts/auction-types)

チェーン (公式)
- Arbitrum: [PGA の説明 (旧 Timeboost のページ)](https://docs.arbitrum.io/how-arbitrum-works/timeboost/how-to-use-timeboost) / [RPC の一覧](https://docs.arbitrum.io/build-decentralized-apps/reference/node-providers) / [USDC と USDC.e](https://docs.arbitrum.io/arbitrum-bridge/usdc-arbitrum-one)
- Base: [Transaction Ordering](https://docs.base.org/specifications/transactions/transaction-ordering) / [Network Fees](https://docs.base.org/specifications/transactions/network-fees) / [Migrate From Flashblocks](https://docs.base.org/upgrades/denim/migrate-from-flashblocks) / [Connect to Base](https://docs.base.org/get-started/connect-to-base) / [公開 RPC の変更の告知](https://status.base.org/incidents/jrs0dpj60tqz)
- OP Mainnet: [Transaction fees](https://docs.optimism.io/op-stack/transactions/fees) / [Networks](https://docs.optimism.io/superchain/networks) / [RPC directory](https://docs.optimism.io/app-developers/reference/rpc-providers) / [Sequencer outages](https://docs.optimism.io/op-stack/protocol/outages)

障害
- Arbitrum 2023-12-15: [status](https://status.arbitrum.io/clq6te1l142387b8n5bmllk9es)。2021-09-14: [Offchain Labs](https://medium.com/offchainlabs/arbitrum-one-outage-report-d365b24d49c)。2022-01-09: [Cointelegraph](https://cointelegraph.com/news/arbitrum-network-suffers-minor-outage-due-to-hardware-failure)
- OP Mainnet: [2023-04-14](https://status.optimism.io/clgguglc0127561r9oodv8cr9ua) / [2024-02-15](https://status.optimism.io/clsmrawc31448hmlj2ja14ui3) / [2024-05-26](https://status.optimism.io/incident/clwo27pdp48610euoupqudge1u) / [2026-03-04](https://status.optimism.io/cmme3z5km00gs129kzyetfhqb)
- Base 2026-06-25・26: [事後報告](https://www.base.org/blog/postmortem-june-25th-block-production-outage)。2025-08-05: [The Block](https://www.theblock.co/post/365732/base-network-sequencer-failure)

フロントエンドの手数料 (原文未照合)
- [What are Uniswap Labs' fees?](https://support.uniswap.org/hc/en-us/articles/20131678274957)

実測 (公開 RPC、読み取りだけ、鍵なし)
- `arb1.arbitrum.io/rpc`・`mainnet.base.org`・`mainnet.optimism.io` に `eth_call` (Factory の `getPool` / `feeAmountTickSpacing`、プールの `slot0` / `liquidity` / `tickSpacing`、トークンの `balanceOf`、QuoterV2 の `quoteExactInputSingle`) と `eth_getBlockByNumber` / `eth_gasPrice`。2026-12-06 22:49〜22:54 (日本時間)。スクリプトは wiki に置いていない。

リポジトリ側
- 見積もりの取り方と設定は `docs/arb.md`・`tbf/arb/`・`arb.toml` (コミット済みのもの)。

## 検証

- 2026-12-15: 別の目で確認。公開 RPC (arb1.arbitrum.io、mainnet.base.org、mainnet.optimism.io) で、3 チェーンの Factory の `feeAmountTickSpacing` (100→1・500→10・3000→60・10000→200、Base だけ 200→4・300→6・400→8 も有効、Arbitrum と Optimism は 0 = 無効)、`getPool(WETH, native USDC, 500)` が表の 0.05% のプールのアドレスと一致すること、その 3 つのプールの `slot0.feeProtocol` が 68 (= 両方のトークンとも 4、つまり 4 分の 1) であること、を読んで表と合うことを確かめた。直近 1,000 ブロックの平均の間隔は Arbitrum 0.289 秒・Base 0.200 秒・Optimism 2.000 秒 (Arbitrum は 12-06 の 0.253 秒より長いが、公式の 250ms から外れる幅ではない)。公式のプロトコル手数料の表 (0.01% → LP 0.0075% + 0.0025%、0.05% → 0.0375% + 0.0125%、0.3% → 0.25% + 0.05%、1% → 0.8334% + 0.1666%) も原文どおり。直したところは無い。見積もり・残高の実測、Router などほかのアドレス、ガス代、Timeboost・Flashblocks の件、事故の記録は、今回は確かめていない。
