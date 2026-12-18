"""JGAIA バイブコーディング講座 各コース詳細ページの英語版の表（/en/vibe-coding/course-*）。

日本語の表（vibe_coding_courses.COURSES）を deepcopy し、画面に出す文の欄だけ英語で上書きする。
価格・定員の数・色・コード・助成の判定/金額など、文以外は日本語の表（booking で入れた値を含む）から引き継ぐ。
⛔ 価格・助成額をここに書かないこと（出どころは booking の1か所）。
⛔ vibe_coding_courses の view の中から import すること（循環 import を避ける）。
"""
import copy

import vibe_coding_courses as _ja

# 表示用の文（英語）。キーは日本語の表と同じ。
_TEXT = {
    "ga": {
        "title": "Generative AI Basics (1 Day)",
        "subtitle": "From the differences between ChatGPT, Claude and Gemini and when to use each, to applying them at work",
        "duration": "1 day (6 hours)",
        "target": "People new to generative AI, executives and managers",
        "format": "Online (on-site delivery also available; expenses billed separately)",
        "capacity": "20 people",
        "schedule": "10:00–17:00 (1-hour lunch break)",
        "curriculum": [
            ("Generative AI fundamentals", "The differences between ChatGPT, Claude and Gemini and when to use each. Gain an intuitive understanding of how large language models (LLMs) work."),
            ("Introduction to prompt engineering", "How to write effective instructions. Learn three patterns in practice: zero-shot, few-shot and chain of thought."),
            ("Use cases at work", "Drafting, summarizing, translating and data analysis. Build job-ready skills through live demos based on real work scenarios."),
            ("Comparing and choosing AI tools", "Recommended tools by purpose. Learn criteria for choosing the right AI for your company in terms of cost, accuracy and security."),
            ("Security and ethics basics", "Handling confidential information. Cover the three main risks (hallucination, copyright and personal data protection) and how to address them."),
            ("Hands-on: create a prompt to improve your work", "Design and run prompts that solve your own work challenges with AI, refining them with feedback from the instructor."),
        ],
        "outcomes": [
            ("Use the three major AI tools with confidence", "Understand the strengths of ChatGPT, Claude and Gemini and choose the right tool for each task."),
            ("Write prompts that make work 30% more efficient", "Take home prompts you can apply immediately to everyday tasks such as writing reports, summarizing meeting minutes and organizing data."),
            ("Understand AI risks correctly", "Understand the risks of confidential data leaks, hallucination and copyright infringement, and be able to draw up rules for safe AI use."),
        ],
        "faq": [
            ("Is it okay if I have no programming experience?", "Yes. No programming experience is needed at all. Basic computer skills (typing text in a browser) are enough."),
            ("Can I take the course from a company PC?", "Yes. You can join online with the Chrome or Edge browser. If your company’s security policy restricts access to AI tools, please consult us in advance."),
            ("Is there support after the course?", "We provide free email support for questions for 30 days after the course. You will also be invited to a Slack community for graduates."),
            ("What is the procedure for using the subsidy?", "This course is eligible for the Tokyo Shigoto Foundation’s DX Reskilling Subsidy (3/4 of the fee, when a company sends its employees). An advance application through jGrants is required at least one month before the training starts. For details of the procedure and the documents we issue, see /en/subsidy."),
        ],
    },
    "gap": {
        "title": "Generative AI Basics (1 Day, Corporate Small Group)",
        "subtitle": "An introduction to generative AI for companies, with small-group exercises based on your company’s actual work",
        "duration": "1 day (6 hours)",
        "target": "Companies sending employees to training (a subsidy-eligible course)",
        "format": "Online by default (on-site at your office also available; expenses quoted separately)",
        "capacity": "12 people",
        "schedule": "10:00–17:00 (1-hour lunch break)",
        "curriculum": [
            ("Generative AI basics and where it fits in your company", "The differences between ChatGPT, Claude and Gemini and when to use each. Identify where to start in light of your industry and work."),
            ("Prompt design based on your own work", "Using the documents, forms and inquiry texts you actually use, design prompts you can put to work on the spot."),
            ("Department-specific exercises", "Split into groups by role, such as sales, administration and planning, and finish with something you can take back and use right away."),
            ("Drawing up internal usage rules", "Handling confidential information, steps for checking AI output, and prohibited uses. Draft your company’s guidelines on the spot."),
            ("Making it stick", "Why AI falls out of use after training and what to do about it. Plan how to roll it out internally and how to measure the results."),
            ("Presentations and feedback", "Each participant shares the prompts and draft rules they created, and the instructor gives individual feedback."),
        ],
        "outcomes": [
            ("Take home prompts tied directly to your work", "Because the exercises use your company’s actual documents and tasks rather than generic examples, you can use them from the next day."),
            ("Leave with a draft of internal AI usage guidelines", "Complete a draft of rules, including how to handle confidential information and how to check output, during the training."),
            ("A small group where the instructor sees everyone", "Capacity of 12. The instructor gives individual feedback tailored to each participant’s work."),
        ],
        "faq": [
            ("How is this different from GA?", "The core content is the same, but GA-P is a small group of up to 12 and the exercises use your company’s actual work. It is structured for companies to match the cap on subsidy-eligible expenses."),
            ("How much subsidy can be used?", "The Tokyo Shigoto Foundation’s DX Reskilling Subsidy covers 3/4 of the fee, up to ¥75,000. This course is designed to reach exactly that cap, so your actual cost is ¥35,000."),
            ("Can individuals apply?", "Individuals and small businesses should take GA (¥49,800), which has the same content. The subsidy applies only when a company sends its employees."),
            ("Can it be held on-site?", "Yes. Online is the default, but we can also hold it in your company’s meeting room. Venue, equipment, and the instructor’s travel and accommodation costs are quoted separately."),
        ],
    },
    "gb": {
        "title": "Vibe Coding in Practice (1 Day)",
        "subtitle": "Just tell the AI, “Make an app like this.” A hands-on app development experience with no code required",
        "duration": "1 day (6 hours)",
        "target": "Professionals who want to build their own business apps",
        "format": "Online (on-site delivery also available; expenses billed separately)",
        "capacity": "15 people",
        "schedule": "10:00–17:00 (1-hour lunch break)",
        "curriculum": [
            ("What is vibe coding?", "A development approach where you tell the AI, “Make an app like this.” We explain the new software development paradigm proposed by Andrej Karpathy."),
            ("Setting up the development environment", "Set up three tools: Claude Code, Cursor and Bolt.new. We guide you carefully from creating accounts to the first run."),
            ("Building business apps with prompts", "Experience building practical apps such as daily report management, inventory management and customer lists with natural-language instructions alone."),
            ("Design and UI/UX basics", "How to make easy-to-read dashboards. Learn techniques for conveying the three elements of color, layout and font to the AI precisely."),
            ("Introduction to deployment", "How to publish the app you built. Practice free deployment using Railway, Vercel and Render."),
            ("Presentations and feedback", "Participants present the apps they built and receive feedback from the instructor and other participants to clarify points for improvement."),
        ],
        "outcomes": [
            ("Build business apps without code", "Even with zero programming experience, learn to build practical web apps through instructions to AI alone."),
            ("Choose among three development tools", "Understand the features of Claude Code, Cursor and Bolt.new and select the best tool for each purpose."),
            ("Publish your app to the world", "Learn deployment basics and be able to share and publish the app you built via a URL."),
        ],
        "faq": [
            ("Do I need to take Course GA first?", "It is not required, but basic knowledge of generative AI makes things smoother. If you are using AI tools for the first time, we recommend taking Course GA first."),
            ("What kinds of apps can I build?", "Any app that runs in a web browser, such as daily report management, inventory management, customer lists, task management, survey forms and dashboards."),
            ("Do I need my own PC?", "Yes, please bring a laptop. Either Windows or Mac is fine. We will email you the advance setup steps after you apply."),
            ("Can I keep using the app after the course?", "Yes. All apps you build during the course are yours. Apps you deploy can continue to run free of charge after the course."),
        ],
    },
    "gc": {
        "title": "AI Business Automation Master",
        "subtitle": "An intensive five-session evening course. Systematically learn RAG, AI agents and workflow automation",
        "duration": "5 sessions (2.5 hours each), 12.5 hours in total",
        "target": "Working professionals who want to learn AI automation skills while working",
        "format": "Online (Wednesdays 19:00–21:30)",
        "capacity": "30 people",
        "schedule": "Wednesdays 19:00–21:30 (5 sessions)",
        "curriculum": [
            ("Week 1: Deeper prompt design", "Dig into three techniques: system prompts, few-shot and chain of thought. Learn to break complex tasks down to get highly accurate output."),
            ("Week 2: Building a knowledge base with RAG (retrieval-augmented generation)", "A technique for vectorizing internal documents so AI can read them. A hands-on workshop to build an AI assistant specific to your company."),
            ("Week 3: Introduction to AI agents", "Automation linking multiple tools. Learn design patterns for agents in which AI autonomously searches the web, retrieves data and writes reports."),
            ("Week 4: Workflow automation", "Business automation combining Make or Zapier with AI. Build no-code automation pipelines such as email → summary → Slack notification."),
            ("Week 5: Final project and presentations", "Build a prototype that automates part of your own work. Receive feedback from the instructor and participants, and draw up an improvement plan for real-world use."),
        ],
        "outcomes": [
            ("Put internal knowledge to work with AI", "Gain the skills to use RAG to build a knowledge base that AI can consult, drawing on internal manuals, FAQs and meeting minutes."),
            ("Automate business workflows", "Design and build workflows that combine Make or Zapier with AI to automate routine tasks previously done by hand."),
            ("Design AI agents", "Learn basic design patterns for AI agents that link multiple tools and carry out tasks autonomously."),
            ("Build a track record with your final project", "Complete an automation prototype for your own work that you can use for internal proposals or in a career portfolio."),
        ],
        "faq": [
            ("What happens if I miss a session?", "We share a recording of each session by the next day. You can catch up on any missed session from the recording before the next one."),
            ("Are Courses GA and GB prerequisites?", "They are not prerequisites, but you should be able to handle basic generative AI operations (entering prompts and choosing between tools)."),
            ("Is it okay to use my company’s business data?", "We provide sample data for the RAG hands-on session. If you use your own company’s data, please check your internal information security policy and do so at your own responsibility."),
            ("Can the subsidy be used?", "Yes. This course is listed as two training units of 6.25 hours each, which meets the requirement of the Tokyo Shigoto Foundation’s DX Reskilling Subsidy (at least 3 and under 10 hours per training unit). You can apply for a grant for each training unit, and 3/4 of the fee is covered. It applies when a company sends its employees to the training and pays the full fee (company representatives and sole proprietors themselves are not eligible)."),
        ],
    },
    "gd": {
        "title": "AI Security and Governance",
        "subtitle": "A one-day intensive course to understand the risks of using AI correctly and put internal guidelines in place",
        "duration": "1 day (6 hours)",
        "target": "Staff responsible for AI usage rules and information security",
        "format": "Online (on-site delivery also available; expenses billed separately)",
        "capacity": "15 people",
        "schedule": "10:00–17:00 (1-hour lunch break)",
        "curriculum": [
            ("The full picture of generative AI risks", "A systematic explanation of the three main risks (hallucination, information leaks and copyright infringement), with real incidents from Japan and abroad."),
            ("Workshop: drawing up internal AI guidelines", "Draft AI usage rules suited to your industry, size and risk tolerance through group work. Take the template home with you."),
            ("Prompt injection attacks and countermeasures", "A demonstration of attacks that hijack AI behavior with malicious prompts, and of defenses such as input validation and output filtering."),
            ("Complying with the Personal Information Protection Act and the AI Guidelines for Business", "A summary of the key points of the 2024 amendments to the Act on the Protection of Personal Information and METI’s AI Guidelines for Business, with tips on working with your legal department."),
            ("Designing a secure AI architecture", "Design configurations that use AI while protecting confidential data, across three patterns: on-premises, private cloud and via API."),
            ("Incident response exercise", "Simulate AI-related security incidents (such as information leaks or publishing misinformation) and practice the response as a team, from initial response to prevention of recurrence."),
        ],
        "outcomes": [
            ("Draw up internal AI guidelines", "Complete a template of AI usage rules suited to your industry and size that you can use as a proposal to management."),
            ("Assess AI security risks", "Systematically assess risks such as prompt injection, data leaks and hallucination, and decide on countermeasure priorities."),
            ("Build incident response capability", "Learn in practice the initial response, reporting flow and prevention measures for AI-related security incidents."),
        ],
        "faq": [
            ("Can non-engineers understand it?", "Yes. Technical content is explained in plain language. It is easy to follow for non-technical staff such as information security, legal and corporate planning."),
            ("Can the guidelines we draft be used as they are?", "The guidelines created in the workshop are template-based. Please check them for consistency with your work rules and information security policy and customize them as needed."),
            ("Do I need to take Course GA?", "It is not required, but basic hands-on experience with generative AI makes it easier to follow. Having used ChatGPT or similar tools at work is enough."),
            ("Can members of our legal department join?", "We actually recommend it. The guideline workshop produces more effective rules when participants come from several departments, such as legal, IT and corporate planning."),
        ],
    },
    "ge": {
        "title": "AI Creative Design",
        "subtitle": "The cutting edge of AI image, video and audio generation. Learn to create brand assets with AI in one day",
        "duration": "1 day (6 hours)",
        "target": "Staff in design, marketing and public relations",
        "format": "Online (on-site delivery also available; expenses billed separately)",
        "capacity": "15 people",
        "schedule": "10:00–17:00 (1-hour lunch break)",
        "curriculum": [
            ("AI image generation basics", "Compare three tools: GPT-Image, Midjourney and Stable Diffusion. Review the strengths, styles and pricing of each."),
            ("Creating the images you want with prompts", "Techniques for controlling composition, style and color with prompts. Practice using negative prompts, seed values and ControlNet."),
            ("AI video generation", "Try the latest video generation AI, including Sora, Runway and Veo. We demonstrate text-to-video, image-to-video, and editing and extending video."),
            ("AI voice and narration generation", "High-quality voice generation with ElevenLabs and VOICEVOX. Explore multilingual narration, emotion control and voice cloning."),
            ("Workshop: creating brand assets", "Create logos, banners and social media assets with AI, building a consistent visual identity in line with your brand guidelines."),
            ("Copyright and commercial use", "An explanation of copyright and commercial-use rules for AI-generated content. Review the Agency for Cultural Affairs’ guidance and each tool’s terms of use, and learn how to operate safely."),
        ],
        "outcomes": [
            ("Create high-quality visuals with AI", "Master AI generation tools across images, video and audio, and produce professional-level creative assets in a short time."),
            ("Create designs that keep your brand consistent", "Build a workflow for efficiently producing logos, banners and social media assets with AI in line with your brand guidelines."),
            ("Avoid copyright risks", "Understand the legal risks of copyright and commercial use of AI-generated content, and gain criteria for using it safely in business."),
        ],
        "faq": [
            ("Do I need specialist design knowledge?", "No. Because AI tools generate the images, video and audio, you can take part without design skills as long as you can write prompts (instructions)."),
            ("Can I use the images I generate commercially?", "Terms of use differ by tool. The course explains each tool’s conditions for commercial use in detail and how to operate safely."),
            ("Do I need video editing software?", "No. The course uses browser-based AI video generation tools. No local software installation is needed."),
            ("Can I take home the assets I create?", "Yes. You can download and take home all creative assets (images, video and audio) created in the workshop."),
        ],
    },
}


def _subsidy_text_en(c):
    """日本語の subsidy_text（booking が入れる）の英語版。金額は booking が入れた subsidy_net から作る。"""
    net = c.get("subsidy_net")
    if not c.get("subsidy") or net is None:
        return ""
    return "Eligible for the Tokyo DX Reskilling Subsidy: corporate training from ¥{:,} per person net".format(net)


def _build():
    courses = copy.deepcopy(_ja.COURSES)
    for key, c in courses.items():
        c["title_ja"] = _ja.COURSES[key]["title"]   # 送る値（申込の hidden）は日本語のまま
        c.update(copy.deepcopy(_TEXT[key]))
        # booking が入れる単位・税の表示（日本語）を英語に
        c["price_unit"] = " per person"
        c["price_suffix"] = " (tax incl.)"
        c["subsidy_text"] = _subsidy_text_en(c)
        # booking.exam_note()（日本語）＝「受講料に認定試験の受験料が含まれる」旨の注記
        if c.get("exam"):
            c["exam_note"] = "The certification exam fee is included in the course fee."
    return courses


COURSES = _build()
