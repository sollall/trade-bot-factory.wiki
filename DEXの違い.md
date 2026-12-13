# DEX の違い (2026-12-06 調査)

**結論:** 秒単位・小資金で現実的なのは、無期限先物 DEX の「資金調達率の仕組みの違い」だけ。ただし実測すると主要銘柄の差は薄い。ソルバー、JIT、Solana の prop AMM 相手の裁定は個人には無理です。

Web 検索による調査です。【確認】= 検索で確かめた / 【推測】= 未確認。BitMEX の一次レポートは読めず、二次記事からの引用です。

## 1. Hyperliquid と CEX の資金調達率の差

- 【確認】BitMEX 2026 Q2 (二次記事): 2023〜26 年平均で HL の BTC は Binance より年率 +7.17%、ETH は +5.31% ([AiCoin](https://www.aicoin.com/en/article/543822))
- 【確認】HL は 1 時間ごとに精算、金利項 0.01%/8h、上限 0.5%/時、支払いはオラクル価格で計算 ([HL docs](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/funding))
- **誰が払うか:** HL のレバレッジ買い
- **→ 実測: 直近 90 日は +2〜5% で、報告の半分以下。アルトでは差が続かない。** [[実測結果]] の 1
- 【確認】Pendle Boros で資金調達率を固定・売買できる。2026-10-15 に取引所間の差の市場 (BTC/ETH) が開始 ([Crypto Briefing](https://cryptobriefing.com/boros-launches-funding-rate-spread-markets/))。「Boros が織り込む率」と「実際の率」の差は未測定

## 2. 無期限 DEX ごとの計算式の違い (Lighter)

- 【確認】Lighter: 毎分ランダムな時刻にサンプル、1 時間ごとに精算。倍率は暗号資産 ×1、RWA ×1/2、Pre-IPO ×1/100。上限は銘柄で違う ([Lighter docs](https://docs.lighter.xyz/trading/funding))
- **→ 実測 (2026-12-10、90 日): 株・商品・Pre-IPO では HL との差が続く** (前半と後半の相関 +0.69)。ただし大半は年率数 %。検証のあと残ったのは CBRS の 1 組だけ (年率 8〜10%、小さい銘柄)。[[実測結果]] の 11
- 【確認】標準口座は手数料 0。代わりに成行 300ms / 指値 200ms の遅延 ([fees](https://docs.lighter.xyz/trading/trading-fees))。※ 2026-12-10 の公式文書では、指値 (maker) は 0 ms、成行と取り消し・変更が 300 ms → [[Lighter]]
- 【確認】Aster は銘柄ごとに 1・2・4・8 時間 (BTC・ETH は 8 時間。取引中の 586 銘柄では 4 時間がいちばん多い。公式文書と公開 API `fundingInfo`、[[Aster]])。**2026-12-14 に直した** (前は二次情報で「Aster は 8 時間」)。【確認・二次情報】edgeX は ±0.05% で切る、Paradex は 2026-06 に毎秒再計算へ ([Bitsgap](https://bitsgap.com/blog/same-position-four-different-bills-how-funding-rates-differ-across-perp-dexs-in-2026))
- **個人に取れるか:** 相性は良い。秒単位なら 300ms は問題にならず、片脚の手数料がゼロ
- **→ 実測: 主要銘柄の水準は HL とほぼ同じ。** 差が出るとすれば上限・倍率が違う銘柄 (RWA、プレローンチ) だが未測定
- **危険:** DEX 自体の事故 (Ostium は 2026-07 に約 1,800 万ドル流出との報道、未検証)、出金の遅れ

## 3. HIP-3 (株・商品の無期限)

- 【確認】資金調達率の式が通常市場と違い、倍率は市場を作った側が決める
- 【確認】月曜の寄り付きを当てられるかは調査で割れている (Blockworks「ほぼ信号なし」、Dune「WTI の 1% 超は全部当たり」)
- 【確認】2026-04 の WTI の乗り換え時、年率 -100% 未満が 20 回続いた。指数の切り下げの補償であってタダ取りではない
- **→ 実測済み。エッジ無し。** [[実測結果]] の 5
- 出典: [Messari](https://messari.io/report/weekend-trading-evidence-of-price-discovery-in-hyperliquid-s-weekend-markets) / [Dune](https://dune.com/blog/hyperliquid-priced-wti-while-futures-were-shut)

## 4. 予測市場 (Polymarket、Hyperliquid の HIP-4) と先物

- 【確認】Polymarket の成行手数料は `rate × p × (1−p)`、指値は 0。BTC の 5 分/15 分市場は遅延裁定を抑えるために手数料が入った ([docs](https://docs.polymarket.com/trading/fees.md)。前のリンク `programs/fee-and-rebate-changes-november-2026.md` はこのページに転送されるので、2026-12-14 に差し替えた。いまの率は分野ごとに 0 / 0.01 / 0.05 で、BTC の 5 分/15 分は 0.05。手数料・決着・地域制限の詳しい話は [[Polymarket]])
- 【確認】HL の HIP-4 (0/1 で決済) は 2026-05-02 稼働 ([Galaxy](https://www.galaxy.com/insights/research/hyperliquid-hip-4-prediction-markets-polymarket-kalshi-analysis))
- 【確認】同じ事象の HIP-4 と Polymarket の価格を比べた資料は見つからなかった。未開拓かもしれない【推測】
- **→ 実測 (2026-12-10、NBA 27 試合の試合前): 差は中央値 0.5 セントで手数料以下。無い。** 日本は Polymarket の地域制限一覧で「Close-Only on Frontend」の組 (HL の規約は未確認)。[[実測結果]] の 18
- **前提:** 自分の居住地で正規に使えること。使えないなら対象外
- **危険:** 決済ルールの違い、資金が寝る、薄い

## 5. ソルバー・フィラーになれるか → ほぼ無理

- 【確認】UniswapX: フィラーは許可不要だが、Base/Arbitrum は 2026-06 から RFQ で、開放されるのは独占時間の後だけ
- 【確認】CoW: 保証金 5 万ドル + 50 万 COW 以上。JupiterZ: 応答 250ms 以内、自分で登録する窓口なし
- 使い道は「執行を安くする道具」として指値を出す側 (`tbf/okxlimit` と同じ発想)
- 出典: [UniswapX](https://docs.uniswap.org/contracts/uniswapx/fillers/filleroverview) / [CoW CIP-44](https://forum.cow.fi/t/cip-44-reduced-bonding-requirements/2424) / [JupiterZ](https://jupiterz.jup.ag/docs/faq)

## 6. 現物 AMM と流動性の提供

- **Solana の prop AMM:** 【確認】Solana 現物出来高に占める割合は 71% (2026-02) → 31% (10 月)。自前で価格を動かすので外から裁定する余地は小さい。エッジ無し
- **Uniswap v4 の StablePair Hook:** 【確認】2026-09-10 公開。ずれを直す取引を競りにして、差額を LP に渡す設計 ([Uniswap](https://blog.uniswap.org/stablepair-hook-a-fee-that-moves-with-the-market))。LP の実績データはまだ無い
- **V3 の集中流動性:** 【確認】複数の研究で「持っているだけに負ける」([arXiv 2404.05803](https://arxiv.org/html/2404.05803v2))
- **Aerodrome:** 【確認】投票者の手数料利回りは 15.5% → 10.6% (2026 Q2)

## 7. LP 金庫・ポイント (売買のエッジではない)

- HLP / JLP: 利回りは資料で食い違う。HLP は 2025-03 に約 400 万ドルの損失。「安定資産ではなくリスク資産」([Chaos Labs](https://chaoslabs.xyz/posts/yield-as-a-risk-signal-part-ii))
- ポイント: Lighter は配布済み、Aster は終了。信頼できる期待値の試算は見つからず
