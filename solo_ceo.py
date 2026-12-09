"""JGAIA 一人会社AI経営講座 — 概要LP + コース詳細 + 問い合わせAPI

ルート:
  /solo-ceo               概要LP（メイン集客ページ）
  /solo-ceo/course-spa    SP-A: AI経営 入門1日
  /solo-ceo/course-spb    SP-B: AI経営 実践マスター 全3回
  /solo-ceo/course-spc    SP-C: AI経営 夜間マスター全5回
  /solo-ceo/series        部門別編（バックオフィス・発信・開発・営業）の概要と申込（希望日を聞く）
  /solo-ceo/ai-secretary  AI秘書講座（単独講座）の概要と申込（希望日を聞く）
  /api/solo-inquiry       問い合わせAPI（Resend自動返信）
"""
import json
import os

from flask import render_template, request

from inquiry_store import inquiry_key, mark_mailed, save_inquiry

RESEND_API_KEY = os.environ.get("RESEND_API_KEY", "")

# 直近のメール送信失敗。/healthz から見えるようにして、
# 「鍵はあるのに実際は送れていない」状態を外から検知する。
# 2026-08-04: 鍵は設定済みなのに日次上限で送信が落ちていた。
# 設定の有無だけを見ていると正常に見えてしまう。
LAST_MAIL_ERROR = {"at": None, "kind": None}


def _now_jst():
    from datetime import datetime, timezone, timedelta
    return datetime.now(timezone(timedelta(hours=9))).strftime("%Y-%m-%d %H:%M:%S")
FROM_EMAIL = "info@jgaia.org"
NOTIFY_EMAIL = "takano.hidetaka@gmail.com"

COURSES = {
    "spa": {
        "id": "spa",
        "code": "SP-A",
        "title": "AI経営 入門1日",
        "subtitle": "AIチームの構築から業務自動化まで、一人会社AI経営の全体像を1日で掴む",
        "gradient": "linear-gradient(135deg, #1e3a5f, #2563eb)",
        "accent": "#2563eb",
        "accent_light": "#93c5fd",
        "duration": "1日（6時間）",
        "price": "49,800",
        "price_num": 49800,
        "target": "一人会社経営者・フリーランス・副業経営者",
        "format": "オンライン開催（会場開催も可・諸経費別途）",
        "capacity": "20名",
        "schedule": "10:00〜17:00（昼休憩1時間）",
        # 開催日はここに書かない。講師のカレンダー（booking.open_days）が
        # 唯一の出どころで、booking_summary() が画面に出す。
        # ⛔ 手打ちの日付を復活させないこと（講師が変えても古い日付が残る）
        "subsidy": False,
        "subsidy_text": "",
        "curriculum": [
            ("一人会社AI経営の全体設計",
             "なぜ今「AI×一人会社」なのか。AIチーム体制の実例から、組織設計の考え方と導入ステップを学びます。"),
            ("AI秘書・経理の構築",
             "スケジュール管理、経費処理、請求書発行をAIに任せる方法。即日導入できるツール選定と設定を実践します。"),
            ("営業・マーケティングの自動化",
             "提案書自動生成、顧客管理、SNS運用をAIで効率化。人を雇わずに営業力を10倍にする仕組みを構築します。"),
            ("AIツール比較と選定基準",
             "ChatGPT / Claude / Gemini の使い分け。コスト・品質・セキュリティの判断軸で自社最適なAIを選びます。"),
            ("セキュリティと法務リスク",
             "機密情報の取り扱い、AI生成物の著作権、個人情報保護。一人会社だからこそ押さえるべきリスク管理を学びます。"),
            ("ハンズオン：自社AI経営プランの設計",
             "あなたの事業に合わせたAI導入計画を設計。講師フィードバック付きで実行可能なプランに仕上げます。"),
        ],
        "outcomes": [
            ("AI経営の全体像を理解できる",
             "一人会社でAIチームを構築する設計思想と具体的な導入ステップを理解し、自社への適用方針を持ち帰れます。"),
            ("即日使えるAI業務自動化を習得",
             "秘書・経理・営業の3領域で、受講当日から使えるAI自動化の設定方法を実践的に学びます。"),
            ("投資判断に必要なコスト感覚を掴む",
             "AIツールの月額コスト、導入工数、ROI の現実的な数値を把握し、経営判断に活かせます。"),
        ],
        "faq": [
            ("プログラミング経験がなくても大丈夫ですか？",
             "はい、プログラミング経験は一切不要です。AIへの指示（プロンプト）を書く力を養う講座です。"),
            ("どのような業種の方を想定していますか？",
             "コンサルタント、士業、デザイナー、EC運営者など、人を雇わずに事業を運営されている方を想定した内容です。"),
            ("受講後のサポートはありますか？",
             "受講後30日間のメールサポートと、修了者限定コミュニティへの招待を提供しています。"),
        ],
    },
    "spb": {
        "id": "spb",
        "code": "SP-B",
        "title": "AI経営 実践マスター 全3回",
        "subtitle": "毎週土曜・全3回で、AIが回す経営システムを自社に実装する",
        "gradient": "linear-gradient(135deg, #312e81, #4f46e5)",
        "accent": "#4f46e5",
        "accent_light": "#a5b4fc",
        "duration": "全3回（各6時間 計18時間）",
        "price": "128,000",
        "price_num": 128000,
        "target": "一人会社経営者・スタートアップ創業者",
        "format": "オンライン開催（会場開催も可・諸経費別途）",
        "capacity": "15名",
        "schedule": "毎週土曜 10:00〜17:00（昼休憩1時間）・全3回",
        "subsidy": False,
        "subsidy_text": "",
        "curriculum": [
            ("第1回: AI組織設計 — 部門構築と役割定義",
             "秘書・経理・営業・開発の4部門をAIで構築。各部門の役割定義、ツール選定、データフローを設計します。"),
            ("第1回: バイブコーディング基礎 — AIでアプリを作る",
             "コードを書かずにAIへの指示だけで業務アプリを構築。顧客管理・タスク管理・ダッシュボードを1日目で形にします。"),
            ("第2回: 営業・マーケティング自動化システム",
             "提案書自動生成、メルマガ配信、SNS運用、リード管理の自動化パイプラインを構築します。"),
            ("第2回: 経理・バックオフィス自動化",
             "経費管理、請求書発行、売上集計、決算予測をAIで自動化。領収書OCR読取の実装も行います。"),
            ("第3回: 統合と運用 — AI経営ダッシュボード",
             "全部門のAIを統合する操縦席（コックピット）を構築。KPI監視、タスク管理、部門間連携を一元化します。"),
            ("第3回: スケーリング戦略と収益化",
             "AIシステムを活用した事業拡大戦略。複数事業の並行運営、外注管理、パートナー連携の設計を行います。"),
        ],
        "outcomes": [
            ("AI経営システムを自社に実装できる",
             "全3回で秘書・経理・営業・開発の4部門をAIで構築し、実際に稼働するシステムを持ち帰れます。"),
            ("バイブコーディングでアプリが作れる",
             "コードを書かずにAIへの指示だけで業務アプリを構築するスキルを習得。受講後も自力で開発を続けられます。"),
            ("事業拡大の実行計画を策定",
             "AI活用による業務効率化で生まれた時間を事業拡大に投資。具体的な収益化ロードマップを設計します。"),
        ],
        "faq": [
            ("SP-Aを受講していなくても参加できますか？",
             "はい、SP-Bは独立したカリキュラムです。ただしAIツールの基本操作経験があるとスムーズです。"),
            ("毎週通う必要がありますか？",
             "はい、第1回→第2回→第3回と積み上げ式のカリキュラムのため、3週つづけてのご参加をお願いしています。土曜開催なので、お仕事を休まずにご参加いただけます。"),
            ("受講に必要なツール・環境は？",
             "ノートPC（Chrome推奨）とインターネット環境があれば参加可能です。使用するAIツールのアカウントは事前にご案内します。"),
            ("法人研修として実施できますか？",
             "はい、法人向けカスタマイズ研修も承っています。お問い合わせフォームからご連絡ください。"),
        ],
    },
    "spc": {
        "id": "spc",
        "code": "SP-C",
        "title": "AI経営 夜間マスター 全5回",
        "subtitle": "毎週水曜夜、働きながら5週間でAI経営スキルを体系的に習得",
        "gradient": "linear-gradient(135deg, #0f766e, #0d9488)",
        "accent": "#0d9488",
        "accent_light": "#5eead4",
        "duration": "全5回（毎週水曜 19:00-21:30 / 計12.5時間）",
        "price": "68,000",
        "price_num": 68000,
        "target": "本業を持ちながら一人会社を立ち上げたい方・副業経営者",
        "format": "オンライン開催（会場開催も可・諸経費別途）",
        "capacity": "30名",
        "schedule": "毎週水曜 19:00〜21:30（全5回）",
        "subsidy": False,
        "subsidy_text": "",
        "curriculum": [
            ("Week 1: AI経営の設計図を描く",
             "一人会社の全体設計。AIで代替する業務と人がやるべき業務の切り分け。自社の「AI組織図」を作成します。"),
            ("Week 2: AI秘書・経理を構築する",
             "スケジュール管理、経費処理、請求書発行の自動化。Google Workspace連携で即稼働する体制を構築します。"),
            ("Week 3: 営業・集客をAIで自動化する",
             "SNS投稿、メルマガ、提案書の自動生成。YouTube・LinkedIn・Xの運用をAIで効率化する方法を学びます。"),
            ("Week 4: バイブコーディングで業務アプリを作る",
             "コード不要のアプリ開発。顧客管理・予約システム・ダッシュボードをAIへの指示だけで構築します。"),
            ("Week 5: 統合・運用・スケーリング",
             "全システムの統合テスト。KPI設定、改善サイクル、事業拡大に向けたロードマップを完成させます。"),
        ],
        "outcomes": [
            ("仕事と両立しながらAI経営を習得",
             "夜間オンライン形式で、本業に影響を与えずにAI経営スキルを5週間で段階的に習得できます。"),
            ("毎週の宿題で着実にシステム構築",
             "各回の宿題で自社のAIシステムを少しずつ構築。5週間後には実稼働するシステムが完成しています。"),
            ("同期受講者とのネットワーク形成",
             "同じ志を持つ一人会社経営者とのコミュニティに参加。情報交換や協業の機会が生まれます。"),
        ],
        "faq": [
            ("欠席した回はどうなりますか？",
             "全回録画を提供します。欠席回は録画で学習し、次回までに宿題を提出いただければ問題ありません。"),
            ("途中からの参加はできますか？",
             "カリキュラムは積み上げ式のため、第1回からの参加をお願いしています。"),
            ("オンラインのみですか？",
             "はい、全5回Zoom開催です。日本国内・海外どこからでも受講可能です。"),
            ("受講後のフォローアップは？",
             "修了後3ヶ月間のメールサポートと、受講者限定コミュニティへの永続的なアクセス権を提供します。"),
        ],
    },
}

# ⛔ 助成金の表示を各講座に手打ちしないこと（2026-08-15）。判定も金額も
#    booking.subsidy_for() の1か所で作る。制度が変わった日に、直し忘れた
#    ページだけが古い金額を出し続け、法人はその額で申請して落ちる。
# ⛔ SP-A を「代表者向けの講座だから対象外」と決めつけないこと。対象を決める
#    のは講座名ではなく、受講者の立場・誰が払うか・研修時間の3つ。法人が
#    従業員を研修として派遣すれば対象になる（社長ご指摘で訂正）。
import booking as _booking  # noqa: E402

_booking.apply_subsidy_tags(COURSES.values())
_booking.apply_delivery(COURSES.values())
_booking.apply_prices(COURSES.values())
_booking.apply_exam(COURSES.values())



# ━━ 部門別編（シリーズ）━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 上の SP-A/B/C は「総論」（全体像）。ここは部門ごとに深掘りする各論。
# 2026-11-24 社長ご指示で概要と先行申込を公開。
# 受講料（2026-11-24 社長ご指示「値段を決めろ」で決定・税込・1名あたり）
#   1編 49,800円＝総論の入門1日（SP-A）・GA と同じ「1日6時間」の値段に揃えた。
#   まとめ申込は割り引く：3編 128,000円（実践マスター全3回 SP-B と同額）、
#   4編 168,000円（1編あたり42,000円）。1編ずつより得にして、編を重ねる理由を作る。
# 開催日は決め打ちしない＝申込者の第1〜第3希望日を聞いて、こちらが調整する
#   （社長ご指示）。⛔ 予約カレンダー（booking.open_days）には載せていない。
#   載せるなら booking.COURSES に講座として登録し、価格もそこから引くこと。
SERIES_PRICE = 49800
SERIES_BUNDLE = {3: 128000, 4: 168000}
SERIES_DURATION = "1日（6時間・10:00〜17:00）"
SERIES_FORMAT = _booking.delivery_label()  # ⛔ 手打ちしない（2026-12-06 掲載の食い違いを直した）
# ⛔ 対外ページなので、機種名・モデル名・ソフト名・費用・社内の作り・
#    社内の成績・取引先名を書かないこと（手の内を見せない）。
SERIES = [
    {
        "id": "backoffice",
        "label": "バックオフィス編",
        "status": "申込受付中",
        "lead": "AI事務局を1人、自分の会社に置く",
        "summary": "メール・チャット・日程・経理・申込受付。一人会社でいちばん時間を取られる事務を、"
                   "AI社員に任せる仕組みを作ります。任せきりにして事故を起こさないための"
                   "「確かめてから外に出す」作り方まで扱います。",
        "points": [
            ("連絡の一元化", "メールやチャットを一か所で読み、返信の下書きまでAIが用意。社長は確かめて「送る」と言うだけにします。"),
            ("日程調整と予定登録", "予定表と照らして候補日を出し、決まったら予定と移動まで登録します。"),
            ("返事待ちの追跡", "返事を求めた連絡を覚えておき、期限が近づいたら催促します。"),
            ("経理・請求・申込受付", "記帳、請求、講座やサービスの申込受付と確認連絡を自動化します。"),
            ("事故を防ぐ関所", "空いていない日を「空き」と送らない、承認前に外へ出さない。AIの失敗を前提にした止め方を学びます。"),
        ],
        "takeaway": "受講した日のうちに、あなたの会社でAI事務局が連絡を1件受け、返信案を作るところまで動かすことを目指します。",
    },
    {
        "id": "outreach",
        "label": "発信編",
        "status": "申込受付中",
        "lead": "SNS・記事・動画の発信を、毎日続く仕組みにする",
        "summary": "発信が続かないのは、時間ではなく仕組みの問題です。方針と型を決め、"
                   "AI社員が下書きし、出してはいけないものを公開前に止める流れを作ります。",
        "points": [
            ("発信の方針と型", "誰に何を届けるかを決め、AIが同じ調子で書けるよう型にします。"),
            ("下書きと予約公開", "SNS・記事・動画の台本をAIが用意し、決めた時刻に公開します。"),
            ("出してはいけないものを止める", "社内の数字、取引先の名前、手の内。公開前に機械で止める関所を作ります。"),
            ("資料・スライドづくり", "講演資料や提案資料の下書きもAIに任せます。"),
            ("反応の振り返り", "どの発信が届いたかを見て、次の型を直します。"),
        ],
        "takeaway": "自社の発信方針と、AIが下書きして公開前に止めるまでの流れを持ち帰れます。",
    },
    {
        "id": "dev",
        "label": "開発編",
        "status": "申込受付中",
        "lead": "自社の業務アプリを、AIへの指示で作る",
        "summary": "コードを書かずに、AIへの指示だけで自社専用の業務アプリを作ります。"
                   "作ったものが壊れていないかを確かめ、公開して直し続けるところまで扱います。",
        "points": [
            ("困りごとを仕様にする", "自社の業務の困りごとを、AIに伝わる言葉に整理します。"),
            ("AIへの指示でアプリを作る", "申込フォーム、予約、一覧画面など、よく使う形を実際に作ります。"),
            ("壊れていないか確かめる", "直したら試験を流し、利用者として画面を通しで操作して確かめます。"),
            ("公開と保守", "作ったアプリを公開し、記録を残しながら直し続ける方法を学びます。"),
        ],
        "takeaway": "あなたの業務に合わせたアプリを1本、自分の手で作って持ち帰れます。",
    },
    {
        "id": "sales",
        "label": "営業編",
        "status": "申込受付中",
        "lead": "問い合わせから商談、提案、追客まで",
        "summary": "見込み客の整理、問い合わせへの初動、商談前の資料と進行メモ、提案書の下書き、"
                   "その後の追いかけまで。営業の手間をAI社員に任せる仕組みを作ります。",
        "points": [
            ("見込み客の整理", "名刺や問い合わせを一か所にまとめ、次に何をするかをAIが示します。"),
            ("問い合わせへの初動", "届いた問い合わせに、すぐ返す下書きを用意します。"),
            ("商談の準備", "予定に商談が入れば、資料と進行メモを先に用意します。"),
            ("提案と追客", "提案書の下書きと、返事が来ないときの催促を任せます。"),
        ],
        "takeaway": "自社の営業の流れに合わせて、問い合わせへの初動と商談準備をAIに任せる仕組みを持ち帰れます。",
    },
]

# ━━ AI秘書講座（単独講座）━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 2026-12-09 社長ご指示「AI秘書だけを扱う講座を開発して。」で新設。
# 総論（SP-A/B/C）では「AI秘書・経理の構築」が1コマずつしか無かった。
# 部門別編のバックオフィス編（会社の事務）とは扱う相手が違う＝こちらは
# 「社長ひとりの時間と注意を守る」秘書（予定・メール・返事待ち・相談・声）。
# 受講料（税込・1名あたり）: 49,800円＝総論の入門1日（SP-A）・部門別編1編と
#   同じ「6時間」の値段に揃えた。1日版と夜間版（全2回×3時間）は同額。
# 定員 8名＝講師1人で全員の手元（指示書・声の操作）を見て回れる上限。
# 開催日は決め打ちしない＝申込者の第1〜第3希望日を聞く（部門別編と同じ運用）。
# ⛔ 対外ページなので、機種名・モデル名・ソフト名・費用・社内の作り・
#    社内の成績・取引先名・講師の氏名と経歴を書かないこと。
SECRETARY_PRICE = 49800
SECRETARY_CAPACITY = 8
SECRETARY_FORMAT = _booking.delivery_label()  # ⛔ 手打ちしない
SECRETARY_PLANS = [
    {"id": "day", "label": "1日版", "time": "1日 6時間（10:00〜17:00・昼休憩1時間）",
     "note": "朝から夜までの1日を、1日でまとめて体験します。"},
    {"id": "night", "label": "夜間版", "time": "全2回 各3時間（19:00〜22:00・2週続けて同じ曜日）",
     "note": "第1夜で朝〜昼、第2夜で午後〜夜。各回の翌朝に、自分の秘書から知らせが届きます。"},
]
# 物語＝講座の6時間で、ある一人社長の1日（朝6:30〜夜21:00）を早回しで再生する。
# 題材は架空の一人設計事務所の本業の仕事（施主との打合せ・確認申請の期限・
# 工務店の見積）。⛔ 受講者の本物の予定・メールを演習の材料にしない。
SECRETARY_DAY = [
    {"time": "6:30", "title": "朝の知らせ",
     "body": "今日の予定、出発の時刻、返事待ち、期限が近い件。秘書が先に読んで、社長が起きたときには1通にまとまっている状態を作ります。",
     "work": "架空の社長の1週間分の予定表から、秘書に「朝の知らせ」を書かせる指示を作る"},
    {"time": "8:10", "title": "移動中に、声で「相談は？」",
     "body": "秘書の第一声は答えではなく「いまどちらで、なにをされていますか？」。運転中か、机の前か、打合せの5分前かで、出してよい件が変わるからです。",
     "work": "居場所と手元の状況ごとに、出す件・出さない件を決める規則を書き、スマホに声で話しかけて確かめる"},
    {"time": "10:00", "title": "メールの山を、秘書が仕分ける",
     "body": "返信が要るもの・要らないもの・社長が決めるべきもの・お金の件。秘書が返信案まで用意し、社長は読んで直して「送る」と言うだけにします。",
     "work": "架空の受信箱30通を仕分けさせ、返信案の中の「メールに書いていないこと」を〔要確認〕で残させる"},
    {"time": "13:00", "title": "日程の返事が来たら、その場で全部",
     "body": "返事が来た瞬間に、確定の連絡・会議の入口・全員への案内・予定表への登録・移動時間までを一続きで済ませます。",
     "work": "候補日への返信メールから、確定連絡と予定登録までを一度の指示で作らせる"},
    {"time": "15:00", "title": "返事が来ない件を、忘れない",
     "body": "こちらから返事を求めた連絡を秘書が覚え、期限が近づいたら催促の案を出します。仕事は一覧に1行ずつ、状態は選択肢で持たせます。",
     "work": "返事待ちの一覧を作らせ、催促する順番と文面を出させる"},
    {"time": "18:00", "title": "事故の再現劇",
     "body": "空いていない日を「空き」と返す。添付を付け忘れて送る。推測を事実のように書く。人の名前の漢字を当て推量で書く。実際に起きた事故を架空の会社で再現し、送る前に止める「関所」を受講者が書きます。",
     "work": "5つの事故を、自分の書いた関所で止められるかを試す"},
    {"time": "21:00", "title": "夜の締めと、明日の段取り",
     "body": "今日片付いたこと・残ったこと・明日いちばん早い予定の3時間前の時刻。夜のうちに明日の朝の知らせを予約して、1日を閉じます。",
     "work": "自分の秘書に、翌朝6:30の「朝の知らせ」を予約する"},
]
# 仕掛け（受講者が誰かに話したくなる場面）
SECRETARY_HOOKS = [
    ("6時間で、社長の1日を早回し",
     "講座の画面の時計が、朝6:30から夜21:00まで進みます。いま何時の仕事をしているかが常に分かるので、秘書の役割が「機能の一覧」ではなく「1日の流れ」で身につきます。"),
    ("秘書の採用面接",
     "最後に、受講者が書いた「秘書の職務記述書」を秘書に読ませ、講師が声で抜き打ちの5問を出します。全部に正しく返せたら採用。返せなかった問いは、その場で書き足します。"),
    ("翌朝6:30の答え合わせ",
     "講座の終わりに予約した「朝の知らせ」が、翌朝、受講者のスマホに本当に届きます。講座の成果を確かめるのは、教室ではなく次の日の朝です。"),
    ("事故の再現劇",
     "AI秘書は必ず間違えます。実際に起きた事故を再現し、受講者自身の関所で止めます。任せても事故を起こさない作り方が、この講座の芯です。"),
]
SECRETARY_TAKEAWAYS = [
    ("秘書の職務記述書", "あなたの秘書が守る決まりを1枚に。生成AIに読ませれば、その日から同じ働き方をします。"),
    ("朝の知らせ・夜の締めの予約", "講座の日の夜に予約し、翌朝から届きます。"),
    ("送る前の関所 10項目", "日付・宛先・添付・推測・名前。外に出す前に秘書が自分で確かめる表です。"),
    ("返信の型と〔要確認〕の書き方", "メールに書いていないことを、秘書が埋めずに残す書き方です。"),
    ("声で頼む言い方カード", "移動中に使う頼み方を1枚に。スマホの待ち受けに置けます。"),
]
SECRETARY_FAQ = [
    ("AI秘書は、人の秘書の代わりになりますか？",
     "予定・メール・返事待ち・相談事項の整理は任せられます。電話番や来客の応対は扱いません。決めるのは社長、段取りと下書きは秘書、という分け方を作ります。"),
    ("どの生成AIを使いますか？",
     "お手持ちの生成AIで受講できます。予約や音声の機能を使うため、有料版をおすすめします（無料版の方は、一部の演習を講師の画面でご覧いただきます）。予定表とメールも、お使いのものをそのまま使います。"),
    ("会社のメールや予定をAIに渡すのが心配です。",
     "演習の材料はすべて架空の会社のものを当方で用意します。ご自身の会社で使うときに「渡さない情報」「外に出す前に止める所」をどう決めるかも、講座の中で扱います。"),
    ("部門別編のバックオフィス編とは何が違いますか？",
     "バックオフィス編は会社の事務（経理・請求・申込受付など）をAIに任せる講座です。AI秘書講座は、社長ひとりの時間と注意を守る秘書（予定・メール・返事待ち・相談・声での指示）に絞っています。"),
    ("プログラミングの経験は要りますか？",
     "要りません。秘書への指示はすべて日本語で書きます。"),
    ("開催日はどう決まりますか？",
     "お申し込み時に第1〜第3希望日を伺い、2営業日以内に開催日をご連絡します。日程が確定してから請求書をお送りします。"),
    ("夜間版で1回休んだらどうなりますか？",
     "録画をお送りします。次の回までに演習の材料を見ておいていただければ、続けて受講できます。"),
    ("法人研修として実施できますか？",
     "はい。申込フォームで「法人研修として」を選び、人数をご記入ください。お支払いは請求書（銀行振込）です。"),
]


def booking_summary(code, logger=None):
    """そのコースの「いちばん近い開催日」と「選べる日数」を返す。

    ⛔ 中身をここに持たないこと。出どころは booking.open_slots() の1か所で、
       バイブコーディングの講座ページも同じ判断を使う（2026-08-17 まで
       この判断は一人会社の3講座にしか無く、残る23講座は日程が公開されても
       紹介ページから予約に行けなかった）。
    """
    import booking
    return booking.open_slots(code, logger)


def register_solo_ceo_routes(app):

    @app.route("/solo-ceo")
    def solo_ceo():
        # コースごとの開催状況。カードとヒーローの導線をこれで出し入れする
        slots = {cid: booking_summary(c["code"], app.logger)
                 for cid, c in COURSES.items()}
        return render_template("solo_ceo.html", courses=COURSES, slots=slots,
                              open_total=sum(s["件数"] for s in slots.values()))

    @app.route("/solo-ceo/series")
    def solo_ceo_series():
        return render_template(
            "solo_ceo_series.html", series=SERIES,
            price=SERIES_PRICE, bundle=SERIES_BUNDLE,
            duration=SERIES_DURATION, fmt=SERIES_FORMAT)

    @app.route("/solo-ceo/ai-secretary")
    def solo_ceo_secretary():
        return render_template(
            "solo_ceo_secretary.html",
            price=SECRETARY_PRICE, capacity=SECRETARY_CAPACITY, fmt=SECRETARY_FORMAT,
            plans=SECRETARY_PLANS, day=SECRETARY_DAY, hooks=SECRETARY_HOOKS,
            takeaways=SECRETARY_TAKEAWAYS, faq=SECRETARY_FAQ)

    @app.route("/solo-ceo/course-<course_id>")
    def solo_ceo_course(course_id):
        course = COURSES.get(course_id)
        if not course:
            return "コースが見つかりません", 404
        # 予約できる日が0なら予約ボタンを出さない（押した先が行き止まりになる）
        slot = booking_summary(course["code"], app.logger)
        return render_template("solo_ceo_course.html", c=course, courses=COURSES,
                               slot=slot, open_days_count=slot["件数"])

    @app.route("/admin/inquiries")
    def admin_inquiries():
        """保存済みの申込を取り出す。メールが送れないときの受け取り口。

        メール送信は外部サービスの日次上限で落ちることがある。そのとき申込は
        保存されているが誰も気づけないため、取り出す口をここに用意する。
        合言葉（環境変数 INQUIRY_ADMIN_TOKEN）が未設定なら機能ごと閉じる＝
        設定し忘れで中身が誰でも見える状態にはしない。
        """
        import hmac
        from inquiry_store import read_inquiries

        # 値の前後の空白とBOMを落としてから比べる。
        # 環境変数の設定経路によっては先頭にBOM(EF BB BF)が入り、
        # 画面で見えないまま一致しなくなる（2026-08-04に実際に発生）。
        # さらに hmac.compare_digest は str だと非ASCIIで例外を投げるため、
        # bytes に変換して比べる（合言葉の違いを500エラーで返さない）。
        def _clean(s):
            # ⛔ 両端を剥ぐこと。末尾のBOMでも照合だけが静かに落ちる
            return (s or "").strip("﻿ \t\r\n")

        expected = _clean(os.environ.get("INQUIRY_ADMIN_TOKEN", ""))
        if not expected:
            return {"error": "disabled",
                    "message": "INQUIRY_ADMIN_TOKEN が未設定のため無効です。"}, 503

        given = _clean(request.args.get("token")
                       or request.headers.get("X-Admin-Token"))
        if not hmac.compare_digest(given.encode("utf-8"), expected.encode("utf-8")):
            return {"error": "forbidden"}, 403

        # ?kind=spam で、遮断したぶんの中身を見る。
        # ⛔ 件数だけでは「本物を落としていないか」が分からない。
        #    誤判定は売上の損失なので、中身を読めるようにしておく。
        if request.args.get('kind') == 'spam':
            import json as _json
            import os as _os
            d = _os.environ.get('INQUIRY_LOG_DIR') or _os.path.join(
                _os.path.dirname(_os.path.abspath(__file__)), 'data')
            path = _os.path.join(d, 'spam.log')
            rows = []
            if _os.path.exists(path):
                for line in open(path, encoding='utf-8'):
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        rows.append(_json.loads(line))
                    except Exception:
                        rows.append({'_unparsed': line})
            rows.reverse()
            # 判定理由ごとの内訳も返す（どの防御が効いているかが分かる）
            by_reason = {}
            for r in rows:
                by_reason[r.get('reason', '?')] = by_reason.get(r.get('reason', '?'), 0) + 1
            return {"count": len(rows), "by_reason": by_reason, "blocked": rows[:200]}

        rows = read_inquiries()
        return {"count": len(rows), "inquiries": rows}

    @app.route("/api/solo-inquiry", methods=["POST"])
    def solo_inquiry():
        try:
            data = request.get_json(force=True)
        except Exception:
            return {"error": "invalid JSON"}, 400

        name = (data.get("name") or "").strip()
        email = (data.get("email") or "").strip()
        course = (data.get("course") or "").strip()
        company = (data.get("company") or "").strip()
        message = (data.get("message") or "").strip()

        # スパム判定。⛔ 弾いたことをボットに教えない（成功と同じ形で返す）。
        #    保存もしない＝台帳がスパムで埋まらない。
        import antispam
        spam = antispam.check(request, data)
        if spam:
            app.logger.info('[solo-inquiry] スパムとして遮断: %s', spam)
            return {"ok": True, "mail_sent": "deferred"}

        if not name or not email:
            return {"error": "name and email are required"}, 400

        # 1) まず保存する。メールより先。
        #    メール送信が唯一の記録手段だと、鍵が無い・送信に失敗しただけで
        #    申込が痕跡ごと消え、何件失ったのかも数えられない（2026-07-30に実際に発生）。
        try:
            saved = save_inquiry("solo-ceo", {
                "name": name,
                "email": email,
                "course": course,
                "company": company,
                "message": message,
            })
        except Exception:
            app.logger.exception("[solo-inquiry] 保存に失敗＝受付を成立させない")
            return {
                "error": "save_failed",
                "message": "受付処理に失敗しました。お手数ですが info@jgaia.org まで直接ご連絡ください。",
            }, 500

        # 2) そのうえでメールを送る。送れなくても受付自体は成立している（保存済み）。
        #    ただし「確認メールを送った」とは言わない。
        #    送信は自前のSMTP（さくら）が既定。外部APIの無料枠に依存しない。
        body_lines = [
            f"氏名: {name}",
            f"メール: {email}",
            f"会社名・屋号: {company}" if company else None,
            f"関心コース: {course}" if course else None,
            f"ご質問・ご相談:\n{message}" if message else None,
        ]
        body_text = "\n".join(line for line in body_lines if line)
        notify_subject = f"【JGAIA AI経営講座】お問い合わせ: {name}様"
        reply_subject = "【JGAIA】一人会社AI経営講座 お問い合わせありがとうございます"
        reply_body = (
            f"{name} 様\n\n"
            "一般社団法人日本生成AI協会（JGAIA）の一人会社AI経営講座に"
            "ご関心をお寄せいただきありがとうございます。\n\n"
            "担当者より2営業日以内にご連絡いたします。\n\n"
            "---\n"
            "一般社団法人日本生成AI協会（JGAIA）\n"
            "〒104-0061 東京都中央区銀座1-22-11 銀座大竹ビジデンス2階\n"
            "info@jgaia.org\n"
            "https://www.jgaia.org/\n"
        )

        # ⛔ ここからSMTPで送ろうとしないこと。Railwayは外向きSMTPを遮断しており
        #    （2026-08-06実測: さくら587/465ともTimeout）、必ず失敗するうえに
        #    その30秒ぶん利用者のフォーム送信が固まる。
        #    サイトから送れるのはHTTPのAPI（Resend）だけ。
        #    送れなかったぶんは SoloOS（自宅PC）がさくら経由で拾って送る＝予備。
        api_key = os.environ.get("RESEND_API_KEY", "") or RESEND_API_KEY
        if not api_key:
            app.logger.error(
                "[solo-inquiry] 送信手段が未設定です（SMTP・外部APIとも）。"
                "申込は保存済みですが通知メールは送れていません: %s <%s>", name, email)
            LAST_MAIL_ERROR["at"] = _now_jst()
            LAST_MAIL_ERROR["kind"] = "NoMailer"
            return {"ok": True, "mail_sent": False}

        try:
            import resend
            resend.api_key = api_key
            from mail_targets import notify_payload
            resend.Emails.send(notify_payload(
                notify_subject, reply_to=email, text=body_text))
            resend.Emails.send({"from": FROM_EMAIL, "to": [email],
                                "subject": reply_subject, "text": reply_body})
        except Exception as e:
            # 握り潰さない。保存は済んでいるので、予備の経路が拾って送る。
            app.logger.exception(
                "[solo-inquiry] メール送信に失敗。申込は保存済み: %s <%s>", name, email)
            LAST_MAIL_ERROR["at"] = _now_jst()
            LAST_MAIL_ERROR["kind"] = type(e).__name__
            return {"ok": True, "mail_sent": False}

        # 送れた印を残す。⛔これが無いと予備の経路が同じ人に二重に送る。
        try:
            mark_mailed(inquiry_key(saved))
        except Exception:
            app.logger.exception("[solo-inquiry] 送信済みの印を残せませんでした")

        LAST_MAIL_ERROR["at"] = None
        LAST_MAIL_ERROR["kind"] = None
        return {"ok": True, "mail_sent": True}
