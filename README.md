# 新潟県 年末年始ライフライン（初期表示：新発田市）

**[Webアプリを開く](https://kumi0708.github.io/shibata-holiday-lifeline/)** ｜ [English](README.en.md)

新発田の年末年始、「今日、開いてる？」「次のごみ収集はいつ？」を一画面で確認するための非公式の生活情報アプリです。2026年末〜2027年始の公式資料をもとに制作しました。スマートフォンでもPCでも使える、EVA風の計器パネルをモチーフにした静的Webアプリです。

![公式資料から日付判定までの仕組み](docs/images/pipeline.svg)

## 新潟県全域版

![県全域対応の収録範囲](docs/images/prefecture-coverage.svg)

県内全30市町村へ拡張しました。初期表示は新発田市。画面上部の市町村選択から切り替え、`?city=niigata` などのURLでも直接開けます。現在地や前回の閲覧履歴で初期表示を変更しません。

- **全30市町村**の公式施設日程（確認できた289項目）、ごみ収集公式案内、県共通救急相談と自治体別医療案内。全施設・全診療所を網羅するものではありません。
- **5自治体・209収集区分・11,760件**の地区別ごみ収集予定：新発田21区分829件、新潟全8区156区分9,147件、長岡29区分1,686件、粟島浦1区分32件、関川村2区分66件。町名・区分検索対応。新潟市は大晦日の特別収集と1月の繰り下げを公式ルールから展開。その他の自治体は収集休止等の確認済み告知と地区別公式カレンダーへのリンクを表示。
- **12市町村**の掲載休日診療所の日付別診療予定。全県共通の相談窓口と[県公式の診療所一覧](https://www.pref.niigata.lg.jp/uploaded/attachment/520015.pdf)も案内。
- 交通・初詣も市町村ごとの公式案内に切替。混雑のリアルタイム推定は行いません。

### データに関する注意

市町村の公式URLと収録状況は `data/2026-2027/municipalities.json` に保存。施設・地区別収集は各自治体フォルダ、新潟市のデータは8区に基づく15分割JSON、他自治体のサービス情報は `prefecture-services.json` に格納。自治体切替時は前のデータと絞り込みをすべて消去し、世代番号で非同期取得の混同を防ぎます。データの存在しない日付は未確認です。

## 県全域版の実際の画面

![新潟市選択時、PCとスマホの実ブラウザ画面](docs/images/prefecture-browser-captures.svg)

320・390・1360px、全30市町村切替、地区検索、特別収集、公式電話リンクを含むブラウザ試験 **122 / 122 合格**。

## 初版（新発田）の実際の画面

![PC・スマートフォンの実際の公開画面](docs/images/browser-captures.svg)

ブラウザで320・390・1360pxの36項目を検証（全項目成功）。元日の診療予定・施設集計・年始の収集日も確認済み。

## 2026年12月31日の追加照合

- イクネスしばたの完全休館中の学習・新聞閲覧不可、図書返却ポストの対象と例外、代替学習場所を追記。[施設公式掲示](https://www.ikunesu-shibata.jp/adiary/adiary.cgi/01161)
- 市庁舎・支所の休業と戸籍届の受付を[市公式案内](https://www.city.shibata.lg.jp/machidukuri/about/chosha/1030286.html)で再確認。
- 新発田地区救急診療所・休日救急歯科診療所・中条地区休日診療所は、12/29〜1/3の**診療時間と受付時間を別表示**。休診日も公式表に基づき明示。診療時間だけを見て受付終了後に来院しないよう注意。[県の年末年始診療所一覧](https://www.pref.niigata.lg.jp/uploaded/attachment/520015.pdf)
- 新発田市のごみ収集21区分829件は既に公式日程で収録済み。

## 新発田市の初版データの内訳

| 機能 | 収録内容 |
|---|---|
| 公共施設 | 59件の開館・休業予定。施設名・分類検索、日付変更、出典表示 |
| ごみ収集 | 全21収集区分、829件の収集予定。地区・ごみの種類の選択と日数カウントダウン |
| 休日診療・救急 | 新発田地区救急診療所、中条地区休日診療所、電話相談の公表予定と連絡先 |
| 交通 | 7件のバス・鉄道の年末年始案内、公式ダイヤ・最新情報へのリンク |
| 初詣 | 諏訪神社・菅谷不動尊の所在地と地図、例年の参拝者数（リアルタイム混雑情報ではない） |

## データの期間と出典

確認日：**2026年12月30日・31日（JST）**（個別出典に記載）。

- 公共施設：2026年12月28日〜2027年1月5日。[広報しばた 2026年12月1日号 p.8–9](https://www.city.shibata.lg.jp/_res/projects/default_project/_page_/001/033/081/20261201-all.pdf#page=5)
- ごみ：2026年12月1日〜2027年1月31日。[旧新発田地区](https://www.city.shibata.lg.jp/kurashi/gomi/gomi/nittei/1015349.html)、[豊浦・加治川・紫雲寺地区](https://www.city.shibata.lg.jp/kurashi/gomi/gomi/nittei/1015351.html) の公式カレンダー。自治会等で収集区分を確認してください。生ごみ分別収集・粗大ごみ・拠点回収等は対象外。
- 診療所：2026年12月26日〜2027年1月4日。[年末年始診療案内](https://www.kenkokaihatu.or.jp/file/pdf/senter/oshirase/shinryoujo_nenmatunenshi_R8.pdf#page=1)。[新潟県の年末年始医療案内](https://www.pref.niigata.lg.jp/sec/chiikiiryo/sinryo-nenmatsu8.html)（電話相談は12月29日〜1月3日）。
- バス：[広報しばた](https://www.city.shibata.lg.jp/_res/projects/default_project/_page_/001/033/081/20261201-all.pdf#page=5)、[新潟交通観光バス](https://www.niigata-kotsu.co.jp/~nk-kanko/nenshi.html)。鉄道は公式運行・時刻表案内を掲載。
- 初詣：[諏訪神社](https://niigata-kankou.or.jp/spot/detail_10166.html)、[菅谷不動尊](https://niigata-kankou.or.jp/spot/detail_5515.html)（新潟県観光協会の案内）。

**掲載日は予定であり、現在営業中・収集済み・診療可能であることを保証しません。** 公表資料にない日付は未確認と表示し、臨時変更は公式情報をご確認ください。緊急時は119番、受診前は電話確認をお願いします。原資料の権利・利用条件は各発行元に帰属します。

## 技術構成

- HTML / CSS / JavaScript（フレームワークやAPIキー不要）、GitHub Pages
- `Intl.DateTimeFormat` の Asia/Tokyo 指定で今日を決定。ISO日付をUTCの暦日として計算し、タイムゾーンによる日数ずれを防止。
- 施設は日付ごとに `open / closed / unknown` と根拠・営業時間を保存。営業時間や日付の記載がない場合は推測しない。
- ごみは公式PDFから収集区分・カテゴリ・日付を抽出し、明示された実施日だけで「次回」を計算。年末年始の休止期間を週次繰り返しで補完しない。
- 医療は診療内容・受付時間別の日付配列を照合。電話・外部リンクは公式情報に誘導。
- データは同梱JSON。閲覧時に自治体サイトへのスクレイピングは行わず、位置情報・個人情報も収集しない。

```text
index.html / style.css / app.js
data/2026-2027/
  facilities.json   # 施設別の日付・状態・出典
  waste.json        # 収集区分別の明示日程・出典
  services.json     # 医療・交通・初詣
tools/
  convert-waste.py  # 公式PDFからごみ日程を変換
  test-waste.py     # 収集日・休止日・区分の検証
  ui-smoke.html     # 320 / 390 / 1360 px 動作検証
```

## ローカル起動・年次更新

```sh
python -m http.server 8000
# http://localhost:8000/
python tools/test-waste.py
node --check app.js
# 変換には curl と Poppler の pdftotext が必要
python tools/convert-waste.py /tmp/shibata-waste-cache
```

新しい年の公式資料公開後に `data/YYYY-YYYY/` を作成し、変換スクリプトの対象年・出典を更新して検証します。次に `app.js` の SEASON・期間と画面の版表記を切り替えます。過去年のJSONは履歴として保存できます。未確認の情報はリンクのみとし、前年の予定をそのまま流用しません。


## 県全域版の追加データ再生成

```sh
# 新潟市：Python lxml をインストール済みの環境
python tools/fetch-niigata-waste.py /tmp/niigata-waste
python tools/convert-niigata-waste.py /tmp/niigata-waste /tmp/niigata-full-waste.json
python tools/split-niigata-waste.py /tmp/niigata-full-waste.json data/2026-2027/niigata
python tools/convert-nagaoka-waste.py /tmp/nagaoka-csv
python tools/test-prefecture.py
```

- [新潟市 年末年始の業務案内](https://www.city.niigata.lg.jp/kurashi/nenmatsunenshiR8-R9.html)
- [新潟市 地区別ごみカレンダー](https://www.city.niigata.lg.jp/kurashi/gomi/gomishigen/gomidasi/gomi_calemder/)（公式ページの曜日・回数・例外規則を展開。紙の地区別カレンダーとサンプル照合）
- [長岡市 ごみ収集日カレンダーCSV](https://www.city.nagaoka.niigata.jp/shisei/cate10/kankyo/19.html)（CC BY）
- [粟島浦村公式サイト](https://www.vill.awashimaura.lg.jp/)（公式ごみカレンダーの日付を目視照合）
- その他の施設・医療・交通・初詣は個別JSONの出典と確認日を参照。
