[English](README.md) · [中文](README.zh-CN.md) · 日本語 · [한국어](https://ui.oiloil.org/ko/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=lang-bar) · [Deutsch](https://ui.oiloil.org/de/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=lang-bar) · [Español](https://ui.oiloil.org/es/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=lang-bar)

# Oil UI

[![GitHub Stars](https://img.shields.io/github/stars/oil-oil/oil-ui?style=flat-square&color=292e2b)](https://github.com/oil-oil/oil-ui/stargazers) [![Latest Release](https://img.shields.io/github/v/release/oil-oil/oil-ui?style=flat-square&color=4a5d4e&label=version)](https://github.com/oil-oil/oil-ui/releases) [![License: MIT](https://img.shields.io/github/license/oil-oil/oil-ui?style=flat-square&color=60675f)](LICENSE) [![skills.sh](https://img.shields.io/badge/skills.sh-install-4a5d4e?style=flat-square)](https://www.skills.sh/oil-oil/oil-ui/oil-ui) [![Live Gallery](https://img.shields.io/badge/gallery-live_demos-3d5a45?style=flat-square)](https://ui.oiloil.org/ja/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=badge-gallery) [![Skill Comparison](https://img.shields.io/badge/skill_comparison-4_skills-5b533b?style=flat-square)](https://ui.oiloil.org/ja/guide/ui-design-skills-tested/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=badge-benchmark)

Oil UI は Claude Code、Codex、Cursor で使えるオープンソースの UI デザインスキルです。要件をもとに、実際に動くウェブサイトやアプリ画面、ダッシュボード、コンポーネントを作れます。通常は一つの案から始めますが、希望すれば三つの案を一つの HTML ページで比較できます。

[AI が作ったような画一的な UI を改善する](https://ui.oiloil.org/ja/guide/fix-ai-ui-slop/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=hero-antislop)には、「入れ子のカードを減らして、主な操作を目立たせ、パソコンとスマホのスクリーンショットで確認して」と頼んでみてください。既存プロジェクトの改修や `DESIGN.md` の整備には Oil UI Pro が使えます。

**[事例を見る →](https://ui.oiloil.org/ja/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=hero-cta-gallery)** · **[主なワークフロー](#主なワークフロー)** · **[クイックスタート](#クイックスタート)** · **[仕組みガイド](https://ui.oiloil.org/ja/intro/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=hero-cta-intro)** · **[実測比較](https://ui.oiloil.org/ja/guide/ui-design-skills-tested/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=hero-cta-benchmark)**

<p align="center">
  <a href="https://ui.oiloil.org/ja/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=hero-banner"><img src="./assets/readme/hero.en.webp" width="100%" alt="Oil UI の実出力：AI ウェブサイトビルダー Orvo に対する同一のブリーフから生成した 3 つの異なるランディングページ方向（01 Launch Garden、02 Open Doorway、03 Side by Side）"></a>
</p>

---

## 主なワークフロー

Oil UI は単なる比較生成ツールではありません。通常は 1 つの明確な方向性を推奨してそのまま実装まで進め、依頼された UI タスクに応じて以下のワークフローを切り替えます：

| ワークフロー | 内容 | エディション |
| --- | --- | --- |
| **0→1 インターフェース設計** | 既定で 1 つの明確な方向性を提案して確認後に構築（Web サイト・アプリ・管理画面・コンポーネント） | **オープンソース版** *（複数ページ展開・ワークスペース設計は Pro）* |
| **オンデマンド 3 方向比較** | 1 つのブリーフからオフライン HTML 比較ページを生成し、選んでから本実装へ | **オープンソース版** |
| **スクリーンショット／プロトタイプ再現** | 画像から忠実に再現しモバイル版も補完。ミニゲームの操作感やリアルタイム 3D にも対応 | **オープンソース版** *（既存コードへのマッピング検証は Pro）* |
| **独立実ブラウザ視覚レビュー** | デスクトップ／モバイル実画面で採点。読み取り専用レビューはファイルを変更しない *（ブラウザ非対応環境では自動スキップ）* | **オープンソース版** *（最大 3 回の仕上げは Pro）* |
| **既存プロジェクトの UI／フロー刷新** | 既存画面を診断し、ビジネスロジックを壊さずに UI 刷新・フロー改善・機能追加をソースから適用 | **Pro** *（オープンソース版は種別の切り分けに対応）* |
| **`DESIGN.md` ガバナンスと多段階磨き上げ** | 競合するデザイン指針を 1 つの `DESIGN.md` に統合、構造化された修正サイクル、単一コンポーネントの極限磨き上げ | **Pro** *（オープンソース版は矛盾の指摘に対応）* |
| **専用コンパニオンスキル** | 無料モーション設計＆コマ送り検査（`oil-motion-effect`）・操作フロー設計＆実地検証（`oil-ux`）、Pro 無料同梱のアートディレクション LP（`oil-art-landing`） | **`oil-motion-effect` · `oil-ux`：オープンソース版** · **`oil-art-landing`：Pro** |

---

## クイックスタート

**まずはブラウザで確認（インストール不要）：** [ライブ事例](https://ui.oiloil.org/ja/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=quickstart-gallery)（実際のプロンプトと使用モデル付き）や、[仕組みと事例ガイド](https://ui.oiloil.org/ja/intro/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=quickstart-intro)をご覧いただけます。

**ローカルで試す（約 90 秒）：**

### 1. スキルをインストール

```bash
npx skills add oil-oil/oil-ui --skill oil-ui
```

または、スキルを導入できるエージェントに次を送ってください：

```text
次のコマンドを実行して oil-ui をインストールしてください：npx skills add oil-oil/oil-ui --skill oil-ui
```

<details>
<summary>特定エージェント向け導入（Claude Code / Cursor / Codex / DeepSeek Harness）・手動導入</summary>

- **対象エージェントを指定して導入**（ユーザー全体に入れる場合は `-g` を追加）：
  ```bash
  npx skills add oil-oil/oil-ui --skill oil-ui -a claude-code
  npx skills add oil-oil/oil-ui --skill oil-ui -a cursor
  npx skills add oil-oil/oil-ui --skill oil-ui -a codex
  ```
- **DeepSeek Harness**：ネイティブプラグイン [dsh-oil-ui](https://github.com/oil-oil/dsh-oil-ui)（`dsh plugin --profile web add github:oil-oil/dsh-oil-ui`）を利用できます（無料版を同梱し、ローカルの Oil UI Pro も自動検出）。
- **手動導入**：`oil-oil/oil-ui` をクローンし、`SKILL.md` と `references/`・`assets/`・`scripts/` をエージェントのスキルフォルダ（例：`~/.claude/skills/oil-ui` や `.cursor/skills/oil-ui`）に配置してください。
- *すでに Oil UI Pro をお持ちの場合*：オープンソース版は同時導入しないでください（同じ依頼を奪い合います）。

</details>

### 2. タスクに合わせてプロンプトを送る

- **0→1 単一方向で構築（既定）：**
  ```text
  oil-ui を使ってチーム向け SaaS のレスポンシブ料金ページを設計・実装して。コードを書く前にまず 1 つの明確な方向性を提案して。
  ```
- **3 方向比較（上のヒーローを再現）：**
  ```text
  oil-ui を使って AI ウェブサイトビルダー「Orvo」の異なる 3 つのデザイン方向を比較ページにまとめて。選んだ 1 つをレスポンシブ実装して。
  ```
- **読み取り専用ビジュアル＆UX レビュー：** `「oil-ui でこのトップページをデスクトップとモバイルのスクリーンショットからレビューし、改善点と理由を整理して。ファイルは変更しないで。」`
- **スクリーンショット再現：** `「oil-ui でこのスクリーンショットを忠実に再現し、390px のモバイルレイアウトも追加して。」`
- **既存プロジェクトの改善：** `「oil-ui で既存ページの視覚的ノイズを診断し、現在のデザイン指針に沿ってロジックを壊さず改善案を出して。」`

### 目的をひと言で伝える

うまく説明できないときは、スキル名のあとに目的の言葉と対象を続けてください。例：`/oil-ui simplify 設定ページ`

| 目的 | 内容 |
| --- | --- |
| `improve` | 今のスタイルのまま、揃え・余白・階層の問題を直す |
| `simplify` | 余分な枠線、装飾、重複した情報を減らす。機能は削らない |
| `craft` | テンプレート感をなくし、見出し・配色・細部を仕上げる |
| `explore` | 3 つの異なる方向を並べ、1 つを選べるようにする |
| `unify` | ページ間で食い違う色・角丸・コンポーネントを洗い出し、基準を提案する |
| `mobile` | スマホの表示だけを直し、デスクトップは変えない |
| `review` | 問題点を挙げるだけで、コードは変更しない |

スキル名だけを送ると、このメニューが表示されます。

ブランド素材やスクリーンショット、既存コードがあればそのまま渡せます。途中の候補やスクリーンショットは `.oil-ui` に保存され、本番コードとアセットはプロジェクトへ直接書き出されます。

---

## オープンソース版でできること

### 1. 組み込みのオフライン 3 方向比較ページ

既定では 1 つの方向性を推奨しますが、比較を求めたときは `scripts/build_explorer.py` でオフライン HTML 比較ページを生成します。レイアウト・タイポグラフィ・配色・メインビジュアルのうち、任意の 2 方向で共通してよいのは**最大 1 要素まで**に制限し、色違いだけの量産を防ぎます。

<p align="center">
  <img src="./assets/readme/proof-compare.en.webp" width="100%" alt="組み込みのスタイル比較ページ：ベルギーの木工工房 Atelier Volders に対する 3 つの方向（01 Grain and Tenon、02 River Timber、03 The Wedged Oak）と Compare/Single・Desktop 1280/Mobile 390 切替バー">
</p>

HTML ファイル・画像・ローカル開発サーバー（`localhost`）を候補に並べられ、現行版を先頭にベースライン配置できます。`Desktop 1280` / `Mobile 390` 切替、実寸拡大、矢印キー移動に対応し、**Select** を押すとエージェントへ貼り戻せる選択文をコピーします。

### 2. 実ブラウザでのスクリーンショット検証

1. **プロダクトを理解し、具体的な北極星を定める。** 実装前にカテゴリと代表的な先行事例を確認し、抽象的な形容詞ではなく具体的な素材・場面・視覚体系から設計します。
2. **最初の画面をユーザーの目的に合わせる。** 管理画面やツールは最初の画面からデータと操作を直接提示し、説得・ブランド訴求ページのみ演出的なファーストビューを組みます。
3. **実画面のスクリーンショットで独立レビュー。** デスクトップとモバイルを開いて撮影し（`scripts/shoot.mjs`）、制作履歴を持たない独立レビュアーが階層・可読性を採点します。
4. **引き算のラウンドで仕上げる。** 過剰な装飾を削ぎ落とし、記憶に残る 1〜2 か所の細部を際立たせます。

> **ホスト環境とフォールバック：** 実画面スクリーンショットの視覚採点には画像閲覧可能なエージェントとローカルの Chrome / Chromium / Edge（Node.js 22+）、UX 検証には実行可能なプレビュー環境が必要です。視覚機能やローカルブラウザがない環境でも、方向性・レイアウト・コード自体はそのまま納品し、ブラウザ依存の検証を捏造せずスキップします。

### 3. あらゆるプロダクト形態での実出力

<p align="center">
  <a href="https://ui.oiloil.org/ja/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=showcase-banner"><img src="./assets/readme/showcase.en.webp" width="100%" alt="Oil UI で制作した 9 件の実事例：Tide サーフ予報アプリ、Fieldwork Type フォントサイト、Lumen Studio 管理画面、Vesper API 課金コンソール、Luma 睡眠アプリ、Still 再生ウィジェット、Off Hours 紅茶 EC、Dispatch API ドキュメント、Roam 旅行計画アプリ"></a>
</p>

### 4. 同梱オープンソーススキル：`oil-motion-effect` と `oil-ux`

**`oil-motion-effect`（モーション設計・手触り検査）**：AI 生成 UI にありがちな単調なフェードを解消します。押下時の即応感、トリガー起点のポップオーバー、キレのあるクローズ、オーバーシュートしないスプリングプリセットに加え、`motion_check.mjs` が定型 CSS/JS アニメーションを検出しコマ送りシートで手触りを検証します。

```bash
npx skills add oil-oil/oil-ui --full-depth --skill oil-motion-effect
```

**[モーションのインタラクティブデモと解説を見る →](https://ui.oiloil.org/ja/motion-effect/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=motion-effect)**

**`oil-ux`（操作フロー設計・UX ウォークスルー）**：画面を作る前に操作フローを整理し、不要な選択肢の削減、取り消せない操作の事前確認、長い一覧の固定操作バー、中断からの復帰と実地ウォークスルーに対応します。

```bash
npx skills add oil-oil/oil-ui --full-depth --skill oil-ux
```

**[oil-ux のインタラクティブデモを見る →](https://ui.oiloil.org/ja/ux/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=oil-ux)**

*（`oil-motion-effect` と `oil-ux` は `skills/` 配下にあるため `--full-depth` が必要です。）*

### 5. 比較とガイド

- **[UI デザインスキル 4 種の選び方](https://ui.oiloil.org/ja/guide/ui-design-skills-tested/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=guide-benchmark)**：Oil UI、`frontend-design`、`UI UX Pro Max`、`Impeccable` を機能で比較し、同じ依頼から各スキルが作った元のページとスクリーンショットを公開。
- **[客観比較ドキュメント：Oil UI vs. frontend-design vs. Impeccable vs. UI UX Pro Max](docs/comparisons/oil-ui-vs-frontend-design-impeccable-ui-ux-pro-max.md)**：バージョン・価格・依存関係・インストールコマンドを 1 つの機能表に整理。依存ゼロ、内蔵スタイルデータ、改善コマンドでは他のスキルが優位で、Oil UI が向かないケースも明記（Oil UI メンテナー執筆、2026-12-13 確認）。
- **[既存プロジェクトの UI をロジックを壊さず刷新するガイド](https://ui.oiloil.org/ja/guide/existing-project-ui-renovation/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=guide-renovation)**：ノイズ整理・レイアウト刷新・導線短縮の 3 ステップと、リポジトリ共通の `DESIGN.md` 抽出手法。
- **[AI らしいテンプレ UI（AI Slop）を直す引き算チェックリスト](https://ui.oiloil.org/ja/guide/fix-ai-ui-slop/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=guide-antislop)**：過剰な装飾バッジ、左端アクセントバー、三重ネストカード、架空 KPI の除去基準。
- **エージェント＆用途別ガイド**：[Claude Code](https://ui.oiloil.org/ja/guide/claude-code-ui-design/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=guide-claude) · [OpenAI Codex](https://ui.oiloil.org/ja/guide/codex-ui-design/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=guide-codex) · [SaaS ランディングページ](https://ui.oiloil.org/ja/guide/landing-page-design/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=guide-landing) · [管理画面・ワークスペース](https://ui.oiloil.org/ja/guide/dashboard-workspace-design/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=guide-dashboard) · [仕組みと実例ガイド](https://ui.oiloil.org/ja/intro/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=guide-intro)

---

<a id="オープンソース版と-pro"></a>
<a id="oil-ui-vs-oil-ui-pro"></a>

## オープンソース版と Oil UI Pro

オープンソース版は新規ページを白紙から見栄えよく仕上げ、視覚レビューまで完結できます。既存プロジェクトの安全な刷新、複数ページにまたがる `DESIGN.md` ガバナンス、最大 3 回の 9/10 目標ディープポリッシュ、アートディレクション LP が必要な場合は **Oil UI Pro** をご検討ください。

| 機能 | Oil UI（オープンソース版） | Oil UI Pro |
| --- | :---: | :---: |
| デザイン方向性と比較：カテゴリ設計、トーン、オフライン方向比較・ビフォー／アフター比較ページ | ✓ | ✓ |
| マルチステップ操作フロー比較ページ（全体ストーリーボード＆画面別レビュー） | | ✓ |
| ビジュアル設計：階層、タイポグラフィ、配色、余白、画像、スクロール演出 | ✓ | ✓ |
| スクリーンショット再現・ミニゲームのテンポとリアルタイム 3D | ✓ | ✓ |
| 同梱オープンソースモーションスキル（`oil-motion-effect`） | ✓（手動導入） | ✓（自動導入） |
| 同梱オープンソース UX スキル（`oil-ux`）：操作フロー設計、実地検証、中断復帰・結果確認 | ✓（手動導入） | ✓（自動導入） |
| 独立視覚レビュー | 1 回の視覚採点 | ブラインドレビュー＋最大 3 回の仕上げと方向性の重複チェック |
| ダイアログ、ポップオーバー、デスクトップとモバイルのレイアウト | | ✓ |
| 管理画面・ツール：オブジェクト中心のワークスペース骨格を一貫維持 | | ✓ |
| 既存プロジェクトの UI 改善と新機能の実装 | 変更の種類を判別 | ✓ |
| プロトタイプから本番コードへ：コンポーネント対応表と並列監査 | 丸ごとコピペを回避 | ✓ |
| デザインシステム統治：`DESIGN.md` 作成と矛盾ルールの統合 | 矛盾を指摘 | ✓ |
| 複数ページ展開・構造化リビジョン・単一コンポーネントの極限磨き上げ | | ✓ |
| コード付き 19 種カードプロトタイプ・空間展開コンテナ・SVG／シェーダー演出 | | ✓ |
| 無料同梱 `oil-art-landing`：デスクトップ＆モバイルのアート LP 表現 | | ✓ |

### Pro に無料同梱：`oil-art-landing`

通常のプロダクト UI や管理画面に加え、**Oil UI Pro** には専用コンパニオンスキル **`oil-art-landing`** が追加費用なしで同梱されます。デスクトップ＆モバイルアプリ向けの多彩なビジュアルアンカー（赤外線フィルム、極地氷河、X 線暗室、温室モンステラ、長虹ガラス、活版空押し、テラコッタ砂丘、光学氷塊、藍染絞りなど）と派生ルールを備え、3 方向の比較から前景レイヤー付きのリアルな Web ページ実装まで一貫対応します。**[20 件のインタラクティブ事例を見る →](https://ui.oiloil.org/ja/art-landing/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=pro-art-landing)**

<p align="center">
  <a href="https://ui.oiloil.org/ja/art-landing/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=pro-art-landing"><img src="./assets/readme/art-landing.webp" width="100%" alt="Oil Art Landing 事例ハイライト：Kova、Aperture、Helixa、Serre、Bryo、Quicksilver、Succin、Duna などのデスクトップ＆モバイルビジュアル事例"></a>
</p>

**価格と導入：** Oil UI Pro は買い切り（**$19.99**・永久アップデート、画像生成 100 クレジット、`oil-art-landing` 無料同梱、`oil-motion-effect` と `oil-ux` 自動導入）。**[最新詳細・ご購入は ui.oiloil.org/ja/pro](https://ui.oiloil.org/ja/pro/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=comparison-table-pro)**、または次のコマンドでエージェントの案内に沿ってログイン・決済・導入できます：

```bash
npx github:oil-oil/oil-cli install oil-ui-pro
```

---

## 対応エージェント・動作要件・補足

- **対応エージェント**：Claude Code、Cursor、Codex、Windsurf、Cline、Antigravity、OpenCode、GitHub Copilot、Roo Code、DeepSeek Harness（[dsh-oil-ui](https://github.com/oil-oil/dsh-oil-ui)）、Kimi Code、Trae ほか `SKILL.md` 対応エージェント。
- **動作要件**：本体はホスト非依存の Markdown ワークフローです。比較ページ生成（`scripts/build_explorer.py`）は Python 3.10+、スクリーンショット／素材補助スクリプトは Node.js 22+ とローカルの Chrome / Chromium / Edge を使用します。
- **適用範囲**：UI/UX デザイン、レイアウト、フロントエンドの磨き上げに特化しています。バックエンド API や無関係なビジネスロジックは変更せず、読み取り専用レビューではファイルを一切編集しません。
- **バージョン確認**：利用時に最大 10 分に 1 回、`ui.oiloil.org` の公開バージョン一覧のみ参照します（プロジェクト内容は送信しません）。明示的に更新を依頼しない限りダウンロード・置換は行いません。キャッシュは `~/.local/state/oil/`（Windows は `%LOCALAPPDATA%\oil\`）、無効化は `OIL_NO_UPDATE_CHECK=1` です。

### 組み合わせて使う

- **[oil-tone](https://github.com/oil-oil/oil-tone)**：見出しや説明文を自然で読みやすい文章に整えます（英語・中国語対応）。
- **[Oil Studio](https://studio.oiloil.org/en/?utm_source=github&utm_medium=referral&utm_campaign=readme-ja&utm_content=use-with-studio)**：Apple Silicon Mac 向けの自動ズーム画面収録ツール。仕上げた UI のデモ動画収録や文字起こしベースのカット編集に対応。

## ライセンス

[MIT](LICENSE)
