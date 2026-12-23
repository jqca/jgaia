"""英語版：業種特化型バイブコーディング講座（/en/vibe-coding/<業種>）。

日本語の表 vibe_coding_industry.INDUSTRIES を copy.deepcopy し、表示用の文だけ英語で上書きする。
価格・コード・色・助成の判定は日本語の表と booking から引き継ぐ（二重に持たない）。
⛔ フォームで送る値（コースの選択肢の value・人数の value・industry）は日本語版と同じにする
   （受付・社内通知・保存が日本語の値を前提にしているため）。表示だけ英語。
⛔ このモジュールは vibe_coding_industry の view の中から import する（循環 import を避ける）。
"""
import copy
import re

# ─────────────────────────────────────────────────────────────
#  共通の文
# ─────────────────────────────────────────────────────────────
FORMAT_EN = "Online (on-site sessions also available; expenses billed separately)"
PRICE_UNIT_EN = "/person"
PRICE_SUFFIX_EN = " (tax incl.)"
ORDER_NOTE_EN = ("Each session is an independent training. You can apply one training at a time "
                 "(more can be added later). Grant applications and certificates of attendance "
                 "are also issued per training.")
SUBSIDY_DISCLAIMER_SHORT_EN = (
    "* Receipt of the subsidy is not guaranteed (it may be unavailable due to screening, "
    "budget limits, or changes to the program).")
SUBSIDY_NAME_EN = "Tokyo Shigoto Foundation DX Reskilling Subsidy"
SUBSIDY_NAME_JA = "東京しごと財団 DXリスキリング助成金"
EXAM_NAMES_EN = {
    "generalist": "Generative AI Generalist Exam",
    "engineer": "Generative AI Engineer Certification",
}
JAPANESE_NOTE_EN = "Courses and exams are conducted in Japanese."
MONTHS_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
             "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

SUB_EN = {
    "A": "Half-day intensive course (4 hours)",
    "B": "3-session master course",
    "C": "5-session expert course",
}
DURATION_EN = {
    "A": "4 hours (13:00–17:00)",
    "B": "3 sessions (Wednesdays, 10:00–17:00)",
    "C": "5 sessions (Wednesdays, 10:00–17:00)",
}
OPTION_LEN_EN = {"A": "half day", "B": "3 sessions", "C": "5 sessions"}

F_BASICS = "Vibe coding basics and AI tool operation"
F_PROMPTS = "Bonus: 8 generative AI prompts"
F_CERT = "JGAIA-certified certificate of completion issued"
F_CERT_EXPERT = "JGAIA-certified expert certificate of completion issued"
F_TOOLS = "Full mastery of the major AI coding tools"
F_DEPLOY = "Production deployment and operations/maintenance setup"

# 受講人数の選択肢：value（日本語・送る値）→ 表示
COUNT_OPTIONS = [
    ("1名", "1 person"),
    ("2〜4名", "2–4 people"),
    ("5〜9名（法人割引あり）", "5–9 people (corporate discount available)"),
    ("10名以上（出張研修）", "10+ people (on-site training)"),
]
# 日本語版の HTML では value に「&#12316;」（〜）を使っているので、送る値はそれに合わせる
COUNT_VALUE_HTML = {
    "1名": "1名",
    "2〜4名": "2&#12316;4名",
    "5〜9名（法人割引あり）": "5&#12316;9名（法人割引あり）",
    "10名以上（出張研修）": "10名以上（出張研修）",
}

STATS_LABELS_EN = [
    "Tuition (per person, tax incl.)",
    "3-level course structure",
    "Example apps you can build",
    "Cutting-edge curriculum",
]

FAQ_CERT = {
    "q": "What kind of qualification is the JGAIA-certified certificate of completion?",
    "a": ("It is a certificate of completion issued by the Japan Generative AI Association (JGAIA). "
          "You can use it as private-sector certification of your generative AI app development skills."),
}
FAQ_CORP = {
    "q": "Can multiple people from one company take the course?",
    "a": ("Yes, we accept multiple participants from companies as well as on-site training. "
          "Group discounts are available for 5 or more people."),
}

# ─────────────────────────────────────────────────────────────
#  業界別の英語の文（キーは日本語の表と同じ）
# ─────────────────────────────────────────────────────────────
TEXT = {
    "manufacturing": {
        "name": "Manufacturing",
        "badge": "Manufacturing Specialization | JGAIA Certified",
        "title_html": "Transform production management, quality inspection and equipment maintenance<br><em>with generative AI.</em>",
        "hero_subtitle": "Transform production management, quality inspection and equipment maintenance with AI",
        "lead": ("Learn to build your own apps that solve real manufacturing challenges, such as visual inspection, "
                 "demand forecasting and production scheduling powered by generative AI. A hands-on curriculum "
                 "for people in charge of DX at factories and production sites."),
        "courses": [
            {"name": "Manufacturing AI Introduction",
             "concept": "Basics of AI visual inspection, demand forecasting and production scheduling",
             "target": "Executives, managers and DX leads in manufacturing",
             "features": [F_BASICS,
                          "Try out and customize an AI visual inspection app",
                          "Demo implementation of a demand forecasting dashboard",
                          F_PROMPTS, F_CERT,
                          "Includes a Manufacturing × Generative AI roadmap document"]},
            {"name": "Manufacturing AI Master",
             "concept": "Implementing predictive equipment maintenance, SPC quality control and process optimization",
             "target": "DX leads and engineers in manufacturing",
             "features": [F_TOOLS,
                          "Develop a predictive equipment maintenance AI app",
                          "Build an automated SPC quality control dashboard",
                          "Implement a process optimization engine",
                          F_PROMPTS, F_CERT]},
            {"name": "Manufacturing AI Architect",
             "concept": "Digital twins, IoT sensor integration and building an AI production management system",
             "target": "Manufacturing system integrators, startups and in-house DX teams",
             "features": ["Hands-on digital twin design and build",
                          "IoT sensor data × generative AI integration",
                          "AI production management system design and architecture",
                          F_DEPLOY, F_PROMPTS, F_CERT_EXPERT]},
        ],
        "challenges": [
            {"title": "Inspection that depends on individuals",
             "desc": "Reliance on visual checks by skilled inspectors. AI visual inspection delivers consistent quality 24 hours a day."},
            {"title": "Inaccurate demand forecasts",
             "desc": "Inventory planning based on intuition and experience. Build high-accuracy demand forecasting models from past data with generative AI."},
            {"title": "Sudden equipment failures",
             "desc": "Losses from unplanned downtime. Sensor data × AI predicts failures in advance for preventive maintenance."},
            {"title": "Inefficient production planning",
             "desc": "Manual scheduling. AI takes constraints into account and automatically drafts the optimal production plan."},
        ],
        "use_cases": [
            {"name": "Visual Inspection AI", "desc": "An AI inspection app that instantly detects defects from a single image"},
            {"name": "Demand Forecasting Dashboard", "desc": "Real-time visualization of demand changes by SKU and region"},
            {"name": "Equipment Failure Prediction System", "desc": "AI detects signs of failure in advance from sensor data"},
            {"name": "Production Plan Optimization", "desc": "AI calculates the optimal process sequence while considering constraints"},
        ],
        "prompts": [
            "AI visual inspection app build prompt",
            "Demand forecasting dashboard generation prompt",
            "Predictive equipment maintenance system build prompt",
            "Production scheduling optimization prompt",
            "SPC quality control automation prompt",
            "Inventory optimization AI dashboard prompt",
            "IoT sensor data analysis prompt",
            "Digital twin design prompt",
        ],
        "faqs": [
            {"q": "Can I take the course without programming experience?",
             "a": ("Yes. The GM-A course is designed for people with no programming experience. We carefully explain how "
                   "vibe coding works, where code is generated simply by giving instructions to AI in Japanese.")},
            {"q": "What equipment do I need for the course?",
             "a": ("Please bring a PC (Windows/Mac) that can connect to the internet. All required software runs in the "
                   "browser, so no installation is needed.")},
            {"q": "Can people from industries other than manufacturing take part?",
             "a": ("This course has a curriculum specialized for manufacturing. For people in other industries, we also "
                   "offer courses for healthcare, finance, logistics and construction.")},
            {"q": "Can multiple people from one company take the course?",
             "a": ("Yes, we accept multiple participants from companies as well as on-site training. For 5 or more people, "
                   "please contact us through the inquiry form. Group discounts are also available.")},
            {"q": "What kind of qualification is the JGAIA-certified certificate of completion?",
             "a": ("It is a certificate of completion issued by the Japan Generative AI Association (JGAIA). You can use it "
                   "as private-sector certification of your generative AI app development skills, for example on your "
                   "business card or LinkedIn.")},
        ],
        "course_option_extra": ["On-site training (5+ people)", "I'd like to hear more first"],
    },

    "healthcare": {
        "name": "Medical & Healthcare",
        "badge": "Healthcare Specialization | JGAIA Certified",
        "title_html": "Drive efficiency in medical settings<br><em>with generative AI.</em>",
        "hero_subtitle": "Drive operational efficiency and AI use in medical settings",
        "lead": ("Learn to build your own apps that solve challenges in medical settings, such as support for writing "
                 "medical documents, automatic generation of patient explanation materials and clinical data analysis "
                 "powered by generative AI. A hands-on curriculum for people in charge of DX at medical institutions "
                 "and pharmaceutical companies."),
        "courses": [
            {"name": "Medical AI Introduction",
             "concept": "Support for writing medical documents, automatic generation of patient explanation materials, clinical data analysis",
             "target": "Managers and DX leads at medical institutions",
             "features": [F_BASICS,
                          "Try out and customize a medical document AI",
                          "Demo of automatic patient explanation material generation",
                          F_PROMPTS, F_CERT,
                          "Includes a Healthcare × Generative AI roadmap document"]},
            {"name": "Healthcare AI Master",
             "concept": "Electronic medical record integration, basics of medical imaging AI, optimizing patient communication",
             "target": "IT departments of medical institutions and health information technologists",
             "features": [F_TOOLS,
                          "Develop an AI app integrated with electronic medical records",
                          "Basics of medical imaging AI and building diagnostic support tools",
                          "Implement AI for optimizing patient communication",
                          F_PROMPTS, F_CERT]},
            {"name": "Healthcare AI Architect",
             "concept": "Hospital DX system design, remote patient monitoring, pharmaceutical management AI",
             "target": "Healthcare DX departments, health tech companies and healthcare system integrators",
             "features": ["Hospital DX system design and architecture",
                          "Build remote patient monitoring AI",
                          "Implement pharmaceutical management AI and inventory optimization",
                          F_DEPLOY, F_PROMPTS, F_CERT_EXPERT]},
        ],
        "challenges": [
            {"title": "Burden of document writing",
             "desc": "Medical certificates, referral letters and summaries take enormous time. Generative AI greatly streamlines document writing."},
            {"title": "Patient explanations that depend on individuals",
             "desc": "The quality of explanations varies by doctor. AI automatically generates easy-to-understand explanation materials for patients."},
            {"title": "Inefficient appointment management",
             "desc": "Cancellations and waiting times. AI automatically proposes the optimal appointment schedule."},
            {"title": "Complex pharmaceutical management",
             "desc": "Manual management of stock, expiry dates and orders. AI optimizes pharmaceutical inventory and reduces waste."},
        ],
        "use_cases": [
            {"name": "Automatic Medical Documents", "desc": "AI drafts medical certificates, referral letters and discharge summaries"},
            {"name": "AI Materials for Patient Explanations", "desc": "Automatically creates explanation materials that illustrate symptoms and treatments clearly"},
            {"name": "Appointment Optimization", "desc": "AI analyzes patient flow and consultation times and proposes the optimal schedule"},
            {"name": "Health Data Dashboard", "desc": "Real-time visualization and trend analysis of vital signs and test results"},
        ],
        "prompts": [
            "Automatic medical document AI prompt",
            "Patient explanation material generation prompt",
            "Appointment optimization prompt",
            "Health data dashboard build prompt",
            "Electronic medical record integration AI prompt",
            "Basic medical imaging AI analysis prompt",
            "Pharmaceutical inventory management AI optimization prompt",
            "Remote patient monitoring build prompt",
        ],
        "faqs": [
            {"q": "Can I take the course without programming experience?",
             "a": ("Yes. The GH-A course is designed for people with no programming experience. We start carefully with "
                   "the experience of building an app simply by giving instructions to AI in Japanese.")},
            {"q": "Is medical data kept secure?",
             "a": ("The course uses sample data, not actual patient data. For on-site corporate training, we can also "
                   "help set up an environment that complies with your institution's security policy.")},
            {"q": "Can people from outside medical institutions take part?",
             "a": ("People from pharmaceutical companies, medical device manufacturers and health tech startups are also "
                   "welcome. We also offer courses for other industries.")},
            FAQ_CORP,
            FAQ_CERT,
        ],
        "course_option_extra": ["On-site training for companies and medical institutions (5+ people)",
                                "I'd like to hear more first"],
    },

    "finance": {
        "name": "Finance",
        "badge": "Finance Specialization | JGAIA Certified",
        "title_html": "Advance risk management and report automation<br><em>with generative AI.</em>",
        "hero_subtitle": "Advance risk management, report automation and customer service with AI",
        "lead": ("Learn to build your own apps that solve challenges in the financial industry, such as automatic market "
                 "report generation, customer service chatbots and compliance checks powered by generative AI. A hands-on "
                 "curriculum for people in charge of DX at securities firms, banks and insurers."),
        "courses": [
            {"name": "Finance AI Introduction",
             "concept": "Automatic market report generation, customer service chatbots, compliance checks",
             "target": "DX leads and corporate planning staff at financial institutions",
             "features": [F_BASICS,
                          "Try out an automatic market report generation app",
                          "Demo implementation of a compliance check AI",
                          F_PROMPTS, F_CERT,
                          "Includes a Finance × Generative AI roadmap document"]},
            {"name": "Finance AI Master",
             "concept": "Risk analysis dashboards, fraud detection, automated screening",
             "target": "Systems departments of securities firms, banks and insurers",
             "features": [F_TOOLS,
                          "Develop a risk analysis dashboard",
                          "Build and implement a fraud detection AI model",
                          "Build an automated screening workflow",
                          F_PROMPTS, F_CERT]},
            {"name": "Finance AI Architect",
             "concept": "ALM optimization, credit scoring, regulatory compliance AI",
             "target": "Fintech companies, asset managers and financial system integrators",
             "features": ["ALM optimization system design",
                          "Build a credit scoring AI model",
                          "Implement a regulatory compliance AI check system",
                          F_DEPLOY, F_PROMPTS, F_CERT_EXPERT]},
        ],
        "challenges": [
            {"title": "Burden of report writing",
             "desc": "Daily and weekly market reports take a great deal of work. Generate them automatically with generative AI and focus on analysis."},
            {"title": "Compliance",
             "desc": "Keeping up with regulatory changes is difficult. AI analyzes regulatory documents and automatically checks compliance status."},
            {"title": "Detecting fraudulent transactions",
             "desc": "Finding anomalies in huge volumes of transactions. Real-time AI monitoring spots fraud immediately."},
            {"title": "Quality of customer service",
             "desc": "Standardizing inquiry handling is a challenge. AI chatbots deliver consistent service quality 24 hours a day."},
        ],
        "use_cases": [
            {"name": "Automatic Market Analysis Reports", "desc": "AI automatically creates analysis reports from market data"},
            {"name": "Customer Service AI", "desc": "Automates FAQ chatbots and inquiry classification"},
            {"name": "Fraudulent Transaction Detection", "desc": "Detects and alerts on abnormal transactions in real time"},
            {"name": "Automatic Compliance Checks", "desc": "AI analyzes regulatory documents and automatically assesses compliance status"},
        ],
        "prompts": [
            "Automatic market analysis report generation prompt",
            "Customer service AI chatbot build prompt",
            "Fraudulent transaction detection AI system prompt",
            "Compliance check automation prompt",
            "Risk analysis dashboard build prompt",
            "Automated screening workflow prompt",
            "Credit scoring model development prompt",
            "ALM optimization system design prompt",
        ],
        "faqs": [
            {"q": "Can I take the course without specialist knowledge of finance or programming?",
             "a": ("The GF-A course is designed to require no knowledge of programming or financial engineering. You can "
                   "experience financial AI apps simply by giving instructions to AI in Japanese.")},
            {"q": "Are there any legal or compliance concerns?",
             "a": ("This course does not sell financial products or solicit investment; its sole purpose is to teach app "
                   "development skills. Please apply what you learn to actual business under your company's own "
                   "compliance review.")},
            {"q": "Are there workshops that handle confidential information?",
             "a": ("For on-site corporate training, we can offer customized workshops using your own company's data after "
                   "signing an NDA.")},
            FAQ_CORP,
            FAQ_CERT,
        ],
        "course_option_extra": ["On-site training for companies and financial institutions (5+ people)",
                                "I'd like to hear more first"],
    },

    "logistics": {
        "name": "Logistics",
        "badge": "Logistics Specialization | JGAIA Certified",
        "title_html": "Streamline delivery optimization and warehouse management<br><em>with generative AI.</em>",
        "hero_subtitle": "Streamline delivery optimization, warehouse management and demand forecasting with AI",
        "lead": ("Learn to build your own apps that solve challenges in the logistics industry, such as delivery route "
                 "optimization, inventory management AI and demand forecasting powered by generative AI. A hands-on "
                 "curriculum for people at logistics companies, e-commerce businesses and in supply chain roles."),
        "courses": [
            {"name": "Logistics AI Introduction",
             "concept": "Delivery route optimization, inventory management AI, demand forecasting basics",
             "target": "People at logistics companies, e-commerce businesses and in SCM roles",
             "features": [F_BASICS,
                          "Try out a delivery route optimization AI app",
                          "Demo of an inventory management AI dashboard",
                          F_PROMPTS, F_CERT,
                          "Includes a Logistics × Generative AI roadmap document"]},
            {"name": "Logistics AI Master",
             "concept": "Warehouse automation design, supply chain visualization, last-mile optimization",
             "target": "Logistics IT departments, e-commerce businesses and 3PL companies",
             "features": [F_TOOLS,
                          "Design a warehouse automation AI system",
                          "Build a supply chain visualization dashboard",
                          "Implement a last-mile optimization engine",
                          F_PROMPTS, F_CERT]},
            {"name": "Logistics AI Architect",
             "concept": "Logistics DX platform design, integrated IoT × AI management",
             "target": "Logistics startups, system integrators and SCM consultants",
             "features": ["Logistics DX platform design and architecture",
                          "Build an integrated IoT sensor × AI management system",
                          "Develop a real-time delivery dashboard API",
                          "Production deployment and commercialization as SaaS",
                          F_PROMPTS, F_CERT_EXPERT]},
        ],
        "challenges": [
            {"title": "Declining delivery efficiency",
             "desc": "Inefficient route planning drives up fuel and labor costs. AI automatically calculates the optimal delivery routes."},
            {"title": "Inventory management problems",
             "desc": "Excess stock and stockouts occurring at the same time. AI forecasts demand and maintains appropriate inventory."},
            {"title": "Inefficient warehouse work",
             "desc": "Wasted movement in picking. AI optimizes layout and flow lines to raise productivity."},
            {"title": "The last-mile problem",
             "desc": "Handling delivery time windows and traffic conditions. AI recalculates routes dynamically."},
        ],
        "use_cases": [
            {"name": "Delivery Route Optimization", "desc": "AI calculates the optimal route considering traffic information and delivery time windows"},
            {"name": "Demand Forecasting Dashboard", "desc": "Real-time visualization of demand changes by SKU and region"},
            {"name": "AI Warehouse Inventory Management", "desc": "AI analyzes inbound/outbound shipments and inventory turnover to maintain appropriate stock"},
            {"name": "Automated Vehicle Dispatch Planning", "desc": "AI considers vehicles × load volume × time windows and automatically drafts the optimal dispatch plan"},
        ],
        "prompts": [
            "Delivery route optimization AI prompt",
            "Demand forecasting dashboard build prompt",
            "Warehouse inventory management AI optimization prompt",
            "Vehicle dispatch planning automation prompt",
            "Supply chain visualization prompt",
            "Last-mile dynamic routing prompt",
            "Warehouse layout optimization AI prompt",
            "Integrated IoT × AI logistics management prompt",
        ],
        "faqs": [
            {"q": "Can I take the course without programming experience?",
             "a": ("The GL-A course can be taken without programming experience. We start with the experience of getting "
                   "an app running simply by giving instructions to AI in Japanese.")},
            {"q": "Can we hold a workshop using our own delivery data?",
             "a": ("For on-site corporate training, we can provide custom workshops using your own delivery data and site "
                   "information after signing an NDA.")},
            {"q": "Is this useful for e-commerce (online retail) companies too?",
             "a": ("The content includes inventory optimization and last-mile optimization for e-commerce companies. It is "
                   "also ideal for logistics subsidiaries and 3PL providers.")},
            FAQ_CORP,
            FAQ_CERT,
        ],
        "course_option_extra": ["On-site training for companies and logistics firms (5+ people)",
                                "I'd like to hear more first"],
    },

    "construction": {
        "name": "Construction",
        "badge": "Construction Specialization | JGAIA Certified",
        "title_html": "Transform construction management, safety management and cost estimation<br><em>with generative AI.</em>",
        "hero_subtitle": "Transform construction management, safety management and cost estimation with AI",
        "lead": ("Learn to build your own apps that solve challenges in the construction industry, such as automated "
                 "daily reports, safety patrol AI and cost estimation support powered by generative AI. A hands-on "
                 "curriculum for people in charge of DX at general contractors, subcontractors and design offices."),
        "courses": [
            {"name": "Construction AI Introduction",
             "concept": "Automated daily reports, safety patrol AI, cost estimation support",
             "target": "Executives, site supervisors and DX leads in construction",
             "features": [F_BASICS,
                          "Try out an AI app that automates daily construction reports",
                          "Demo of an AI safety patrol camera",
                          F_PROMPTS, F_CERT,
                          "Includes a Construction × Generative AI roadmap document"]},
            {"name": "Construction AI Master",
             "concept": "BIM × AI integration, schedule management AI, automated quality inspection",
             "target": "Construction IT departments, BIM staff and certified construction managers",
             "features": [F_TOOLS,
                          "Develop a BIM × AI integration app",
                          "Build a schedule management AI dashboard",
                          "Implement an automated quality inspection system",
                          F_PROMPTS, F_CERT]},
            {"name": "Construction AI Architect",
             "concept": "Integrated construction DX platform, drone × AI inspection, i-Construction support",
             "target": "DX departments of general contractors, construction tech companies and design offices",
             "features": ["Integrated construction DX platform design",
                          "Build a drone × AI inspection system",
                          "Implement AI for i-Construction",
                          F_DEPLOY, F_PROMPTS, F_CERT_EXPERT]},
        ],
        "challenges": [
            {"title": "Burden of daily reports and paperwork",
             "desc": "Daily construction reports and safety documents take a great deal of time. Automate them with AI and focus on site work."},
            {"title": "Limits of safety management",
             "desc": "There is a limit to how much of a large site people can check for safety. AI cameras instantly detect unsafe behavior and deficiencies."},
            {"title": "Cost estimation that depends on individuals",
             "desc": "Estimation work only experienced staff can do. AI automatically calculates quantities from drawings, improving accuracy and speed."},
            {"title": "Risk of schedule delays",
             "desc": "Responding to changes in weather, materials and staffing. AI recalculates the schedule dynamically to minimize delays."},
        ],
        "use_cases": [
            {"name": "AI-Automated Daily Construction Reports", "desc": "AI automatically generates daily construction reports from photos and voice memos"},
            {"name": "AI Safety Management Camera", "desc": "AI instantly detects unsafe behavior and missing protective equipment in site video"},
            {"name": "AI Cost Estimation Support", "desc": "AI automatically calculates quantities from drawing data to improve estimate accuracy"},
            {"name": "Schedule Management Dashboard", "desc": "Visualizes schedule progress in real time and predicts delay risks"},
        ],
        "prompts": [
            "AI daily construction report generation prompt",
            "AI safety management camera system build prompt",
            "AI cost estimation support system prompt",
            "Schedule management dashboard build prompt",
            "BIM × AI integration app development prompt",
            "Automated quality inspection AI prompt",
            "Drone × AI inspection system prompt",
            "AI implementation for i-Construction prompt",
        ],
        "faqs": [
            {"q": "Can I take the course without programming experience?",
             "a": ("Yes. The GN-A course is designed for people with no programming experience. We start with the "
                   "experience of building an app simply by giving instructions to AI in Japanese.")},
            {"q": "Can I really build apps that can be used on site?",
             "a": ("Yes. During the course you actually build smartphone-ready apps such as a daily construction report "
                   "app and a safety check app, deploy them to the cloud and take them home.")},
            {"q": "Can people from industries other than construction take part?",
             "a": ("This course has a curriculum specialized for construction. For people in other industries, we also "
                   "offer courses for manufacturing, healthcare, finance and logistics.")},
            FAQ_CORP,
            FAQ_CERT,
        ],
        "course_option_extra": ["On-site training for companies and construction firms (5+ people)",
                                "I'd like to hear more first"],
    },
}

# 他業界リンク
OTHER_INDUSTRIES_EN = [
    ("manufacturing", "factory", "Manufacturing", "Production management, quality inspection, equipment maintenance"),
    ("healthcare", "stethoscope", "Medical & Healthcare", "Medical documents, patient explanations, clinical data"),
    ("finance", "trending-up", "Finance", "Risk management, reports, compliance"),
    ("logistics", "truck", "Logistics", "Delivery optimization, warehouse management, demand forecasting"),
    ("construction", "hard-hat", "Construction", "Construction management, safety management, cost estimation"),
]


# ─────────────────────────────────────────────────────────────
#  booking の日本語の文を、数字から英語で組み直す
# ─────────────────────────────────────────────────────────────
def unit_note_en(code):
    import booking as _booking
    n = _booking.SESSIONS.get(code)
    c = _booking.COURSE_BY_CODE.get(code)
    if not n or not c:
        return ""
    return "¥{:,}{}{} per training × {} trainings".format(
        c["price"] // n, PRICE_UNIT_EN, PRICE_SUFFIX_EN, n)


def exam_note_en(code):
    import booking as _booking
    e = _booking.exam_for(code)
    if not e:
        return ""
    name = EXAM_NAMES_EN.get(e.get("key"), e["name"])
    return 'Tuition includes the exam fee (¥{:,}) for the "{}"'.format(e["fee"], name)


def slot_label_en(slot):
    """booking.open_slots() の「表示」を英語で。日付は「最短」と「件数」から作る。"""
    first = slot.get("最短")
    if not slot.get("件数") or not first:
        return "To be scheduled"
    _y, m, d = first.split("-")
    label = "{} {}".format(MONTHS_EN[int(m) - 1], int(d))
    extra = slot["件数"] - 1
    if extra > 0:
        return "From {} (+{} more date{})".format(label, extra, "s" if extra > 1 else "")
    return label


def _level(code):
    return code.rsplit("-", 1)[-1]


def get_industry_en(slug):
    """日本語の表（価格などを入れ終えたもの）を写して、表示用の文だけ英語にする。"""
    from vibe_coding_industry import INDUSTRIES
    ind = copy.deepcopy(INDUSTRIES[slug])
    t = TEXT[slug]
    for key in ("name", "badge", "title_html", "hero_subtitle", "lead", "prompts", "faqs"):
        ind[key] = copy.deepcopy(t[key])
    # 見出しの数字（金額は日本語の表から＝apply_prices 済み）
    codes = [c["code"] for c in ind["courses"]]
    for i, s in enumerate(ind["stats"]):
        s["label"] = STATS_LABELS_EN[i]
    ind["stats"][0]["num"] = ind["stats"][0]["num"].replace("〜", "+")
    ind["stats"][1]["num"] = "{} to {}".format(codes[0], _level(codes[-1]))
    ind["stats"][2]["num"] = "4 industries"
    ind["stats"][3]["num"] = "Generative AI"
    # コース
    for c, ct in zip(ind["courses"], t["courses"]):
        lv = _level(c["code"])
        c["name"] = ct["name"]
        c["sub"] = SUB_EN[lv]
        c["concept"] = ct["concept"]
        c["target"] = ct["target"]
        c["format"] = FORMAT_EN
        c["duration"] = DURATION_EN[lv]
        c["capacity"] = re.sub(r"名$", " people", c["capacity"])
        c["features"] = list(ct["features"])
        c["btn_label"] = "Apply for the {} course".format(c["code"])
        c["price_unit"] = PRICE_UNIT_EN
        c["price_suffix"] = PRICE_SUFFIX_EN
        if c.get("unit_note"):
            c["unit_note"] = unit_note_en(c["code"])
        if c.get("order_note"):
            c["order_note"] = ORDER_NOTE_EN
        if c.get("exam_note"):
            c["exam_note"] = exam_note_en(c["code"])
    # 課題・ユースケース（アイコンは日本語の表から）
    for ch, cht in zip(ind["challenges"], t["challenges"]):
        ch.update(cht)
    for uc, uct in zip(ind["use_cases"], t["use_cases"]):
        uc.update(uct)
    # 申込フォームの選択肢：value は日本語の表のまま、表示だけ英語
    labels = []
    for c in ind["courses"]:
        price = re.search(r"[¥￥][\d,]+", next(
            (o for o in ind["course_options"] if o.startswith(c["code"])), "")) or None
        labels.append("{}: {} ({} · {})".format(
            c["code"], c["name"], OPTION_LEN_EN[_level(c["code"])],
            price.group(0) if price else "¥" + c["price"]))
    labels += t["course_option_extra"]
    ind["course_option_pairs"] = list(zip(ind["course_options"], labels))
    return ind


def course_label_en(industry, value):
    """申込の value（日本語）を英語の表示名に（自動返信用）。見つからなければそのまま。"""
    if industry not in TEXT:
        return value
    for v, label in get_industry_en(industry)["course_option_pairs"]:
        if v == value:
            return label
    return value


def count_label_en(value):
    v = (value or "").replace("&#12316;", "〜")
    for ja, en in COUNT_OPTIONS:
        if ja == v:
            return en
    return value


# ─────────────────────────────────────────────────────────────
#  ページの HTML（日本語版 _render_industry_page と同じ組み方・文だけ英語）
# ─────────────────────────────────────────────────────────────
def _applicant_html_en():
    """お申し込みの区分の欄（英語・templates/_applicant_kind.html と同じもの・2026-12-23）。"""
    from flask import get_template_attribute
    return str(get_template_attribute('_applicant_kind.html', 'applicant_fields')(
        payment='always', lang='en', company_id='fi-company'))


def render_industry_page_en(slug):
    import booking as _booking
    from icons import icon as _icon

    c = get_industry_en(slug)
    accent = c["accent"]
    accent_rgb = c["accent_rgb"]
    brand = "#6366f1"
    brand_rgb = "99,102,241"
    brand_light = "#818cf8"

    palette = [
        {"accent": accent, "rgb": accent_rgb,
         "grad": f"linear-gradient(135deg,{accent}18,{brand}18)",
         "border": f"rgba({accent_rgb},0.25)",
         "check": accent,
         "btn_grad": f"linear-gradient(135deg,{accent},{brand})"},
        {"accent": brand, "rgb": brand_rgb,
         "grad": f"linear-gradient(135deg,{brand}18,{accent}18)",
         "border": f"rgba({brand_rgb},0.25)",
         "check": brand,
         "btn_grad": f"linear-gradient(135deg,{brand},{accent})"},
        {"accent": brand_light, "rgb": "129,140,248",
         "grad": "linear-gradient(135deg,#6366f118,#818cf818)",
         "border": "rgba(129,140,248,0.25)",
         "check": brand_light,
         "btn_grad": f"linear-gradient(135deg,{brand},{brand_light})"},
    ]

    # ---------- コースカード ----------
    course_cards_html = ""
    slots_by_code = {}
    for i, course in enumerate(c["courses"]):
        p = palette[i]
        _sub = _booking.subsidy_for(course["code"]) or {}
        subsidy_badge_html = ""
        if _sub.get("eligible"):
            _h = _sub["hours"]
            _htxt = f'{_h:g} hours'
            _unit = ('' if _sub["sessions"] == 1
                     else f'; all {_sub["sessions"]} trainings eligible')
            subsidy_badge_html = (
                '<div style="margin:0 0 14px;background:rgba(16,185,129,0.12);border:1px solid rgba(16,185,129,0.35);'
                'border-radius:10px;padding:10px 14px;font-size:0.82rem;font-weight:700;color:#10b981;">'
                f'{_icon("check", 13)} Eligible for the {SUBSIDY_NAME_EN}'
                f' ({_htxt} per training{_unit})'
                '<br><span style="font-weight:500;font-size:0.78rem;color:#4a5568;">'
                f'Effectively &#165;{_sub["net"]:,} / person for corporate training'
                f'<br>{SUBSIDY_DISCLAIMER_SHORT_EN}</span></div>'
            )
        unit_price_html = ""
        if course.get("unit_note"):
            unit_price_html = (
                '<div style="margin:-2px 0 14px;font-size:0.8rem;color:#4a5568;line-height:1.6;">'
                f'<b>{course["unit_note"]}</b>'
                f'<br><span style="color:#64748b;">{course["order_note"]}'
                '</span></div>'
            )
        exam_note_html = ""
        if course.get("exam_note"):
            exam_note_html = (
                '<div style="margin:-2px 0 14px;font-size:0.8rem;color:#4a5568;'
                'line-height:1.6;">'
                f'{_icon("check", 13)} {course["exam_note"]}</div>'
            )
        feat_items = "".join(
            f'<li style="border-bottom:1px solid #e2e8f0;padding:7px 0;display:flex;'
            f'align-items:center;gap:8px;font-size:0.88rem;color:#1a1a2e;">'
            f'<span style="color:{p["check"]};line-height:0;flex-shrink:0;">'
            f'{_icon("check", 14, stroke=2.5)}</span>{f}</li>'
            for f in course["features"]
        )
        meta_items = f"""
          <div style="background:#f8fafc;border-radius:10px;padding:10px 12px;">
            <div style="font-size:0.7rem;color:#64748b;margin-bottom:2px;">For</div>
            <div style="font-size:0.82rem;font-weight:700;color:#1a1a2e;">{course["target"]}</div>
          </div>
          <div style="background:#f8fafc;border-radius:10px;padding:10px 12px;">
            <div style="font-size:0.7rem;color:#64748b;margin-bottom:2px;">Format</div>
            <div style="font-size:0.82rem;font-weight:700;color:#1a1a2e;">{course["format"]}</div>
          </div>
          <div style="background:#f8fafc;border-radius:10px;padding:10px 12px;">
            <div style="font-size:0.7rem;color:#64748b;margin-bottom:2px;">Duration</div>
            <div style="font-size:0.82rem;font-weight:700;color:#1a1a2e;">{course["duration"]}</div>
          </div>
          <div style="background:#f8fafc;border-radius:10px;padding:10px 12px;">
            <div style="font-size:0.7rem;color:#64748b;margin-bottom:2px;">Capacity</div>
            <div style="font-size:0.82rem;font-weight:700;color:#1a1a2e;">{course["capacity"]}</div>
          </div>
        """
        _slot = _booking.open_slots(course["code"])
        slots_by_code[course["code"]] = _slot
        _btn = ('display:block;text-align:center;padding:14px;border-radius:14px;'
                'font-weight:800;font-size:0.92rem;text-decoration:none;color:#fff;'
                f'background:{p["btn_grad"]};transition:opacity 0.2s;')
        if _slot["件数"]:
            cta_html = (
                f'<a href="/book/{course["code"]}" style="{_btn}"'
                " onmouseenter=\"this.style.opacity='0.85'\""
                " onmouseleave=\"this.style.opacity='1'\">See dates and apply →</a>"
                '<div style="text-align:center;margin-top:8px;font-size:0.78rem;color:#64748b;">'
                f'Next session: {slot_label_en(_slot)} / '
                '<a href="#inquiry" style="color:#4a5568;text-decoration:underline;">Ask us first</a></div>')
        else:
            cta_html = (
                f'<a href="#inquiry" style="{_btn}"'
                " onmouseenter=\"this.style.opacity='0.85'\""
                " onmouseleave=\"this.style.opacity='1'\">"
                f'{course["btn_label"]}</a>')
        course_cards_html += f"""
        <div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:24px;
          overflow:hidden;transition:transform 0.3s,box-shadow 0.3s;display:flex;flex-direction:column;"
          onmouseenter="this.style.transform='translateY(-6px)';this.style.boxShadow='0 24px 48px rgba(0,0,0,0.08)'"
          onmouseleave="this.style.transform='';this.style.boxShadow=''">
          <div style="height:5px;background:{p['btn_grad']};"></div>
          <div style="padding:24px 24px 14px;background:{p['grad']};border-bottom:1px solid {p['border']};">
            <div style="font-size:0.72rem;font-weight:800;letter-spacing:0.15em;color:{p['accent']};margin-bottom:6px;">
              {course["code"]}</div>
            <h3 style="font-size:1.3rem;font-weight:900;line-height:1.3;margin-bottom:4px;color:#1a1a2e;">
              {course["name"]}</h3>
            <div style="font-size:0.82rem;color:#4a5568;margin-bottom:8px;">{course["sub"]}</div>
            <div style="font-size:0.8rem;color:#64748b;font-style:italic;">{course["concept"]}</div>
          </div>
          <div style="padding:20px 24px 28px;flex:1;display:flex;flex-direction:column;">
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:18px;">
              {meta_items}</div>
            {subsidy_badge_html}
            <div style="font-size:2rem;font-weight:900;color:{p['accent']};margin-bottom:4px;">
              &yen;{course["price"]}<span style="font-size:0.8rem;font-weight:400;color:#64748b;">
              {course["price_unit"]}{course["price_suffix"]}</span></div>
            {unit_price_html}
            {exam_note_html}
            <ul style="list-style:none;margin:0 0 20px;padding:0;flex:1;">{feat_items}</ul>
            {cta_html}
          </div>
        </div>
        """

    # ---------- 業界課題 ----------
    challenge_cards_html = ""
    for ch in c["challenges"]:
        challenge_cards_html += (
            f'<div style="background:#f8fafc;border:1px solid rgba({accent_rgb},0.18);'
            f'border-radius:20px;padding:32px 28px;transition:border-color 0.3s,transform 0.3s;"'
            f' onmouseenter="this.style.borderColor=\'rgba({accent_rgb},0.4)\';this.style.transform=\'translateY(-4px)\'"'
            f' onmouseleave="this.style.borderColor=\'rgba({accent_rgb},0.18)\';this.style.transform=\'\'">'
            f'<div style="color:{accent};line-height:0;margin-bottom:14px;">'
            f'{_icon(ch["icon"], 34, stroke=1.6)}</div>'
            f'<h3 style="font-size:1.05rem;font-weight:800;margin-bottom:8px;color:#1a1a2e;">{ch["title"]}</h3>'
            f'<p style="font-size:0.88rem;color:#4a5568;line-height:1.8;">{ch["desc"]}</p>'
            f'</div>'
        )

    # ---------- ユースケース ----------
    use_case_cards_html = ""
    for uc in c["use_cases"]:
        use_case_cards_html += (
            f'<div style="background:#f8fafc;border:1px solid #e2e8f0;'
            f'border-radius:16px;padding:22px 18px;text-align:center;transition:border-color 0.3s;"'
            f' onmouseenter="this.style.borderColor=\'rgba({accent_rgb},0.35)\'"'
            f' onmouseleave="this.style.borderColor=\'#e2e8f0\'">'
            f'<div style="color:{accent};line-height:0;margin-bottom:12px;">'
            f'{_icon(uc["icon"], 32, stroke=1.6)}</div>'
            f'<h4 style="font-size:0.9rem;font-weight:800;margin-bottom:6px;color:#1a1a2e;">{uc["name"]}</h4>'
            f'<p style="font-size:0.8rem;color:#64748b;line-height:1.6;">{uc["desc"]}</p>'
            f'</div>'
        )

    # ---------- プロンプト特典 ----------
    prompt_items_html = ""
    for i, pr in enumerate(c["prompts"]):
        prompt_items_html += (
            f'<div style="background:#f8fafc;border:1px solid rgba({accent_rgb},0.18);'
            f'border-radius:14px;padding:16px 20px;display:flex;align-items:center;gap:14px;">'
            f'<div style="width:32px;height:32px;border-radius:50%;'
            f'background:linear-gradient(135deg,{accent},{brand});display:flex;align-items:center;'
            f'justify-content:center;font-size:0.8rem;font-weight:900;flex-shrink:0;color:#fff;">'
            f'{i+1:02d}</div>'
            f'<span style="font-size:0.9rem;color:#1a1a2e;">{pr}</span>'
            f'</div>'
        )

    # ---------- FAQ ----------
    faq_items_html = ""
    for faq in c["faqs"]:
        faq_items_html += f"""
        <div class="faq-item" style="border-bottom:1px solid #e2e8f0;">
          <button class="faq-q" onclick="toggleFaq(this)"
            style="width:100%;background:none;border:none;color:#1a1a2e;text-align:left;padding:22px 0;
            font-size:0.98rem;font-weight:700;cursor:pointer;display:flex;justify-content:space-between;
            align-items:center;gap:16px;font-family:inherit;">
            <span>{faq["q"]}</span>
            <span class="faq-icon" style="font-size:1.4rem;color:{accent};flex-shrink:0;
              transition:transform 0.3s;">+</span>
          </button>
          <div class="faq-a" style="display:none;padding:0 0 20px;font-size:0.9rem;
            color:#4a5568;line-height:1.85;">{faq["a"]}</div>
        </div>
        """

    # ---------- 問い合わせ欄の見出し（判断は日本語版と同じ） ----------
    if any(slots_by_code.get(cs["code"], {}).get("件数") for cs in c["courses"]):
        inquiry_head_html = (
            '<h2 class="section-title">Inquiries &amp; Consultation</h2>'
            '<p class="section-lead">'
            'To apply, please use '
            '<a href="#courses" style="color:'
            '#4338ca;text-decoration:underline;font-weight:700;">'
            '"See dates and apply"</a> on each course'
            ' (this form does not reserve a seat).<br>'
            'For help choosing a course or for corporate training, feel free to contact us here. '
            'We normally reply within 2 business days.</p>')
    else:
        inquiry_head_html = (
            '<h2 class="section-title">Free Consultation &amp; Applications</h2>'
            '<p class="section-lead">Feel free to contact us about choosing a course, '
            'corporate training, schedules and more. We normally reply within 2 business days.</p>')

    # ---------- コース選択（value は日本語版と同じ） ----------
    course_opts_html = "".join(
        f'<option value="{v}">{label}</option>' for v, label in c["course_option_pairs"]
    )
    count_opts_html = "\n            ".join(
        f'<option value="{COUNT_VALUE_HTML[v]}">{label}</option>' for v, label in COUNT_OPTIONS
    )

    # ---------- スタッツ ----------
    stats_html = "".join(
        f'<div style="text-align:center;">'
        f'<div class="stat-n">{s["num"]}</div>'
        f'<div class="stat-lb">{s["label"]}</div>'
        f'</div>'
        for s in c["stats"]
    )

    # ---------- TRUST ----------
    ind_name = c["name"]
    trust_items = [
        ("zap", "A curriculum based on real-world generative AI experience",
         f"It distills the generative AI know-how JGAIA has provided to companies. The curriculum is directly tied to practical challenges in {ind_name}."),
        ("trophy", "JGAIA-certified certificate of completion",
         f"A JGAIA-certified certificate of completion issued by the Japan Generative AI Association. You can list it on LinkedIn or your business card as proof of your {ind_name} × generative AI skills."),
        ("gift", "8 bonus generative AI prompts",
         f"You receive {ind_name}-specific generative AI and app-building prompts as a bonus. This is original JGAIA content not available in other courses."),
        ("school", "Small classes taught by active practitioners",
         "Small classes of up to 20 people. Generative AI specialists and AI engineers provide careful instruction."),
        ("rocket", "Deploy to production on the same day",
         "Deploy the app you build to the cloud on the same day. Rather than just building it, you take it home as a service that actually runs."),
        ("building", "Corporate and on-site training",
         "For 5 or more people, we also offer in-house on-site training (NDA available). We can also design a custom curriculum using your own company's data."),
    ]
    trust_html = ""
    for t_icon, t_title, t_desc in trust_items:
        trust_html += (
            f'<div style="display:flex;gap:16px;align-items:flex-start;background:#f8fafc;'
            f'border:1px solid #e2e8f0;border-radius:18px;padding:26px 22px;">'
            f'<div style="font-size:1.8rem;flex-shrink:0;width:48px;height:48px;display:flex;align-items:center;'
            f'justify-content:center;border-radius:13px;background:rgba({accent_rgb},0.12);'
            f'color:{accent};">{_icon(t_icon, 24)}</div>'
            f'<div><h4 style="font-size:0.95rem;font-weight:800;margin-bottom:6px;color:#1a1a2e;">{t_title}</h4>'
            f'<p style="font-size:0.84rem;color:#4a5568;line-height:1.75;">{t_desc}</p>'
            f'</div></div>'
        )

    # ---------- 他業界リンク（英語版へ） ----------
    other_ind_html = ""
    for o_slug, o_icon, o_name, o_sub in OTHER_INDUSTRIES_EN:
        if o_slug == c["slug"]:
            continue
        other_ind_html += (
            f'<a href="/en/vibe-coding/{o_slug}" style="display:block;background:#f8fafc;'
            f'border:1px solid #e2e8f0;border-radius:16px;padding:22px 18px;text-align:center;'
            f'text-decoration:none;color:#1a1a2e;transition:border-color 0.3s,transform 0.3s;"'
            f' onmouseenter="this.style.borderColor=\'#cbd5e1\';this.style.transform=\'translateY(-3px)\'"'
            f' onmouseleave="this.style.borderColor=\'#e2e8f0\';this.style.transform=\'\'">'
            f'<div style="color:{accent};line-height:0;margin-bottom:10px;">'
            f'{_icon(o_icon, 30, stroke=1.6)}</div>'
            f'<div style="font-weight:800;font-size:0.95rem;margin-bottom:4px;">{o_name}</div>'
            f'<div style="font-size:0.78rem;color:#64748b;">{o_sub}</div>'
            f'</a>'
        )
    other_ind_html += (
        '<a href="/en/vibe-coding" style="display:block;background:#f8fafc;'
        'border:1px solid #e2e8f0;border-radius:16px;padding:22px 18px;text-align:center;'
        'text-decoration:none;color:#1a1a2e;transition:border-color 0.3s,transform 0.3s;"'
        ' onmouseenter="this.style.borderColor=\'#cbd5e1\';this.style.transform=\'translateY(-3px)\'"'
        ' onmouseleave="this.style.borderColor=\'#e2e8f0\';this.style.transform=\'\'">'
        f'<div style="color:{accent};line-height:0;margin-bottom:10px;">'
        f'{_icon("clipboard-list", 30, stroke=1.6)}</div>'
        '<div style="font-weight:800;font-size:0.95rem;margin-bottom:4px;">All courses</div>'
        '<div style="font-size:0.78rem;color:#64748b;">Including general courses</div>'
        '</a>'
    )

    _ga = _booking.subsidy_for("GM-A")
    page_content = f"""
<!-- ═══════════ HERO ═══════════ -->
<section class="ind-hero">
  <div class="ind-hero-bg"></div>
  <div class="ind-hero-grid"></div>
  <!-- Particle canvas -->
  <canvas id="particles" style="position:absolute;inset:0;pointer-events:none;opacity:0.5;"></canvas>
  <!-- Glow orbs -->
  <div style="position:absolute;top:18%;left:12%;width:420px;height:420px;
    background:radial-gradient(circle,rgba({accent_rgb},0.18) 0%,transparent 70%);
    pointer-events:none;border-radius:50%;"></div>
  <div style="position:absolute;bottom:12%;right:8%;width:380px;height:380px;
    background:radial-gradient(circle,rgba({brand_rgb},0.16) 0%,transparent 70%);
    pointer-events:none;border-radius:50%;"></div>

  <div style="position:relative;z-index:1;max-width:860px;margin:0 auto;">
    <div class="hero-eyebrow">JGAIA INDUSTRY PROGRAM</div>
    <h1>{c["title_html"]}</h1>
    <p class="hero-lead">{c["lead"]}</p>
    <div style="display:flex;gap:16px;justify-content:center;flex-wrap:wrap;margin-bottom:56px;">
      <a href="#courses" class="hero-btn-primary">View courses</a>
      <a href="#inquiry" class="hero-btn-outline">Free consultation</a>
    </div>
    <div class="stats-row" style="display:flex;gap:32px;justify-content:center;flex-wrap:wrap;
      padding-top:40px;">
      {stats_html}
    </div>
  </div>
</section>

<div class="ind-body">

<!-- ═══════════ INDUSTRY CHALLENGES ═══════════ -->
<section style="background:linear-gradient(180deg,#ffffff 0%,#f8fafc 100%);padding:88px 24px;">
  <div class="section-inner">
    <div class="text-center">
      <span class="section-label">{c["name_en"]} CHALLENGES</span>
      <h2 class="section-title">Solving the challenges of {c["name"]} with AI</h2>
      <p class="section-lead">We take on the challenges facing frontline {c["name"]} workplaces through generative AI app development.</p>
    </div>
    <div class="challenge-grid" style="display:grid;grid-template-columns:repeat(4,1fr);gap:24px;margin-top:56px;">
      {challenge_cards_html}
    </div>
  </div>
</section>

<!-- ═══════════ USE CASES ═══════════ -->
<section style="background:#ffffff;padding:88px 24px;">
  <div class="section-inner">
    <div class="text-center">
      <span class="section-label">USE CASES</span>
      <h2 class="section-title">{c["name"]} AI apps you can build</h2>
      <p class="section-lead">Examples of apps you can develop after the course. All are practical products that use generative AI.</p>
    </div>
    <div class="uc-grid" style="display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-top:48px;">
      {use_case_cards_html}
    </div>
  </div>
</section>

<!-- ═══════════ COURSES ═══════════ -->
<section id="courses" style="background:linear-gradient(180deg,#f8fafc 0%,#ffffff 100%);padding:88px 24px;">
  <div class="section-inner">
    <div class="text-center">
      <span class="section-label">COURSES</span>
      <h2 class="section-title">3-level courses specialized for {c["name"]}</h2>
      <p class="section-lead">From introduction to full-scale system building. Steadily build your skills with a curriculum focused on the practical challenges of {c["name"]}. {JAPANESE_NOTE_EN}</p>
    </div>
    <div class="course-grid" style="display:grid;grid-template-columns:repeat(3,1fr);gap:28px;margin-top:56px;">
      {course_cards_html}
    </div>

    <!-- 特典ノート -->
    <div style="margin-top:40px;background:rgba({accent_rgb},0.08);border:1px solid rgba({accent_rgb},0.2);
      border-radius:18px;padding:28px 32px;display:flex;align-items:flex-start;gap:18px;">
      <div style="color:{accent};line-height:0;flex-shrink:0;">{_icon("gift", 30, stroke=1.6)}</div>
      <div>
        <h3 style="font-size:1.05rem;font-weight:800;color:{accent};margin-bottom:6px;">
          All courses: includes 8 bonus generative AI prompts</h3>
        <p style="font-size:0.9rem;color:#4a5568;line-height:1.8;">
          You receive a set of 8 generative AI and app-building prompts specialized for {c["name"]}.
          You can apply them to your work right after the course. This is a distinctive JGAIA bonus not available in other vibe coding courses.</p>
      </div>
    </div>

    <!-- 助成金バナー -->
    <div style="margin-top:28px;background:rgba(16,185,129,0.06);border:2px solid rgba(16,185,129,0.22);
      border-radius:18px;padding:28px 32px;">
      <div style="display:flex;align-items:flex-start;gap:18px;margin-bottom:20px;">
        <div style="color:#10b981;line-height:0;flex-shrink:0;">{_icon("banknote", 28, stroke=1.6)}</div>
        <div>
          <div style="font-size:0.72rem;font-weight:800;letter-spacing:0.12em;color:#10b981;margin-bottom:6px;">
            Eligible for the Tokyo Shigoto Foundation "DX Reskilling Subsidy" (<span lang="ja">{SUBSIDY_NAME_JA}</span>)</div>
          <h3 style="font-size:1.05rem;font-weight:900;color:#1a1a2e;margin-bottom:6px;">
            3/4 of the tuition for <strong>all {c["name"]} courses</strong> is covered by the subsidy</h3>
          <p style="font-size:0.87rem;color:#4a5568;line-height:1.8;">
            For employees of companies in Tokyo (<strong>company representatives and sole proprietors themselves are not eligible</strong>).
            It applies when the company pays the full tuition and the training is carried out as a work assignment.
            An advance application via jGrants is required at least one month before the training starts.
            B and C courses are run with <strong>each session as an independent training</strong>,
            so you can apply for the grant per training.</p>
        </div>
      </div>
      <div class="subsidy-cols" style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px;margin-bottom:20px;">
        <div style="background:rgba(16,185,129,0.12);border-radius:12px;padding:16px 14px;text-align:center;">
          <div style="font-size:0.7rem;font-weight:700;color:#10b981;letter-spacing:0.08em;margin-bottom:6px;">
            Company sends employees (3/4 subsidy)</div>
          <div style="font-size:1.6rem;font-weight:900;color:#10b981;line-height:1;">
            &#165;{_ga["net"]:,}</div>
          <div style="font-size:0.7rem;color:#64748b;margin-top:4px;">
            &#165;{_ga["grant"]:,} subsidy → effective cost &#165;{_ga["net"]:,}</div>
        </div>
        <div style="background:rgba(16,185,129,0.08);border-radius:12px;padding:16px 14px;text-align:center;">
          <div style="font-size:0.7rem;font-weight:700;color:#34d399;letter-spacing:0.08em;margin-bottom:6px;">
            Not eligible</div>
          <div style="font-size:1rem;font-weight:800;color:#34d399;line-height:1.4;">
            Representatives and sole proprietors themselves</div>
          <div style="font-size:0.7rem;color:#64748b;margin-top:4px;">
            Payments made personally are also not eligible</div>
        </div>
        <div style="background:rgba(16,185,129,0.12);border-radius:12px;padding:16px 14px;text-align:center;">
          <div style="font-size:0.7rem;font-weight:700;color:#10b981;letter-spacing:0.08em;margin-bottom:6px;">
            B and C courses</div>
          <div style="font-size:1rem;font-weight:800;color:#059669;line-height:1.4;">
            {_icon("check", 15)} Eligible</div>
          <div style="font-size:0.7rem;color:#64748b;margin-top:4px;">
            You can apply per training</div>
        </div>
      </div>
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;">
        <div style="font-size:0.8rem;color:#64748b;">
          {_icon("calendar", 13)} FY2026 application period: March 1, 2026 – February 28, 2027　Cap &#165;{_booking.SUBSIDY["cap_per_person"]:,}/person per training (up to &#165;{_booking.SUBSIDY["cap_per_company"]:,} per company)</div>
        <a href="{_booking.SUBSIDY["url"]}"
          target="_blank" style="font-size:0.82rem;color:#10b981;text-decoration:none;
          border-bottom:1px solid rgba(16,185,129,0.4);padding-bottom:2px;white-space:nowrap;">
          Official website (Japanese) →</a>
      </div>
    </div>
  </div>
</section>

<!-- ═══════════ PROMPT BONUS ═══════════ -->
<section id="prompts" style="background:linear-gradient(135deg,#f8fafc,#ffffff,#f8fafc);padding:88px 24px;">
  <div class="section-inner">
    <div class="text-center">
      <span class="section-label">EXCLUSIVE BONUS</span>
      <h2 class="section-title">Bonus set of 8 generative AI prompts</h2>
      <p class="section-lead">Generative AI and app-building prompts specialized for {c["name"]}, included with every course. Use them in your work or to build products right after the course.</p>
    </div>
    <div class="prompt-grid" style="display:grid;grid-template-columns:repeat(2,1fr);gap:16px;margin-top:48px;">
      {prompt_items_html}
    </div>
    <div style="text-align:center;margin-top:32px;padding:22px;
      background:rgba({accent_rgb},0.08);border:1px solid rgba({accent_rgb},0.2);border-radius:14px;">
      <p style="font-size:0.92rem;color:#4a5568;">
        These bonus prompts are available <strong style="color:{accent};">only in JGAIA-certified courses</strong>.</p>
    </div>
  </div>
</section>

<!-- ═══════════ TRUST ═══════════ -->
<section style="background:linear-gradient(180deg,#ffffff 0%,#f8fafc 100%);padding:88px 24px;">
  <div class="section-inner">
    <div class="text-center">
      <span class="section-label">WHY JGAIA</span>
      <h2 class="section-title">6 reasons to choose JGAIA</h2>
    </div>
    <div class="trust-grid" style="display:grid;grid-template-columns:repeat(3,1fr);gap:24px;margin-top:56px;">
      {trust_html}
    </div>
  </div>
</section>

<!-- ═══════════ FAQ ═══════════ -->
<section id="faq" style="background:#f8fafc;padding:88px 24px;">
  <div class="section-inner">
    <div class="text-center">
      <span class="section-label">FAQ</span>
      <h2 class="section-title">Frequently asked questions</h2>
    </div>
    <div style="max-width:720px;margin:48px auto 0;">
      {faq_items_html}
    </div>
  </div>
</section>

<!-- ═══════════ INQUIRY FORM ═══════════ -->
<section id="inquiry" style="background:linear-gradient(135deg,#f8fafc,#ffffff);padding:88px 24px;">
  <div class="section-inner">
    <div class="text-center">
      <span class="section-label">INQUIRY</span>
      {inquiry_head_html}
    </div>
    <div style="max-width:600px;margin:48px auto 0;background:#ffffff;
      border:1px solid #e2e8f0;border-radius:24px;padding:40px;">
      <form id="inquiry-form" onsubmit="return false;">
        <input type="hidden" id="fi-industry" value="{c["inquiry_industry"]}">
        <div class="form-group">
          <label>Name<span>*</span></label>
          <input type="text" id="fi-name" placeholder="Taro Yamada" required>
        </div>
        <div class="form-group">
          <label>Email address<span>*</span></label>
          <input type="email" id="fi-email" placeholder="yamada@company.com" required>
        </div>
        {_applicant_html_en()}
        <div class="form-group">
          <label>Phone number</label>
          <input type="tel" id="fi-phone" placeholder="03-0000-0000">
        </div>
        <div class="form-group">
          <label>Course of interest<span>*</span></label>
          <select id="fi-course">
            <option value="">Please select</option>
            {course_opts_html}
          </select>
        </div>
        <div class="form-group">
          <label>Number of participants</label>
          <select id="fi-count">
            {count_opts_html}
          </select>
        </div>
        <div class="form-group">
          <label>Questions / requests</label>
          <textarea id="fi-message" placeholder="Please enter any questions or requests"></textarea>
        </div>
        <button onclick="submitInquiry()" type="button"
          style="width:100%;background:linear-gradient(135deg,{accent},{brand});color:#fff;border:none;
          padding:16px;border-radius:14px;font-size:1rem;font-weight:800;cursor:pointer;
          transition:opacity 0.2s;margin-top:8px;font-family:inherit;" id="fi-btn">Send</button>
        <div id="fi-msg" style="text-align:center;margin-top:16px;font-size:0.9rem;min-height:20px;"></div>
      </form>
    </div>
  </div>
</section>

<!-- ═══════════ OTHER INDUSTRIES ═══════════ -->
<section style="background:#ffffff;padding:64px 24px;">
  <div class="section-inner">
    <div class="text-center">
      <span class="section-label">OTHER COURSES</span>
      <h2 class="section-title" style="font-size:1.8rem;">See courses for other fields</h2>
    </div>
    <div class="other-grid" style="display:grid;grid-template-columns:repeat(5,1fr);gap:16px;margin-top:40px;">
      {other_ind_html}
    </div>
  </div>
</section>

</div><!-- /.ind-body -->
"""

    page_js = f"""
// ─── Particles ───
(function(){{
  var c=document.getElementById('particles');
  if(!c)return;
  var ctx=c.getContext('2d');
  var W=c.width=window.innerWidth,H=c.height=window.innerHeight;
  var pts=Array.from({{length:50}},function(){{
    return {{x:Math.random()*W,y:Math.random()*H,r:Math.random()*2+0.5,
      dx:(Math.random()-0.5)*0.3,dy:(Math.random()-0.5)*0.3}};
  }});
  function draw(){{
    ctx.clearRect(0,0,W,H);
    pts.forEach(function(p){{
      p.x+=p.dx;p.y+=p.dy;
      if(p.x<0)p.x=W;if(p.x>W)p.x=0;
      if(p.y<0)p.y=H;if(p.y>H)p.y=0;
      ctx.beginPath();ctx.arc(p.x,p.y,p.r,0,Math.PI*2);
      ctx.fillStyle='rgba(255,255,255,0.45)';ctx.fill();
    }});
    requestAnimationFrame(draw);
  }}
  draw();
  window.addEventListener('resize',function(){{W=c.width=window.innerWidth;H=c.height=window.innerHeight;}});
}})();

// ─── FAQ Toggle ───
function toggleFaq(btn){{
  var item=btn.parentElement;
  var a=item.querySelector('.faq-a');
  var icon=btn.querySelector('.faq-icon');
  var open=a.style.display==='block';
  a.style.display=open?'none':'block';
  icon.textContent=open?'+':'\\u2212';
  icon.style.transform=open?'':'rotate(45deg)';
}}

// ─── Inquiry Form Submit ───
async function submitInquiry(){{
  var name=document.getElementById('fi-name').value.trim();
  var email=document.getElementById('fi-email').value.trim();
  var course=document.getElementById('fi-course').value;
  var msg=document.getElementById('fi-msg');
  if(!name||!email||!course){{
    msg.style.color='#f87171';
    msg.textContent='Name, email address and course are required.';
    return;
  }}
  var fm=document.getElementById('inquiry-form');
  if(fm.reportValidity&&!fm.reportValidity()){{return;}}
  var btn=document.getElementById('fi-btn');
  btn.disabled=true;btn.textContent='Sending...';
  try{{
    var res=await fetch('/api/industry-inquiry',{{
      method:'POST',
      headers:{{'Content-Type':'application/json'}},
      body:JSON.stringify({{
        name:name,
        email:email,
        applicant_type:(window.jgaiaApplicant?window.jgaiaApplicant(document.getElementById('inquiry-form')):{{}}).applicant_type||'',
        company:(window.jgaiaApplicant?window.jgaiaApplicant(document.getElementById('inquiry-form')):{{}}).company||'',
        bill_to:(window.jgaiaApplicant?window.jgaiaApplicant(document.getElementById('inquiry-form')):{{}}).bill_to||'',
        department:(window.jgaiaApplicant?window.jgaiaApplicant(document.getElementById('inquiry-form')):{{}}).department||'',
        phone:document.getElementById('fi-phone').value,
        course:course,
        count:document.getElementById('fi-count').value,
        message:document.getElementById('fi-message').value,
        industry:document.getElementById('fi-industry').value,
        lang:'en'
      }})
    }});
    var data=await res.json();
    if(data.ok){{
      msg.style.color='#4ade80';
      msg.textContent='Sent. We will reply within 2 business days.';
      btn.textContent='Sent';
    }}else{{
      throw new Error(data.error||'error');
    }}
  }}catch(e){{
    msg.style.color='#f87171';
    msg.textContent='An error occurred while sending. Please contact info@jgaia.org directly.';
    btn.disabled=false;btn.textContent='Send';
  }}
}}
"""

    return {
        "ind": c,
        "page_content": page_content,
        "page_js": page_js,
    }


# ─────────────────────────────────────────────────────────────
#  申込者本人への自動返信（英語ページから来たとき）
# ─────────────────────────────────────────────────────────────
def _kind_en(data):
    import applicant_kind
    return applicant_kind.mail_block(data.get('_kind') or applicant_kind.individual(),
                                     data.get('name', ''), lang='en')


def auto_reply_en(data):
    """戻り値: (件名, 本文)。社内通知は日本語のまま（呼び出し側）。"""
    industry = data.get("industry", "")
    ind_name = TEXT[industry]["name"] if industry in TEXT else "Industry-Specific"
    course = course_label_en(industry, data.get("course", ""))
    count = count_label_en(data.get("count", ""))
    subject = f"[Received] Your inquiry about the {ind_name} Vibe Coding Course"
    body = f"""
Dear {data.get('name', '')},

Thank you for your inquiry about the {ind_name} Vibe Coding Certification Course.
We will review your inquiry and normally reply within 2 business days.

■ Course of interest: {course}
■ Number of participants: {count}
{_kind_en(data)}
Japan Generative AI Association (JGAIA)
Email: info@jgaia.org
Web: https://www.jgaia.org/en
"""
    return subject, body
