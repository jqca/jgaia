"""JGAIA バイブコーディング講座 各コース詳細ページ（GA/GB/GC/GD/GE）"""
import os
from flask import Response, request, render_template
import json

from inquiry_store import save_inquiry

RESEND_API_KEY = os.getenv("RESEND_API_KEY", "")
SENDER_EMAIL = os.getenv("SENDER_EMAIL", "info@jgaia.org")

# ─────────────────────────────────────────
# コースデータ
# ─────────────────────────────────────────
COURSES = {
    "ga": {
        "id": "ga",
        "code": "GA",
        "title": "生成AI入門1日",
        "subtitle": "ChatGPT・Claude・Gemini の違いと使い分けから業務活用まで",
        "gradient": "linear-gradient(135deg, #1565c0, #0288d1)",
        "accent": "#0288d1",
        "accent_light": "#4fc3f7",
        "duration": "1日（6時間）",
        "price": "49,800",
        "price_num": 49800,
        "target": "生成AI未経験者・経営者・管理職",
        "format": "オンライン開催（会場開催も可・諸経費別途）",
        "capacity": "20名",
        "schedule": "10:00〜17:00（昼休憩1時間）",
        "subsidy": True,
        "subsidy_text": "",   # ⛔ 手打ちしない。下部で booking から入れる
        "curriculum": [
            ("生成AIの基礎知識", "ChatGPT / Claude / Gemini の違いと使い分け。大規模言語モデル（LLM）の仕組みを直感的に理解します。"),
            ("プロンプトエンジニアリング入門", "効果的な指示の書き方。ゼロショット・Few-shot・Chain of Thought の3パターンを実践的に習得します。"),
            ("業務での活用事例", "文書作成・要約・翻訳・データ分析。実際の業務シーンを想定したライブデモで即戦力を身につけます。"),
            ("AIツールの比較と選定", "用途別おすすめツール。コスト・精度・セキュリティの観点から自社に最適なAIを選ぶ判断軸を学びます。"),
            ("セキュリティ・倫理の基礎", "機密情報の取り扱い。ハルシネーション・著作権・個人情報保護の3大リスクと対策を押さえます。"),
            ("ハンズオン：業務改善プロンプトを作成", "自分の業務課題をAIで解決するプロンプトを設計・実行。講師フィードバック付きで完成度を高めます。"),
        ],
        "outcomes": [
            ("主要AI 3ツールを使いこなせる", "ChatGPT・Claude・Gemini それぞれの得意分野を理解し、業務に合ったツールを選べるようになります。"),
            ("業務を30%効率化するプロンプトが書ける", "報告書作成・議事録要約・データ整理など、日常業務に即座に適用できるプロンプトを持ち帰れます。"),
            ("AIリスクを正しく理解できる", "機密情報漏洩・ハルシネーション・著作権侵害のリスクを理解し、安全なAI活用ルールを策定できます。"),
        ],
        "faq": [
            ("プログラミング経験がなくても大丈夫ですか？", "はい、プログラミング経験は一切不要です。パソコンの基本操作（ブラウザでの文字入力）ができれば問題ありません。"),
            ("会社のPCから受講できますか？", "はい、ChromeまたはEdgeブラウザがあればオンラインで受講可能です。社内セキュリティポリシーでAIツールへのアクセスが制限されている場合は、事前にご相談ください。"),
            ("受講後のサポートはありますか？", "受講後30日間、メールでの質問サポートを無料で提供しています。また、修了者限定のSlackコミュニティにご招待します。"),
            ("助成金を利用する場合の手続きは？", "東京しごと財団「DXリスキリング助成金」の対象です（受講料の3/4・法人が従業員を派遣する場合）。Jグランツで研修開始の1ヶ月前までに事前申請が必要です。詳しい手続きと当社が発行する書類は /subsidy をご覧ください。"),
        ],
    },
    "gap": {
        "id": "gap",
        "code": "GA-P",
        "title": "生成AI入門1日（法人向け・少人数）",
        "subtitle": "貴社の実業務を題材に、少人数で演習する法人向けの生成AI入門",
        "gradient": "linear-gradient(135deg, #0f4c81, #1565c0)",
        "accent": "#1565c0",
        "accent_light": "#64b5f6",
        "duration": "1日（6時間）",
        "price": "110,000",
        "price_num": 110000,
        "target": "従業員を研修に派遣される法人（助成金の対象講座）",
        "format": "",
        "capacity": "12名",
        "schedule": "10:00〜17:00（昼休憩1時間）",
        "subsidy": True,
        "subsidy_text": "",
        "curriculum": [
            ("生成AIの基礎と自社での位置づけ", "ChatGPT / Claude / Gemini の違いと使い分け。貴社の業種・業務に照らして、どこから着手すべきかを整理します。"),
            ("自社業務を題材にしたプロンプト設計", "実際にお使いの資料・帳票・問い合わせ文面を題材に、その場で使えるプロンプトを設計します。"),
            ("部門別の適用演習", "営業・管理・企画など、参加者の担当業務ごとに分かれて演習。持ち帰ってすぐ使える形まで仕上げます。"),
            ("社内利用ルールの策定", "機密情報の取り扱い、生成物の確認手順、禁止事項。貴社のガイドラインの草案をその場で作ります。"),
            ("定着のしかけ", "研修後に使われなくなる原因と対策。社内展開の進め方、効果の測り方を設計します。"),
            ("成果発表とフィードバック", "各参加者が作成したプロンプト・ルール案を共有。講師が個別に講評します。"),
        ],
        "outcomes": [
            ("自社業務に直結したプロンプトを持ち帰れる", "一般的な例題ではなく、貴社の実際の資料・業務を題材に演習するため、翌日から使えます。"),
            ("社内AI利用ガイドラインの草案ができる", "機密情報の扱いと確認手順を含むルールの草案を、研修内で完成させます。"),
            ("少人数で全員に講師の目が届く", "定員12名。参加者ごとの業務に合わせた個別の講評を行います。"),
        ],
        "faq": [
            ("GAとの違いは何ですか？", "内容の骨格は同じですが、GA-Pは定員12名の少人数制で、貴社の実業務を題材に演習します。助成金の対象経費の上限に合わせた法人向けの構成です。"),
            ("助成金はいくら使えますか？", "東京しごと財団のDXリスキリング助成金で受講料（税抜）の4分の3、上限75,000円が助成されます。本コースはその上限にちょうど届く設計で、実質のご負担は35,000円です。"),
            ("個人でも申し込めますか？", "個人・小規模の方は同内容のGA（59,600円・認定試験の受験料込み）をご利用ください。助成金は法人が従業員を派遣される場合のみ対象です。"),
            ("会場で実施できますか？", "はい。オンラインが既定ですが、貴社の会議室での実施も承ります。会場費・機材費・講師の交通費および宿泊費は別途お見積りです。"),
        ],
    },
    "gb": {
        "id": "gb",
        "code": "GB",
        "title": "バイブコーディング実践1日",
        "subtitle": "AIに「こんなアプリ作って」と伝えるだけ。コード不要のアプリ開発体験",
        "gradient": "linear-gradient(135deg, #4527a0, #7b1fa2)",
        "accent": "#7b1fa2",
        "accent_light": "#ce93d8",
        "duration": "1日（6時間）",
        "price": "49,800",
        "price_num": 49800,
        "target": "業務アプリを自作したいビジネスパーソン",
        "format": "オンライン開催（会場開催も可・諸経費別途）",
        "capacity": "15名",
        "schedule": "10:00〜17:00（昼休憩1時間）",
        "subsidy": True,
        "subsidy_text": "",   # ⛔ 手打ちしない。下部で booking から入れる
        "curriculum": [
            ("バイブコーディングとは", "AIに「こんなアプリ作って」と伝える開発手法。Andrej Karpathy 氏が提唱した最新のソフトウェア開発パラダイムを解説します。"),
            ("開発環境セットアップ", "Claude Code / Cursor / Bolt.new の3ツールを実際にセットアップ。アカウント作成から初回実行までを丁寧にガイドします。"),
            ("プロンプトで業務アプリを作る", "日報管理・在庫管理・顧客リストなど、実務で使えるアプリを自然言語の指示だけで構築する体験をします。"),
            ("デザインとUI/UXの基本", "見やすいダッシュボードの作り方。色・レイアウト・フォントの3要素をAIに的確に伝えるテクニックを学びます。"),
            ("デプロイ入門", "作ったアプリを公開する方法。Railway / Vercel / Render を使った無料デプロイの手順を実践します。"),
            ("成果発表＋フィードバック", "受講者が作成したアプリを発表。講師と参加者からフィードバックを受け、改善ポイントを明確にします。"),
        ],
        "outcomes": [
            ("コード不要で業務アプリが作れる", "プログラミング経験ゼロでも、AIへの指示だけで実用的なWebアプリを構築できるスキルを習得します。"),
            ("3つの開発ツールを使い分けられる", "Claude Code・Cursor・Bolt.new それぞれの特徴を理解し、用途に応じて最適なツールを選択できます。"),
            ("作ったアプリを世界に公開できる", "デプロイの基本を習得し、自分が作ったアプリをURLで共有・公開できるようになります。"),
        ],
        "faq": [
            ("コースGAを先に受講する必要がありますか？", "必須ではありませんが、生成AIの基礎知識があるとスムーズです。AIツールを初めて使う方はコースGAの先行受講をおすすめします。"),
            ("どんなアプリが作れますか？", "日報管理、在庫管理、顧客リスト、タスク管理、アンケートフォーム、ダッシュボードなど、Webブラウザで動くアプリ全般が対象です。"),
            ("自分のPCが必要ですか？", "はい、ノートPCをご持参ください。Windows / Mac どちらでも問題ありません。事前セットアップ手順は申込後にメールでお送りします。"),
            ("受講後もアプリを使い続けられますか？", "はい、受講中に作成したアプリはすべてご自身のものです。デプロイしたアプリは受講後も無料で運用を継続できます。"),
        ],
    },
    "gc": {
        "id": "gc",
        "code": "GC",
        "title": "AI業務自動化マスター",
        "subtitle": "全5回の夜間集中コース。RAG・AIエージェント・ワークフロー自動化を体系的に習得",
        "gradient": "linear-gradient(135deg, #00695c, #00897b)",
        "accent": "#00897b",
        "accent_light": "#80cbc4",
        "duration": "全5回（各2.5時間）計12.5時間",
        "price": "68,000",
        "price_num": 68000,
        "target": "働きながらAI自動化スキルを身につけたい社会人",
        "format": "オンライン（毎週水曜19:00〜21:30）",
        "capacity": "30名",
        "schedule": "毎週水曜 19:00〜21:30（全5回）",
        "subsidy": False,
        "subsidy_text": "",
        "curriculum": [
            ("Week 1: プロンプト設計の深化", "システムプロンプト・Few-shot・Chain of Thought の3手法を深掘り。複雑なタスクを分解して高精度な出力を得るテクニックを習得します。"),
            ("Week 2: RAG（検索拡張生成）でナレッジベース構築", "社内文書をベクトル化してAIに読ませる技術。自社専用のAIアシスタントを構築する実践ワークショップです。"),
            ("Week 3: AIエージェント入門", "複数ツールの連携自動化。AIが自律的にWeb検索・データ取得・レポート作成を行うエージェントの設計パターンを学びます。"),
            ("Week 4: ワークフロー自動化", "Make / Zapier とAIを組み合わせた業務自動化。メール→要約→Slack通知など、ノーコードで構築する自動化パイプラインを実践します。"),
            ("Week 5: 卒業制作＋発表会", "自社業務の自動化プロトタイプを制作。講師・参加者からのフィードバックを受け、実運用に向けた改善計画を策定します。"),
        ],
        "outcomes": [
            ("社内ナレッジをAIで活用できる", "RAG技術を使って、社内マニュアル・FAQ・議事録をAIが参照できるナレッジベースを構築するスキルを身につけます。"),
            ("業務フローを自動化できる", "Make / Zapier とAIを組み合わせて、手作業で行っていた定型業務を自動化するワークフローを設計・構築できます。"),
            ("AIエージェントを設計できる", "複数ツールを連携させて自律的にタスクを実行するAIエージェントの基本設計パターンを習得します。"),
            ("卒業制作で実績を作れる", "自社業務の自動化プロトタイプを完成させ、社内提案や転職ポートフォリオとして活用できます。"),
        ],
        "faq": [
            ("途中の回を欠席した場合はどうなりますか？", "各回の録画アーカイブを翌日までに共有します。欠席された回は録画で学習し、次回までにキャッチアップいただけます。"),
            ("コースGA・GBの受講は前提ですか？", "前提ではありませんが、生成AIの基本操作（プロンプト入力・ツールの使い分け）ができることが望ましいです。"),
            ("会社の業務データを使っても大丈夫ですか？", "RAGのハンズオンではサンプルデータを用意しています。自社データを使用する場合は、社内の情報セキュリティポリシーをご確認の上、自己責任でお願いします。"),
            # ⛔ ここに「対象外」と書き戻さないこと（2026-08-17 に対象化した）。
            #    助成の要件は「1研修あたり」3〜10時間未満で、本コースは
            #    週1〜2／週3〜5 の2研修として掲載しているため要件を満たす。
            ("助成金は使えますか？", "使えます。本コースは1研修あたり6.25時間の研修を2本という構成で掲載しており、東京しごと財団のDXリスキリング助成金（1研修あたり3時間以上10時間未満）の要件を満たします。1研修ごとに交付申請でき、受講料の4分の3が助成されます。法人が従業員の方を研修として派遣し、受講料の全額を法人が負担する場合が対象です（代表者ご本人・個人事業主ご本人は対象外）。"),
        ],
    },
    "gd": {
        "id": "gd",
        "code": "GD",
        "title": "AIセキュリティ・ガバナンス",
        "subtitle": "AI利活用のリスクを正しく理解し、社内ガイドライン策定まで実践する1日集中コース",
        "gradient": "linear-gradient(135deg, #b71c1c, #d84315)",
        "accent": "#d84315",
        "accent_light": "#ff8a65",
        "duration": "1日（6時間）",
        "price": "49,800",
        "price_num": 49800,
        "target": "AI利用ルール策定担当者・情報セキュリティ担当",
        "format": "オンライン開催（会場開催も可・諸経費別途）",
        "capacity": "15名",
        "schedule": "10:00〜17:00（昼休憩1時間）",
        "subsidy": True,
        "subsidy_text": "",   # ⛔ 手打ちしない。下部で booking から入れる
        "curriculum": [
            ("生成AIのリスク全体像", "ハルシネーション・情報漏洩・著作権侵害の3大リスクを、国内外の実際のインシデント事例とともに体系的に解説します。"),
            ("社内AIガイドライン策定ワークショップ", "自社の業種・規模・リスク許容度に合わせたAI利用ルールをグループワーク形式で策定。テンプレートを持ち帰れます。"),
            ("プロンプトインジェクション攻撃と対策", "悪意あるプロンプトでAIの挙動を乗っ取る攻撃手法と、入力検証・出力フィルタリング等の防御策を実演します。"),
            ("個人情報保護法・AI事業者ガイドラインへの対応", "2024年改正個人情報保護法・経産省AI事業者ガイドラインの要点を整理。法務部門との連携ポイントを解説します。"),
            ("セキュアなAI活用アーキテクチャ設計", "オンプレミス / プライベートクラウド / API経由の3パターンで、機密データを守りながらAIを活用する構成を設計します。"),
            ("インシデント対応演習", "AI起因のセキュリティインシデント（情報漏洩・誤情報公開等）を模擬体験。初動対応から再発防止策までをチームで実践します。"),
        ],
        "outcomes": [
            ("社内AIガイドラインを策定できる", "自社の業種・規模に合ったAI利用ルールのテンプレートを完成させ、経営層への提案資料として活用できます。"),
            ("AIセキュリティリスクを評価できる", "プロンプトインジェクション・データ漏洩・ハルシネーション等のリスクを体系的に評価し、対策優先度を判断できます。"),
            ("インシデント対応力が身につく", "AI起因のセキュリティ事故が発生した際の初動対応・報告フロー・再発防止策を実践的に習得します。"),
        ],
        "faq": [
            ("技術者でなくても理解できますか？", "はい、技術的な内容は平易な言葉で解説します。情報セキュリティ担当・法務・経営企画など、非技術者の方にもわかりやすい内容です。"),
            ("策定したガイドラインはそのまま使えますか？", "ワークショップで作成するガイドラインはテンプレートベースです。自社の就業規則・情報セキュリティポリシーとの整合性を確認の上、適宜カスタマイズしてご利用ください。"),
            ("コースGAの受講は必要ですか？", "必須ではありませんが、生成AIの基本的な操作経験があると理解がスムーズです。ChatGPT等を業務で使ったことがあれば十分です。"),
            ("法務部門のメンバーも参加できますか？", "むしろ推奨します。ガイドライン策定ワークショップは法務・IT・経営企画の複数部門から参加いただくと、より実効性の高いルールを策定できます。"),
        ],
    },
    "ge": {
        "id": "ge",
        "code": "GE",
        "title": "AIクリエイティブデザイン",
        "subtitle": "AI画像・動画・音声生成の最前線。ブランドアセットをAIで制作するスキルを1日で習得",
        "gradient": "linear-gradient(135deg, #283593, #3949ab)",
        "accent": "#3949ab",
        "accent_light": "#7986cb",
        "duration": "1日（6時間）",
        "price": "49,800",
        "price_num": 49800,
        "target": "デザイン・マーケティング・広報担当者",
        "format": "オンライン開催（会場開催も可・諸経費別途）",
        "capacity": "15名",
        "schedule": "10:00〜17:00（昼休憩1時間）",
        "subsidy": True,
        "subsidy_text": "",   # ⛔ 手打ちしない。下部で booking から入れる
        "curriculum": [
            ("AI画像生成の基礎", "GPT-Image / Midjourney / Stable Diffusion の3ツールを比較。それぞれの得意分野・画風・料金体系を整理します。"),
            ("プロンプトで思い通りの画像を作る", "構図・スタイル・色彩をプロンプトで制御するテクニック。ネガティブプロンプト・シード値・ControlNet の活用法を実践します。"),
            ("AI動画生成", "Sora / Runway / Veo の最新動画生成AIを体験。テキストから動画、画像から動画、動画の編集・拡張までを実演します。"),
            ("AI音声・ナレーション生成", "ElevenLabs / VOICEVOX を使った高品質音声生成。多言語ナレーション・感情制御・音声クローニングの可能性を探ります。"),
            ("ブランドアセット制作ワークショップ", "ロゴ・バナー・SNS素材をAIで制作。ブランドガイドラインに沿った一貫性のあるビジュアルアイデンティティを構築します。"),
            ("著作権・商用利用の注意点", "AI生成コンテンツの著作権・商用利用ルールを解説。文化庁ガイドライン・各ツールの利用規約を整理し、安全な運用方法を学びます。"),
        ],
        "outcomes": [
            ("AIで高品質なビジュアルを制作できる", "画像・動画・音声の3領域でAI生成ツールを使いこなし、プロレベルのクリエイティブ素材を短時間で制作できます。"),
            ("ブランド一貫性を保ったデザインが作れる", "ブランドガイドラインに沿って、ロゴ・バナー・SNS素材をAIで効率的に量産するワークフローを構築できます。"),
            ("著作権リスクを回避できる", "AI生成コンテンツの著作権・商用利用の法的リスクを理解し、安全にビジネス活用するための判断基準を持てます。"),
        ],
        "faq": [
            ("デザインの専門知識は必要ですか？", "不要です。AIツールが画像・動画・音声を生成するため、デザインスキルがなくてもプロンプト（指示文）が書ければ参加できます。"),
            ("生成した画像を商用利用できますか？", "ツールによって利用規約が異なります。講座内で各ツールの商用利用条件を詳しく解説し、安全な運用方法をお伝えします。"),
            ("動画編集ソフトは必要ですか？", "不要です。講座ではブラウザベースのAI動画生成ツールを使用します。ローカルソフトのインストールは必要ありません。"),
            ("制作したアセットは持ち帰れますか？", "はい、ワークショップで制作したすべてのクリエイティブ素材（画像・動画・音声）はダウンロードしてお持ち帰りいただけます。"),
        ],
    },
}

# ⛔ 助成金の表示を手打ちしないこと（2026-08-15）。旧「実質 ¥24,800〜」は
#    事業外スキルアップ助成金（上限25,000円）の値で、いま案内すべき
#    DXリスキリング助成金（3/4・上限75,000円）とは金額が違う。
#    判定も金額も booking.subsidy_for() の1か所から作る。
import booking as _booking  # noqa: E402

_booking.apply_subsidy_tags(COURSES.values())
_booking.apply_delivery(COURSES.values())
_booking.apply_prices(COURSES.values())
_booking.apply_exam(COURSES.values())


# ─────────────────────────────────────────
# ルート登録
# ─────────────────────────────────────────
def register_vibe_coding_course_routes(app):
    """Flask appにコース詳細ルートを登録"""

    @app.route("/vibe-coding/course-ga")
    def course_ga():
        return Response(_render_course_page("ga"), mimetype="text/html")

    @app.route("/vibe-coding/course-gap")
    def course_gap():
        return Response(_render_course_page("gap"), mimetype="text/html")

    @app.route("/vibe-coding/course-gb")
    def course_gb():
        return Response(_render_course_page("gb"), mimetype="text/html")

    @app.route("/vibe-coding/course-gc")
    def course_gc():
        return Response(_render_course_page("gc"), mimetype="text/html")

    @app.route("/vibe-coding/course-gd")
    def course_gd():
        return Response(_render_course_page("gd"), mimetype="text/html")

    @app.route("/vibe-coding/course-ge")
    def course_ge():
        return Response(_render_course_page("ge"), mimetype="text/html")

    @app.post("/api/course-inquiry")
    def course_inquiry():
        data = request.form
        name = data.get("name", "")
        email = data.get("email", "")
        company = data.get("company", "")
        phone = data.get("phone", "")
        course = data.get("course", "")
        message = data.get("message", "")

        # スパム判定。⛔ 保存もメールもせずに、成功と同じ画面を返す
        #    （弾いたことをボットに教えない）。
        import antispam
        spam = antispam.check(request, {
            'name': name, 'email': email, 'message': message,
            antispam.HONEYPOT_FIELD: data.get(antispam.HONEYPOT_FIELD),
            'ts': data.get('ts'),
            'h-captcha-response': data.get('h-captcha-response'),
        })
        if spam:
            app.logger.info('[course-inquiry] スパムとして遮断: %s', spam)
            return redirect(url_for('thank_you')) if 'thank_you' in app.view_functions \
                else Response('お申し込みを受け付けました。', mimetype='text/plain')

        # お申し込みの区分（2026-12-23・必須）。⛔ 区分の無い申込を保存しない
        import applicant_kind
        kind, kind_err = applicant_kind.parse(data, data.get("page_lang") or "ja")
        if kind_err:
            return Response(kind_err, status=400, mimetype='text/plain; charset=utf-8')
        company = kind["company"]

        # メールより先に保存する。ここまで来た申込は、この先で何が起きても失わない。
        # 2026-07-30まで、メール送信が唯一の記録手段で、送れなければ痕跡ごと消えていた。
        try:
            save_inquiry('course', {
                'course': course, 'name': name, 'email': email,
                'company': company, 'phone': phone, 'message': message,
                **applicant_kind.record(kind, name),
            })
        except Exception as e:
            app.logger.error('問い合わせの保存に失敗: %s', e)
            return Response(
                'お申し込みを受け付けられませんでした。お手数ですが '
                'info@jgaia.org までメールでご連絡ください。',
                status=500, mimetype='text/plain; charset=utf-8')

        rk = os.environ.get("RESEND_API_KEY", RESEND_API_KEY)
        if not rk:
            # 受付自体は成立しているが、確認メールは出ていない。
            # 「送信しました」と嘘をつかず、運用側にも気づけるようログに出す。
            app.logger.error(
                'RESEND_API_KEY が未設定のため確認メールを送信できませんでした'
                '（申込は保存済み）: %s / %s', name, course)
        if rk:
            try:
                import resend
                resend.api_key = rk
                body = (
                    f"コース: {course}\n"
                    f"お名前: {name}\n"
                    f"メール: {email}\n"
                    f"会社名: {company}\n"
                    f"電話: {phone}\n\n"
                    f"メッセージ:\n{message}\n"
                    + applicant_kind.mail_block(kind, name)
                )
                from mail_targets import notify_payload
                resend.Emails.send(notify_payload(
                    f"【JGAIA講座問い合わせ】{course} - {applicant_kind.subject_tag(kind)} / {name}",
                    reply_to=email, text=body))

                auto_body = (
                    f"{name} 様\n\n"
                    f"お問い合わせありがとうございます。\n"
                    f"以下の内容で受け付けました。\n\n"
                    f"コース: {course}\n"
                    + applicant_kind.mail_block(kind, name) + "\n"
                    f"担当者より2営業日以内にご連絡いたします。\n\n"
                    f"一般社団法人日本生成AI協会（JGAIA）"
                )
                auto_subject = "【JGAIA】お問い合わせありがとうございます"
                # 英語ページ（/en/vibe-coding/course-*）から来た申込者本人への自動返信だけ英語に。
                # 送り先 /api/course-inquiry は /en の下に無いので、フォームの page_lang で見分ける。
                # 社内への通知（上）は日本語のまま。
                if data.get("page_lang") == "en":
                    auto_body = (
                        f"Dear {name},\n\n"
                        f"Thank you for your inquiry.\n"
                        f"We have received it with the following details.\n\n"
                        f"Course: {course}\n"
                        + applicant_kind.mail_block(kind, name, lang="en") + "\n"
                        f"A member of our staff will contact you within two business days.\n"
                        f"Please note that our courses and exams are conducted in Japanese.\n\n"
                        f"Japan Generative AI Association (JGAIA)"
                    )
                    auto_subject = "[JGAIA] Thank you for your inquiry"
                resend.Emails.send({
                    "from": SENDER_EMAIL,
                    "to": [email],
                    "subject": auto_subject,
                    "text": auto_body,
                })
            except Exception as e:
                # 握り潰すと「確認メールを送りました」と表示したまま誰にも届かない。
                # 申込は保存済みなので受付は成立させるが、失敗は必ず記録する。
                app.logger.error('確認メールの送信に失敗（申込は保存済み）: %s', e)

        return Response(_render_thank_you_page(course, name), mimetype="text/html")


# ─────────────────────────────────────────
# ページレンダリング
# ─────────────────────────────────────────
def _render_course_page(course_id):
    """コース詳細ページ — base.html を継承するJinjaテンプレートで描画"""
    c = COURSES[course_id]
    # 英語ページ（/en/vibe-coding/course-*）では英語の表を使う。日本語ページでは何も変わらない。
    # ⛔ vibe_coding_courses_en はここで import する（あちらが本モジュールを import するため）。
    import en_pages
    if en_pages.is_en():
        import vibe_coding_courses_en
        c = en_pages.pick(c, vibe_coding_courses_en.COURSES[course_id])
    # ⛔ 開催日があるのに「お問い合わせ」しか出さないこと（2026-08-17 社長ご質問で
    #    発覚）。日程が公開されていれば予約へ送り、フォームは相談用に降ろす。
    #    出どころは booking.open_slots() の1か所（一人会社の講座と同じ判断）。
    return render_template("course_detail.html", c=c,
                           slot=_booking.open_slots(c["code"]))


def _render_thank_you_page(course, name):
    """送信完了ページ — base.html を継承"""
    return render_template("thank_you.html", course=course, name=name)
