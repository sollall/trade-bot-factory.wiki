# HTX

確認日: 2026-12-16 (数字は公式ページか公開 API で確かめたもの。確かめられなかったものは「未確認」と書いてある。報道などの二次情報はそうと書いてある。実測は 2026-12-16 03:26 UTC、そのとき BTC は約 44,700 USDT で 24 時間の騰落率は約 −0.6%、落ち着いた相場)

## ひとことで

- 海外の中央集権型の取引所 (CEX)。**旧名 Huobi (火币)。2023-09-13 に HTX に改名**。Justin Sun 氏 (TRON の創業者) が実質的な持ち主と報じられ、本人は顧問の肩書き。API の入口はいまも `api.huobi.pro` (現物) と `api.hbdm.com` (先物) で、`api.htx.com` も同じように応える。
- **銘柄の数は Gate や MEXC より少ない。** 実測で取引中の現物 634 ペア (USDT 建て 619)、USDT 無期限 437 銘柄。ただし **無期限の約 8 割 (345) は株・ETF・商品・指数の印が付いた銘柄**。暗号資産の無期限は 100 銘柄ほど。
- 売買代金は BTC と ETH に集まる。無期限の 24 時間の合計 約 12 億ドルのうち BTC 5.5 億・ETH 5.3 億。現物は自社トークン HTX が BTC・ETH に次ぐ 3 位 (8,370 万ドル)。
- funding の間隔は銘柄ごと (8 時間 337・4 時間 81・1 時間 19)。BTC-USDT は 8 時間で、直近 30 日の平均は 1 回 +0.0024% (年率 +2.7%)、2020-10 からの全期間は年率 +10.2%。
- **事故と規制の話が多い。** 2023-09 と 2023-11 にホットウォレットから流出、2026-05 に英国がロシア制裁で運営会社を指定、2026-06 に USD1 の発行元が HTX のアドレスを凍結。利用規約で米国・英国・EU・シンガポール・香港などは対象外。**日本は規約の禁止国の一覧に入っていない** (下の「日本」の節)。

## 仕組み

- 板方式の CEX。資産は取引所が預かる。
- API: 現物は `https://api.huobi.pro` (AWS 向けの `api-aws.huobi.pro`、`api.htx.com` も 2026-12-16 に応答を確かめた)。USDT 建て先物は `https://api.hbdm.com/linear-swap-api/...` と `/linear-swap-ex/...` (AWS 向けは `api.hbdm.vn`)。USDT 建ての先物には無期限のほかに週物 (BTC・ETH の今週・来週の 4 本) がある。コイン建ての先物・無期限は別の口 (`/swap-api/`・`/api/`)。
- 先物の数量は「枚」。1 枚の大きさは `contract_size` (BTC-USDT は 0.001 BTC)。
- 2026-04-07 から USDT 先物の取引システムを段階的に移している (公式の告知)。手で取引する人から先に移し、**API の利用者の移行はあとで別に告知する** と書いてある。移行後に API が変わるかは **未確認**。
- 運営: 利用規約 (2026-09 更新) の準拠法は **パキスタン法**、紛争は香港国際仲裁センター。運営会社の名前は規約の読めた範囲に無く **未確認**。英国政府の制裁の告示 (OFSI、2026-05-26) は「HUOBI GLOBAL S.A.」(パナマの会社) を指定し、名前の別表記に「HTX (formerly Huobi)」「HTX Exchange」、ウェブサイトに htx.com を載せている。HTX は「別の会社で取引所には影響しない」と言っている (下の事故の節)。

### 名前と持ち主の経緯 (二次情報が中心)

| 時期 | できごと | 出典 |
|---|---|---|
| 2019 | Justin Sun 氏が Poloniex への出資を、最初は否定し、のちに認めた。Circle から買ったという経緯は今回の出典に書かれておらず **未確認** | The Block (報道) |
| 2022-10 | Huobi の創業者が支配株を香港の About Capital に売った。条件は非公表。Sun 氏が実質の買い手と報じられ、本人は否定しつつ Huobi の「グローバル顧問会」に入ったと認めた | The Block・Blockworks・Kitco (報道) |
| 2022-11-25 | 「Poloniex と Huobi が合併する」との報道。Sun 氏は「将来ありうる」と述べた。合併したかは **未確認** (その後の報道は見つからず) | The Block (報道) |
| 2023-09-13 | Huobi が 10 周年に合わせて **HTX に改名** (H = Huobi、T = TRON、X = 取引所)。名前が FTX に似ていると報道で指摘された (The Block の記事そのものの指摘) | The Block・CryptoSlate (報道) |
| 2024-01 | 取引所のトークン HT を **HTX トークンに切り替え**。2024-01-22 から交換、期限は 2025-01-20 と報道。交換の比率は **未確認** (一律ではなく、HTX での保有の履歴と交換の時期で変わるという報道がある。Gate は自社の利用者に 1 HT = 1,000,000 HTX で替えた) | Invezz・ProBit・Gate の告知 (二次) |
| 2026-06 | Cointelegraph は Sun 氏を「HTX の持ち主と報じられる人」と書いている | Cointelegraph (報道) |

- HTX と Poloniex は、どちらも Sun 氏とつながる取引所として報じられる。2023-11 に両方とも流出に遭い、どちらも Sun 氏が補うと表明した (下の事故の節)。資本の関係が公式に開示されているかは **未確認**。
- [[TRX]] には Sun 氏と SEC の訴訟 (2023-03 提訴、2026-03 取り下げ) の値動きがある。HTX の現物の出来高では TRX が 5 位 (下の実測)。

## 手数料

| | maker | taker | 出典 |
|---|---|---|---|
| 現物 (いちばん下の段) | 0.20% | 0.20% | 公式の告知 (2019-07-05) の表。二次情報も同じ |
| USDT 無期限 (Prime 0) | 0.02% | 0.06% | 公式の解説 (2020-10-26)。「例として示した料率」と書いてある |

- **公式の今の料率表は読めなかった** (料率のページは JavaScript で描かれる)。上の 2 本はどちらも古い記事で、記事の中でも「自分の段は My Fees で確かめて」とある。**料率は自分の口座で確かめる** (**未確認**)。
- 二次情報 (料率の比較記事) では、Prime 1 で現物 0.16% / 0.17%、無期限 0.018% / 0.055%。
- 自社トークンで払うと割り引かれる。割引率は二次情報で 25% や 10〜65% と食い違い、**未確認**。2019 年の公式の表は HT (旧トークン) の保有量で 10〜65% 引きだった。
- 公開 API の現物の銘柄情報には手数料の欄が無い (Gate のような「銘柄ごとの料率」は読めない)。

## 最小注文単位と刻み

公開 API の実値 (2026-12-16 03:26 UTC、`/v1/settings/common/market-symbols`・`/linear-swap-api/v1/swap_contract_info`)。

| | 価格の刻み | 数量の刻み | 最小 | その他 |
|---|---|---|---|---|
| 現物 btcusdt | 0.01 USDT | 0.000001 BTC | 0.00001 BTC かつ 1 USDT | 指値の最大 1,000 BTC。成行の売り 1 回 最大 32 BTC、成行の買い 1 回 最大 150 万 USDT |
| 無期限 BTC-USDT | 0.1 USDT | 1 枚 (= 0.001 BTC) | 1 枚 | 最大 200 倍 (cross・isolated とも) |

- 現物の指値には値段の幅がある: 買いは `blmlt` 1.1、売りは `slmgt` 0.9 (API 文書の説明は「買いの指値は〜より小さく」「売りの指値は〜より大きく」。何の値段の 110% / 90% かは **未確認**)。成行の幅 `msormlt`・`mbormlt` は 0.01。
- 無期限の値幅の制限は `GET /linear-swap-api/v1/swap_price_limit` で読める。BTC-USDT は 42,453.3〜46,922.0 で、そのときの指数 44,717.2 から **約 −5.1%〜+4.9%**。
- **最大レバレッジ** (`swap_cross_adjustfactor`、437 銘柄): 20 倍が 258、10 倍が 109、75 倍が 40、50 倍が 21、30 倍が 12、100 倍が 8、200 倍が 3、25 倍が 1。
- 最良気配 (同時刻): 現物 BTC 44,727.55 / 44,727.56 (幅 0.01)、無期限 BTC 44,690.8 / 44,690.9 (幅 0.1)。どちらも刻みいっぱい。無期限 BTC-USDT の建玉は 956 BTC (約 4,270 万ドル)。

## API のレート制限

**USDT 先物** (公式の API 文書。github.io に置かれた旧 Huobi 名の版で、本文の最終更新は 2022 年ごろ。今の htx.com の文書は JavaScript で描かれて読めなかった):

- 鍵の要る API: **UID ごとに 3 秒 144 回** (発注などの取引系 72 回 + 照会系 72 回)。先物・コイン建て無期限・オプション・USDT 先物で枠は別々。
- 鍵の要らない API のうち、相場 (ローソク足・板・銘柄情報など): **IP ごとに 1 秒 800 回**。相場以外 (指数・値幅・建玉など): **IP ごとに 3 秒 240 回**。
- 実測: 2026-12-16 に `api.hbdm.com` の応答に `ratelimit-limit: 240`・`ratelimit-interval: 3000`・`ratelimit-remaining: 239` が付いた (3 秒 240 回の枠は今も同じ)。
- **取消の多さで止められる。** 10 分に 3,000 件以上出して取消の割合が 99% を超えると、API の発注が **5 分止まる**。1 時間に 3 回止まると 30 分。取消そのもの・ほかの端末からの発注は止まらない。
- WebSocket の注文の通知: UID ごとに 30 接続まで。

**現物** (同じく github.io の文書):

- 枠は UID ごと・エンドポイントごと。残りは応答ヘッダ `X-HB-RateLimit-Requests-Remain`・`X-HB-RateLimit-Requests-Expire`。
- 発注は **2 秒 100 回**。ほかのエンドポイントは 2 秒 50 回・20 回・5 回・2 回など。
- 鍵の要らない相場の API の数字は文書の読めた範囲に無く **未確認**。現物の `/market/tickers` の応答にはレート制限のヘッダが付かなかった。

## funding (USDT 無期限)

公式ヘルプ (「Funding Calculation」、2024-04-29) による。

- 計算: `funding = clamp{[平均プレミアム指数 + clamp(0.01% − 平均プレミアム指数, ±0.05%)] ÷ (8 ÷ N), ±上限}`。N は間隔 (時間)。プレミアム指数は 5 秒ごと、平均は後ろほど重い加重平均。
- 上限: BTC は **±0.375%**、プレミアムのずれの幅は ±0.05% (ヘルプの例)。ほかの銘柄の上限は公開 API の一覧で読めておらず **未確認**。「相場に応じて予告なく変える」とある。
- インパクト気配を測る金額: BTC・ETH 25,000 USDT、主要な 11 銘柄 15,000、以下 8,000・4,000・2,000 USDT。
- **間隔は銘柄ごとに決まり、途中でも変わる** (1〜8 時間の整数、変えたらすぐ効く)。証拠金が少ない口座は funding の支払いを一部または全部免除されることがある (清算を避けるため)。funding は利用者どうしの受け渡しで、取引所は取らない。
- 実測 (2026-12-16 03:26 UTC、`swap_contract_info` の `settlement_period`): 437 銘柄のうち **8 時間 337・4 時間 81・1 時間 19**。株などの印つき 345 銘柄では 8 時間 294・4 時間 36・1 時間 15。BTC-USDT は 8 時間 (00:00・08:00・16:00 UTC)。
- 実測 (同時刻、`swap_batch_funding_rate`): 437 銘柄のいまの率は中央値 0、マイナス 19 銘柄、最大 +0.219%、最小 −0.275%。
- 実測 (BTC-USDT、`swap_historical_funding_rate` の全 6,740 回 = 2020-10-21〜2026-12-16):

| 期間 | 平均 (1 回) | 年率 | マイナスの割合 | 最大 / 最小 |
|---|---|---|---|---|
| 直近 90 回 (2026-11-16〜) | +0.0024% | +2.7% | 32.2% | +0.0100% / −0.0276% |
| 直近 1,095 回 (2025-12-16〜) | +0.0035% | +3.8% | 27.4% | +0.0290% / −0.0546% |
| 全期間 | +0.0093% | +10.2% | 17.2% | +0.2696% / −0.1386% |

- 年ごとの年率: 2021 +26.1%、2022 +5.6%、2023 +8.0%、2024 +11.8%、2025 +5.9%、2026 (12-16 まで) +3.5%。
- BTC-USDT の間隔は 6,740 回のうち 6,722 回が 8 時間。残り 18 回は 4〜10 時間の間隔で、間隔が一時的に変わったか記録の抜けかは **未確認**。
- [[Gate]] の BTC_USDT の直近 30 日 (2026-11-12〜12-12) は年率 +2.9% で、ほぼ同じ水準。ほかの場との比較は [[fundingの比較]]。

## 清算 (USDT 無期限)

公式ヘルプ (「Liquidation Rules for Futures Trading」(日付の表示なし)、「Auto-Deleveraging (ADL) Rules」2025-11-19) による。

- **証拠金率が 100% を超えると清算** (HTX の「証拠金率」は大きいほど危ない向き)。いっぺんに閉じず、**調整係数の段を下げながら少しずつ減らす** (段階清算)。
- 調整係数は建玉の大きさとレバレッジで決まる。BTC-USDT を 200 倍で持つと、〜3,999 枚 0.60、4,000〜39,999 枚 0.65、40,000 枚〜 0.70 (`swap_adjustfactor`、2026-12-16)。係数が大きいほど清算に近い。
- **保険基金:** cross と isolated の両方に対応した銘柄は 1 つの USDT 基金を共有 (例: BTC・ETH・LTC)。isolated だけの銘柄は銘柄ごとに別の基金。清算で出た利益は基金に入り、取引所が足すこともある。
- 基金で足りないと **ADL**。利益率が高く証拠金率が低い建玉から、板を通さずに直接減らされる。ADL のあとに損失を全員で分ける (socialized loss) ことはしない。
- **保険基金の残高の API は止まっている。** `GET /linear-swap-api/v1/swap_insurance_fund` と `swap_risk_info` は 2026-12-16 に `4009 Function suspended` を返した。基金の大きさは **未確認**。
- 清算された注文は `GET /linear-swap-api/v3/swap_liquidation_orders?contract=BTC-USDT&trade_type=0` で鍵なしで読める。
- マーク価格・指数の作り方 (どの取引所を使うか) は公開 API で読めず **未確認**。指数の値は `swap_index` で読める。

## 上場と上場廃止

- **銘柄の数** (実測 2026-12-16 03:26 UTC): 現物の銘柄の一覧は 2,215 件だが、取引中 (`state` = online) は **634**、停止中 3、廃止済み (offline) 1,578。取引中の建て通貨は USDT 619・BTC 7・USDC 3・ETH 3・USDD 1・KGST 1。USD1 建ては 0 (2026-06 に止めた)。
- USDT 無期限 **437 銘柄** (`contract_status` はすべて 1 = 取引中)。印 (`labels`) で見ると、`stock` 259・`tradfi` 222・`indices` 69・`commodities` 10 などで、どれかが付いた銘柄が **345**。株 (META・NVDA など)、韓国株 (NAVER・SAMSUNGEM)、ETF (TQQQ・SOXX・IBIT)、金銀・原油・銅などがある。印の付け方には ANT・NU のように名前だけでは株か暗号資産か分からないものもある。
- **「ST」の印:** 現物の銘柄情報の `tags` に `st` が入る。取引中の 634 ペアのうち **70 ペア** (HPP・NODEOPS・DEGEN・ORBS・WAVES など)。
- **ST と廃止の決まり** (公式の「HTX Token Management Rules」、2021-06-11):
  - ST を付ける条件の例: プロジェクトの情報の更新が無い、**直近 15 日の 1 日平均の売買代金が 10 万ドル未満** など。
  - 取引の非表示・停止の条件の例: **ST が 30 日たっても外れない**、**直近 30 日の 1 日平均の売買代金が 5 万ドル未満**、運営チームの不正、規制当局の処分など。
  - 2026 年の廃止の告知 (二次情報、aicoin の転載) では「成績が戻れば ST を外し、戻らなければ廃止。ひどいものは ST なしで直接廃止」と書かれている。
- **告知から停止までが短い。** 現物の廃止の例 (二次情報): 2026-02-10 の告知で 2026-02-13 に 12 銘柄を廃止 (約 3 日、理由は売買代金の不足)。2026-03-16 の告知で 03-20 に 10 銘柄。証拠金取引のペアの取り下げは、公式の告知 (2026-03-19 05:47 UTC) が **同じ日の 07:55 UTC** に取引を止めた例がある (返済が間に合わないと強制返済)。
- 現物の公開 API には、Gate の `delisting_time` のような「廃止の日時」の欄は見当たらなかった (v2 の銘柄情報の `d` などは全件空)。廃止の日は告知で読むしかない (**未確認**: 別の API にあるか)。
- 先物の廃止 (公式の「Token Management Rules of HTX Futures」、二次情報の抜粋): 事前に告知し、未約定の注文を取り消し、建玉はその時点の値段で受け渡して閉じる。告知から何日かは告知ごと。

## 準備の証明 (PoR)

- 自社で毎月、マークルツリーの準備の証明を出している。2026-10-01 時点 (報道、TechFlow。検索の抜粋で、記事本体は開けなかった): BTC 104%・ETH 102%・TRX 108%・ドル建てステーブル (USDs) 104%。2026-04 から USDT を USDC などとまとめて「USDs」と出すようになり、USDT だけの率は出なくなった。
- 監査法人による証明かは **未確認** (自己申告の形)。公式の PoR のページは読めていない。

## 既知の障害・事故

| 日付 | できごと | 被害と対応 | 出典 |
|---|---|---|---|
| 2023-09-24〜25 | ホットウォレットから 約 5,000 ETH (約 800 万ドル) が流出 | 犯人と連絡を取り、2023-10-07 までに 4,997 ETH が戻った。謝礼 250 ETH。Sun 氏は「2 週間分の売上」と述べた | Cointelegraph・Yahoo Finance (報道) |
| 2023-11-10 | 関係の深い Poloniex のホットウォレットから 1 億ドル超が流出 | Sun 氏が全額補うと表明 | [[障害と事故の年表]] |
| 2023-11-22 | **Heco (Huobi の作ったチェーン) のブリッジから 約 8,660 万ドル** (PeckShield)、HTX のホットウォレット 3 つから当初 **約 1,360 万ドル** (Cyvers)。翌 11-23 の Cointelegraph の記事で **3,000 万ドル** に増えた (数字の出どころは書かれていない)。HTX の公式の被害額は **未確認** | 入出金を止めた。HTX の分は Sun 氏が全額補うと表明。11-25 に再開と報道。11-25〜12-10 に約 2.58 億ドルが純流出 (DefiLlama の値、報道) | Cointelegraph・CryptoSlate (報道) |
| 2025-10 | 英国の金融行動監視機構 (FCA) が、無認可で英国向けに宣伝したとして訴えを起こした。HTX は英国の利用者を制限し、新規登録を止めた | — | CoinPost (報道) |
| 2026-05-26 | **英国政府がロシア制裁で「HUOBI GLOBAL S.A.」を指定** (告示の別表記に「HTX (formerly Huobi)」「HTX Exchange」)。理由は A7 LLC と GARANTEX Europe OU に金融サービスなどを提供してロシア政府を支えたと疑う「合理的な根拠」。中身は資産凍結・信託サービス・取締役の資格停止・インターネットサービス (英国の利用者が使えないよう、SNS・接続業者・アプリストアに手立てを求める)・コルレスと送金の禁止。2026-07-07 に登録の内容を直す告示が出たが、指定はそのまま | HTX は「事前の通知も証拠の提示もなく行われた。Huobi Global と取引所 HTX は別」と反論 | 英国政府 (OFSI の告示・FCDO の一覧)、CoinPost・The Block (報道) |
| 2026-06 | USD1 の発行元 (World Liberty Financial) が HTX のアドレスを凍結した、と **HTX が発表** (制裁の確認を理由にしたという)。WLFI は凍結したかを公には言っていない。凍結の額と日付は **未確認** | HTX は 2026-06-06 (土) ごろに USD1 の廃止を発表し、翌日から USD1 の入金と交換を止め、持ち分は USDT へ 1:1 で替えると発表 (完了の時期は別に告知)。WLFI/USDT・USD1/USDT・BTC/USD1・ETH/USD1 を停止。凍結を解かなければ法的な手段もとると表明 | Cointelegraph (2026-06-08、報道)、[[ステーブルコインの比較]] |

- [[障害と事故の年表]] の 2023-11-22 の行は、2026-12-16 の検証で「当初 1,360 万ドル、11-23 の報道で 3,000 万ドル」に直した (どちらも報道。HTX の公式の額は **未確認**)。
- 2023-11 の件を「自作自演では」と言う声もあったが、裏付けは無い (報道の中の推測)。

## 日本と使えない国

- **利用規約 (2026-09 更新) で全サービスが使えない:** 中国本土・**米国**・キューバ・イラン・北朝鮮・スーダン・シリア・ベネズエラ・香港・英国・シンガポール・ミャンマー・クリミアなどウクライナの占領地・ロシア・**EU の全加盟国**。
- **デリバティブだけ使えない:** 台湾・イスラエル・イラク・バングラデシュ・ボリビア・エクアドル・キルギス・ニュージーランド。
- **日本は規約の一覧に入っていない。** 金融庁の「警告書を出した無登録の海外業者」の一覧 (2026-11 更新) にも HTX・Huobi は載っていない (Bybit・Bitget・MEXC・KuCoin は載っている)。ただし HTX は日本で暗号資産交換業の登録を受けていない。日本の居住者が口座を作れるか (本人確認で日本を受け付けるか) は **未確認**。日本にはかつて Huobi の日本法人 (フォビジャパン、いまの BitTrade) があった (二次情報)。
- 一覧は「予告なく変わる」と規約にある。

## 実測 (公開 API、2026-12-16 03:26 UTC)

スクリプト `scripts/htx_spec.py` (標準ライブラリだけ・鍵不要・読み取りだけ)。

- 現物: 取引中 634 ペア。USDT 建て 619 ペアの 24 時間の出来高合計 **約 10.5 億ドル**。上位は BTC 3.10 億 / ETH 0.86 億 / **HTX 0.84 億** / DOGE 0.32 億 / TRX 0.29 億 / XMR 0.19 億 / XRP 0.14 億 / BTT 0.13 億 / SOL 0.12 億。**1 万ドル未満が 182 ペア** (約 3 割)。
  - 自社トークン HTX は 1 個 0.0000013 USDT ほどで、24 時間の高値と安値の差が約 0.6% しかないのに出来高が 3 位。出来高の中身 (誰が売買しているか) は **未確認**。
  - TRX・BTT (どちらも TRON 系) が上位に入る。XMR (Monero) の現物が 6 位に入る。
- USDT 無期限: 437 銘柄。24 時間の売買代金合計 **約 12.0 億ドル**。上位は BTC 5.51 億 / ETH 5.30 億 / SOL 0.15 億 / ZEC 0.15 億 / DOGE 0.10 億 / XAU 0.07 億。**BTC と ETH で 9 割**。1 万ドル未満が 74 銘柄。
- [[Gate]] (2026-12-12) と比べると、現物の取引中のペアは Gate 2,120 に対し HTX 634、無期限は 1,036 に対し 437。BTC の無期限の売買代金は Gate 27.2 億ドルに対し HTX 5.5 億ドル。

## bot で使うときの注意

- **使える国を先に確かめる。** 米国・英国・EU などは規約で対象外。日本は規約の一覧に無いが、HTX は日本の登録業者ではない。公開 API を読むところまでなら口座は要らない。
- **相場の参照に使うなら BTC・ETH まで。** 無期限の売買代金の 9 割が BTC と ETH で、ほかは薄い。現物は 3 割が 1 日 1 万ドル未満。
- **無期限の大半は株・ETF・商品。** 暗号資産だけを扱うなら `labels` で分ける。株の無期限は元の市場が閉まっている時間の値の付き方に注意 (仕組みは **未確認**)。
- **funding の間隔は銘柄ごとで、途中で変わる。** `settlement_period` を毎回読み直す。上限は銘柄ごとに違い、API で一覧を読む方法は見つけていない。
- **先物の数量は枚。** `contract_size` を掛けて BTC などの量に直す。
- **取消が多すぎると API の発注が止まる** (10 分 3,000 件以上で取消 99% 超なら 5 分)。板に置いては取り消す使い方は数を抑える。
- **廃止の告知から停止までが短い** (数日、証拠金のペアは同じ日)。ST の付いた 70 ペアは参照から外しておく。現物の API には廃止日の欄が無い。
- **保険基金の API が止まっている** ので、基金の残りで清算のリスクを測ることはできない。
- **取引所そのもののリスクが大きい。** 2023 年に 2 回の流出、2026 年に英国の制裁指定と USD1 のアドレス凍結。置く資金は必要な分だけにし、API キーに出金の権限を付けない。凍結の巻き添えは [[ステーブルコインの比較]]。
- USDT 先物の取引システムの移行で、API の利用者もいずれ移される (2026-04 の告知)。移行の告知を見ておく。
- 指数に HTX の現物を使う場がある ([[Aster]] の指数は Binance・HTX・Kraken などの加重平均。[[オラクルの比較]])。HTX の現物の値が飛ぶと、そうした場の指数にも響きうる。

## 出典

すべて 2026-12-16 に確認。

- 公開 API (実測): https://api.huobi.pro/v1/settings/common/market-symbols 、 https://api.huobi.pro/v2/settings/common/symbols 、 https://api.huobi.pro/market/tickers 、 https://api.huobi.pro/market/depth?symbol=btcusdt&type=step0&depth=5 、 https://api.hbdm.com/linear-swap-api/v1/swap_contract_info?business_type=all 、 https://api.hbdm.com/linear-swap-ex/market/detail/batch_merged?business_type=all 、 https://api.hbdm.com/linear-swap-api/v1/swap_batch_funding_rate 、 https://api.hbdm.com/linear-swap-api/v1/swap_historical_funding_rate?contract_code=BTC-USDT 、 https://api.hbdm.com/linear-swap-api/v1/swap_cross_adjustfactor 、 https://api.hbdm.com/linear-swap-api/v1/swap_adjustfactor?contract_code=BTC-USDT 、 https://api.hbdm.com/linear-swap-api/v1/swap_price_limit?contract_code=BTC-USDT 、 https://api.hbdm.com/linear-swap-api/v1/swap_index?contract_code=BTC-USDT 、 https://api.hbdm.com/linear-swap-api/v1/swap_open_interest?contract_code=BTC-USDT 、 https://api.hbdm.com/linear-swap-api/v1/swap_insurance_fund?contract_code=BTC-USDT (止まっている) 、 https://api.hbdm.com/linear-swap-api/v3/swap_liquidation_orders?contract=BTC-USDT&trade_type=0
- API 文書 (旧 Huobi 名の版): https://huobiapi.github.io/docs/spot/v1/en/ 、 https://huobiapi.github.io/docs/usdt_swap/v1/en/ 。今の文書 https://www.htx.com/en-us/opend/newApiPages/ は JavaScript で描かれて読めず
- 手数料: https://www.htx.com/en-us/support/360000312282/ (2019) 、 https://www.htx.com/support/900000089923 (2020)。二次情報 https://www.bitdegree.org/crypto/tutorials/htx-fees
- funding: https://www.htx.com/en-us/support/900001326466/
- 清算: https://www.htx.com/en-us/support/24959973437846/ 、 https://www.htx.com/id-id/support/64914554002695/ (ADL、英語版 https://www.htx.com/en-us/support/64914554002695/)
- 取引システムの移行: https://www.htx.com/en-us/support/55029524265440/
- 上場廃止: https://www.htx.com/en-us/support/360000191381/ (Token Management Rules) 、 https://www.htx.com/en-us/support/900004607623/ (先物、検索の抜粋) 、 https://www.htx.com/en-us/support/85028220757989/ (証拠金のペアの例) 、二次情報 https://www.aicoin.com/en/news-flash/2750262 、 https://www.aicoin.com/en/news-flash/2737376
- 利用規約: https://www.htx.com/en-in/support/360000298561/
- 金融庁の一覧: https://www.fsa.go.jp/ordinary/chuui/angoushisan_mutouroku.html
- 二次情報 (名前・持ち主): https://www.theblock.co/post/250701/crypto-exchange-huobi-rebrands-to-htx-for-tenth-anniversary 、 https://cryptoslate.com/huobi-rebrands-to-htx-the-huobi-tron-exchange-in-celebration-of-tenth-anniversary/ 、 https://invezz.com/news/2024/01/20/huobi-token-ht-undergoes-transformative-shift-amid-ecosystem-upgrade-rebrands-to-htx/ 、 https://blockworks.co/news/huobi-founder-sells-100-stake-to-justin-sun-fund-report 、 https://www.theblock.co/post/189926/justin-sun-huobi-poloniex-could-merge 、 https://diamond.jp/crypto/exchange/huobi-japan/
- 二次情報 (事故・制裁): https://cointelegraph.com/news/htx-claws-back-stolen-funds-issues-250-eth-bounty 、 https://sg.finance.yahoo.com/news/crypto-exchange-htx-lost-8m-145408003.html 、 https://cointelegraph.com/news/htx-exchange-loses-14-million-hot-wallet-hack 、 https://cointelegraph.com/news/heco-chain-bridge-hack-86-million-lost 、 https://cryptoslate.com/crypto-exchange-htx-to-resume-services-a-day-after-suffering-13-6m-hack/ 、 https://cointelegraph.com/news/crypto-exchange-htx-outflow-258-million-hack-november 、 https://coinpost.jp/?p=711381 (2026-05 の英国の制裁) 、 https://cointelegraph.com/news/justin-suns-htx-delists-trump-familys-usd1-amid-freeze-fight (2026-06) 、 https://cointelegraph.com/news/justin-sun-platforms-hacked-4-times (2023-11-23、3,000 万ドル) 、 https://www.theblock.co/post/402591/uk-sanctions-htx-over-support-of-russia-in-broad-sweep-over-crypto-exchanges (2026-05-26)
- 英国の制裁 (英国政府): https://assets.publishing.service.gov.uk/media/6a1578669819be865f421cf1/Sanctions_Notice_Russia_26_May_2026.pdf (OFSI の告示、2026-05-26) 、 https://assets.publishing.service.gov.uk/media/6a4ce4227abea59ac13fd2dc/Sanctions_Notice__Russia__7_July_2026.pdf (登録の修正、2026-07-07) 、 https://www.gov.uk/government/publications/list-of-russia-sanctions-designations-26-may-2026 (FCDO の一覧)
- HT から HTX への交換 (二次情報): https://www.gate.com/announcements/article/34290 、 https://probit.com/hc/1000000726830
- 準備の証明 (二次情報、検索の抜粋。どの記事が 10 月分かは開いて確かめていない): https://www.techflowpost.com/en-US/newsletter/140066

## 検証

- 2026-12-16: 別の目で確認。約 115 件を照合した (公開 API の値 約 70、公式のページ・文書 約 25、英国政府の告示と報道 約 20)。
  - `scripts/htx_spec.py` を 03:34 UTC に流し直した。現物 2,215 / 取引中 634 / 停止 3 / 廃止 1,578、建て通貨の内訳、ST 70、btcusdt の刻みと上限、USDT 建ての出来高合計 10.45 億ドル・上位・1 万ドル未満 182、無期限 437 (週物 4)・間隔 337 / 81 / 19・株などの印 345 とその間隔、BTC-USDT の 0.001 BTC・刻み 0.1・8 時間、売買代金 11.99 億ドル・上位・1 万ドル未満 74、最大レバレッジの分布、200 倍の調整係数 3 段、いまの funding (マイナス 19・中央値 0・最大 +0.2174%・最小 −0.2762%)、BTC-USDT の funding の全 6,740 回と 3 つの期間・年ごとの年率・間隔の分布は、どれも同じ値だった。値幅の制限と気配は 8 分の間に BTC が動いた分だけ違う (指数 44,785 で 42,518.0〜46,993.5、−5.1%〜+4.9% は同じ)。
  - 公式のページ (利用規約 2026-09 版の禁止国 2 つの一覧・パキスタン法・香港国際仲裁センター、規約に日本の記載が無いこと、funding のヘルプの ±0.375% とインパクトの金額、清算と ADL、移行の告知 2026-04-07 と API 利用者はあと回し、Token Management Rules の 10 万ドル・5 万ドル・30 日、証拠金のペアの取り下げ 03-19 07:55 UTC、2019 年と 2020 年の手数料、API 文書の 144 回・800 回・240 回・取消 99% で 5 分) と金融庁の一覧 (令和 8 年 11 月更新、HTX・Huobi の記載なし) は書いてあるとおりだった。
  - 直したところ: 2023-11 の流出額の出どころ (1,360 万ドルは 11-22 の Cointelegraph が Cyvers を引いた数字、3,000 万ドルは 11-23 の Cointelegraph の記事で、数字の出どころは書かれていない。HTX の公式の額は未確認と明記)。2.58 億ドルの純流出は「同じ月」ではなく 11-25〜12-10。英国の制裁は英国政府の告示 (OFSI) で確かめ、別表記に HTX があること・制裁の中身・07-07 の登録の修正を足した。USD1 の凍結は HTX の発表で WLFI は認めていないこと・発表の日付を足した。2019 年の Poloniex は「Circle から買った」が出典に無いので未確認に、改名の「批判も出た」は The Block の記事の指摘に、HT の交換比率に報道の中身を足した。清算は「100% 以上」を原文どおり「100% を超えると」に。
  - [[障害と事故の年表]] の 2023-11-22 の行の HTX の被害額も同じ出典で直した (その行だけ)。
  - 残った未確認: 2023-11 の HTX の公式の被害額、USD1 の凍結の額と日付、運営会社の名前 (規約)、HT の交換比率、今の手数料の表、PoR の数字 (TechFlow は開き直していない)、Blockworks・Invezz・Kitco は 403 で開けず (About Capital の件は The Block で確かめた)。
