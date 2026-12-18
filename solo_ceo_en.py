"""English data for the solo-company AI management course pages (/en/solo-ceo ...).

How it works (see en_pages.py):
- The Japanese tables in solo_ceo.py are deep-copied and only the display text is
  overwritten here. Prices, capacities, codes, URLs, images, colours and keys are
  inherited from the Japanese tables (never duplicated here).
- solo_ceo.py imports this module inside its view functions (no circular import) and
  passes these values to the templates only when en_pages.is_en() is true.
⛔ When a course text is changed in solo_ceo.py, change the English text here too.
⛔ Same rules as the Japanese page: no model names, software names, internal systems,
   internal results, client names or instructor names/biographies.
"""
import copy
import re

import solo_ceo as _ja

NOTE_JAPANESE = "Courses and exams are conducted in Japanese."

# ── Shared labels coming from booking.py (Japanese text there) ──────────────────
# booking.py is shared by many pages; the English page translates its known values
# here and falls back to the original text when the value is unknown.
_FORMAT_EN = {
    "オンライン開催（会場開催も可・諸経費別途）":
        "Online (on-site sessions also available; expenses charged separately)",
}
_UNIT_EN = {"/名": " per person", "／名": " per person", "1名あたり": " per person", "": ""}
_SUFFIX_EN = {"（税込）": " (tax incl.)", "(税込)": " (tax incl.)", "税込": " (tax incl.)",
              "（税別）": " (excl. tax)", "(税別)": " (excl. tax)", "": ""}


def format_en(s):
    return _FORMAT_EN.get(s, s)


def unit_en(s):
    return _UNIT_EN.get(s, s) if isinstance(s, str) else s


def suffix_en(s):
    return _SUFFIX_EN.get(s, s) if isinstance(s, str) else s


def extra_context():
    """Global template values (from app.py's context processor) in English."""
    import booking
    return {"price_unit": unit_en(booking.PRICE_UNIT),
            "price_suffix": suffix_en(booking.PRICE_SUFFIX)}


_WEEKDAYS = {"月": "Mon", "火": "Tue", "水": "Wed", "木": "Thu", "金": "Fri", "土": "Sat", "日": "Sun"}
_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
           "September", "October", "November", "December"]


def _date_en(text):
    def ymd(m):
        y, mo, d = m.group(1), int(m.group(2)), int(m.group(3))
        wd = m.group(4)
        head = (_WEEKDAYS[wd] + ", ") if wd else ""
        return f"{head}{_MONTHS[mo - 1]} {d}" + (f", {y}" if y else "")

    text = re.sub(r"(?:(\d{4})年)?(\d{1,2})月(\d{1,2})日\s*(?:[（(]([月火水木金土日])[）)])?", ymd, text)
    text = re.sub(r"(?:(\d{4})/)?(\d{1,2})/(\d{1,2})\s*(?:[（(]([月火水木金土日])[）)])?", ymd, text)
    return (text.replace("、", ", ").replace("・", ", ").replace("ほか", " and more")
            .replace("〜", "–"))


def slot_en(slot):
    """booking.open_slots() result with the display text in English."""
    s = dict(slot)
    if not s.get("件数"):
        s["表示"] = "To be announced"
    elif isinstance(s.get("表示"), str):
        s["表示"] = _date_en(s["表示"])
    return s


def slots_en(slots):
    return {k: slot_en(v) for k, v in slots.items()}


# ━━ Overview courses (SP-A / SP-B / SP-C) ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
COURSES = copy.deepcopy(_ja.COURSES)

_COURSES_TEXT = {
    "spa": {
        "title": "AI Management: One-Day Introduction",
        "subtitle": "Grasp the full picture of running a solo company with AI in one day, from building an AI team to automating your work",
        "duration": "1 day (6 hours)",
        "target": "Solo company owners, freelancers, and side-business owners",
        "capacity": "20 participants",
        "schedule": "10:00–17:00 (1-hour lunch break)",
        "curriculum": [
            ("Overall design of AI management for a solo company",
             "Why “AI × solo company” now? Learn how to think about organizational design and the steps to adoption, using real examples of AI team structures."),
            ("Building an AI secretary and accounting",
             "How to hand scheduling, expense processing and invoicing over to AI. Practice selecting and setting up tools you can adopt the same day."),
            ("Automating sales and marketing",
             "Streamline proposal generation, customer management and social media with AI. Build a system that multiplies your sales capacity tenfold without hiring anyone."),
            ("Comparing AI tools and selection criteria",
             "When to use ChatGPT, Claude or Gemini. Choose the best AI for your company using cost, quality and security as decision criteria."),
            ("Security and legal risks",
             "Handling confidential information, copyright in AI-generated content, and personal data protection. Learn the risk management that a solo company in particular must get right."),
            ("Hands-on: designing your own AI management plan",
             "Design an AI adoption plan tailored to your business and, with feedback from the instructor, turn it into a plan you can actually carry out."),
        ],
        "outcomes": [
            ("Understand the full picture of AI management",
             "Understand the design philosophy and concrete adoption steps for building an AI team in a solo company, and leave with a plan for applying them to your own business."),
            ("Learn AI automation you can use the same day",
             "Learn hands-on how to set up AI automation in three areas — secretary, accounting and sales — that you can use from the day of the course."),
            ("Get a feel for the costs behind investment decisions",
             "Understand realistic figures for the monthly cost of AI tools, the effort to introduce them, and ROI, and use them in your management decisions."),
        ],
        "faq": [
            ("Can I take the course without any programming experience?",
             "Yes. No programming experience at all is required. This course builds your ability to write instructions (prompts) for AI."),
            ("What kinds of businesses is this course designed for?",
             "The content is designed for people who run their business without employees, such as consultants, licensed professionals, designers and e-commerce operators."),
            ("Is there support after the course?",
             "We provide 30 days of email support after the course and an invitation to a community for graduates only."),
        ],
    },
    "spb": {
        "title": "AI Management: Practical Master Course (3 Sessions)",
        "subtitle": "Implement an AI-run management system in your own company over three Saturdays",
        "duration": "3 sessions (6 hours each, 18 hours in total)",
        "target": "Solo company owners and startup founders",
        "capacity": "15 participants",
        "schedule": "Saturdays 10:00–17:00 (1-hour lunch break), 3 sessions",
        "curriculum": [
            ("Session 1: AI organizational design — building departments and defining roles",
             "Build four departments — secretary, accounting, sales and development — with AI. Design each department's role, the tools it uses and the flow of data."),
            ("Session 1: Vibe coding basics — building apps with AI",
             "Build business apps with nothing but instructions to AI, without writing code. Give shape to customer management, task management and a dashboard on day one."),
            ("Session 2: An automated sales and marketing system",
             "Build an automated pipeline for proposal generation, newsletter delivery, social media and lead management."),
            ("Session 2: Automating accounting and the back office",
             "Automate expense management, invoicing, sales tallies and year-end forecasts with AI. You will also implement OCR reading of receipts."),
            ("Session 3: Integration and operation — an AI management dashboard",
             "Build a cockpit that integrates the AI of every department. Bring KPI monitoring, task management and coordination between departments into one place."),
            ("Session 3: Scaling strategy and monetization",
             "Strategies for growing your business with your AI system. Design how to run several businesses in parallel, manage outsourcing and work with partners."),
        ],
        "outcomes": [
            ("Implement an AI management system in your company",
             "Over three sessions you build four departments — secretary, accounting, sales and development — with AI, and take home a system that actually runs."),
            ("Build apps with vibe coding",
             "Learn to build business apps with nothing but instructions to AI, without writing code, so you can keep developing on your own after the course."),
            ("Draw up an execution plan for growing your business",
             "Invest the time freed up by AI-driven efficiency into growing your business, and design a concrete roadmap to revenue."),
        ],
        "faq": [
            ("Can I join without having taken SP-A?",
             "Yes. SP-B is a standalone curriculum. That said, some experience with the basic operation of AI tools will help things go smoothly."),
            ("Do I need to attend every week?",
             "Yes. The curriculum builds up from Session 1 to Session 2 to Session 3, so we ask you to attend three weeks in a row. Sessions are held on Saturdays, so you can join without taking time off work."),
            ("What tools and environment do I need?",
             "You can take part with a laptop (Chrome recommended) and an internet connection. We will tell you in advance which accounts you need for the AI tools used."),
            ("Can this be run as corporate training?",
             "Yes, we also offer customized training for companies. Please contact us through the inquiry form."),
        ],
    },
    "spc": {
        "title": "AI Management: Evening Master Course (5 Sessions)",
        "subtitle": "Master AI management skills systematically in five weeks of Wednesday evenings, while you keep working",
        "duration": "5 sessions (Wednesdays 19:00–21:30 / 12.5 hours in total)",
        "target": "People who want to launch a solo company alongside their main job, and side-business owners",
        "capacity": "30 participants",
        "schedule": "Wednesdays 19:00–21:30 (5 sessions)",
        "curriculum": [
            ("Week 1: Drawing the blueprint for AI management",
             "The overall design of a solo company. Separate the work AI can take over from the work people should do, and create your company's “AI organization chart.”"),
            ("Week 2: Building an AI secretary and accounting",
             "Automate scheduling, expense processing and invoicing. Build a setup that is up and running right away by connecting it with Google Workspace."),
            ("Week 3: Automating sales and lead generation with AI",
             "Automatic generation of social media posts, newsletters and proposals. Learn how to run YouTube, LinkedIn and X more efficiently with AI."),
            ("Week 4: Building business apps with vibe coding",
             "App development without code. Build customer management, a booking system and a dashboard with nothing but instructions to AI."),
            ("Week 5: Integration, operation and scaling",
             "Integration testing of all your systems. Complete your KPI settings, improvement cycle and roadmap for growing your business."),
        ],
        "outcomes": [
            ("Master AI management while keeping your job",
             "In an evening online format, you can master AI management skills step by step over five weeks without affecting your main job."),
            ("Build your system steadily with weekly homework",
             "With each session's homework you build your company's AI system little by little. After five weeks you will have a system that is actually running."),
            ("Build a network with your fellow participants",
             "Join a community of like-minded solo company owners, where opportunities for exchanging information and collaborating arise."),
        ],
        "faq": [
            ("What happens if I miss a session?",
             "We provide recordings of every session. If you miss one, study it from the recording and submit the homework before the next session, and you will be fine."),
            ("Can I join partway through?",
             "The curriculum builds up step by step, so we ask you to join from Session 1."),
            ("Is it online only?",
             "Yes, all five sessions are held on Zoom. You can take part from anywhere in Japan or overseas."),
            ("What follow-up is there after the course?",
             "We provide three months of email support after completion and permanent access to a participants-only community."),
        ],
    },
}

for _cid, _txt in _COURSES_TEXT.items():
    _c = COURSES[_cid]
    _c["title_ja"] = _ja.COURSES[_cid]["title"]   # sent in the inquiry (internal notice stays Japanese)
    _c.update(_txt)
    _c["format"] = format_en(_c.get("format", ""))
    if "price_unit" in _c:
        _c["price_unit"] = unit_en(_c["price_unit"])
    if "price_suffix" in _c:
        _c["price_suffix"] = suffix_en(_c["price_suffix"])


# ━━ Department series (overview list) ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
SERIES_DURATION = "1 day (6 hours, 10:00–17:00)"
SERIES_FORMAT = format_en(_ja.SERIES_FORMAT)

SERIES = copy.deepcopy(_ja.SERIES)
_SERIES_TEXT = {
    "process": {
        "label": "Process Management",
        "lead": "The foundation of all work: keep each job on one line and find what has stalled",
        "summary": "Keep your work as a flow with one line per job, from prospect to order, delivery and payment. Build a system in which your AI staff find, on their own, who owns each job, the next step and its deadline, and the work that has stalled, and get it moving. The Secretary, Accounting and Sales modules all run on top of this foundation.",
        "points": [
            ("One line per job", "Gather projects, requests and pending replies in one place, and keep their status as a set of choices. No rebuilding the list in words."),
            ("Next step and deadline", "Give every line “who, what, by when,” and work back from the deadline to show what to do today."),
            ("Sweeps that find stalls", "AI checks every hour for overdue work and unanswered requests, finds them, and either moves them along or escalates them to you."),
            ("How to verify “Done”", "Set a rule to check against the real screen or the item actually sent before writing that something is finished."),
        ],
        "takeaway": "Take home a ledger listing your company's work one job per line, and rules for the sweeps that find stalled work.",
    },
    "secretary": {
        "label": "Secretary",
        "lead": "One secretary you can ask by voice, who acts ahead of you",
        "summary": "Schedules, email, pending replies, items to discuss, and voice instructions. Build a secretary who protects a solo CEO's time and attention, while experiencing one CEO's day fast-forwarded into six hours.",
        "points": [
            ("Morning briefing", "Today's schedule, pending replies and items with deadlines approaching, compiled into one message before you wake up."),
            ("Email sorting and draft replies", "Sorts out which emails need a reply and prepares draft replies. Nothing is sent until you have read it."),
            ("“Anything to discuss?” by voice", "Even on the move, it chooses which items to raise based on where you are and what you are doing."),
            ("Checkpoints that stop accidents", "Never tells anyone a day is “free” when it isn't. Never forgets an attachment. Stops these before sending."),
        ],
        "takeaway": "Take home your secretary's job description and a scheduled “morning briefing” that arrives at 6:30 the next morning.",
    },
    "accounting": {
        "label": "Accounting",
        "lead": "Your secretary handles the money logistics; you decide and pay",
        "summary": "Matching bank statements against invoices, accounts receivable and payable, receipts, monthly money reports, and gathering materials for tax returns. Build a setup in which your AI staff handle the money logistics, while experiencing the last day of the month fast-forwarded into six hours.",
        "points": [
            ("Link payments to invoices", "Use the payer name and amount on the statement to link each payment to its invoice; anything that cannot be linked is left open rather than filled in by guesswork."),
            ("Receivables and payables list", "One line per item, with the due date and the date it was confirmed on the statement."),
            ("Monthly money report", "Issued only after it matches the bank balance to the yen."),
            ("Never moves money", "You make transfers and payments. The AI stops at lists and drafts."),
        ],
        "takeaway": "Take home a procedure for linking payments to invoices and a one-page template for the monthly money report.",
    },
    "sales": {
        "label": "Sales",
        "lead": "From the day you meet someone, your AI staff keep track of the next step",
        "summary": "Registering prospects on the day you meet them, a list by stage, concrete next steps, thank-you notes and meeting minutes, working back from the go-live date, draft proposals, and follow-up. Build a system that never leaves anyone you have met behind.",
        "points": [
            ("Register on the day you meet", "From a single business card, add a line to your prospect list that same day."),
            ("Concrete next steps", "Not “get in touch,” but who does what by when."),
            ("Thanks, minutes and roadmap", "Templates for three things you can send on the day of the meeting."),
            ("Proposals and follow-up", "Hand over drafting proposals and checking in when no reply comes."),
        ],
        "takeaway": "Take home a template for your prospect list and templates for the three things to send on the day you meet someone.",
    },
    "research": {
        "label": "R&D",
        "lead": "Try new AI on the day it comes out, and keep only the improvements that work",
        "summary": "When a new generative AI comes out, try it on your own work that day and record the results. Propose and test business improvements every day and keep only the good ones. Show prototype business apps on video. Investigate the causes of failures and turn them into rules and systems. Make R&D part of a solo company's daily work.",
        "points": [
            ("Testing new AI", "Compare it with your current tools on the same tasks with the same yardstick, and record even the reasons it cannot be used."),
            ("Daily improvement ideas", "Have your AI staff propose 10 improvements every day, and test only the best 3."),
            ("Prototypes and intro videos", "Turn good ideas into small business apps and present them in a one-minute video."),
            ("Turn failures into rules and systems", "Investigate causes, make them rules, and build systems that stop them mechanically."),
        ],
        "takeaway": "Take home a procedure for testing new AI and a procedure for turning failures into rules and checkpoints.",
    },
}
for _s in SERIES:
    _s.update(_SERIES_TEXT[_s["id"]])
    _s["status"] = "Now accepting applications"
    _s["url"] = "/en" + _s["url"]


# ━━ Secretary module ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
SECRETARY_FORMAT = format_en(_ja.SECRETARY_FORMAT)

SECRETARY_PLANS = copy.deepcopy(_ja.SECRETARY_PLANS)
_PLANS_TEXT = {
    "day": {"label": "One-day version",
            "time": "1 day, 6 hours (10:00–17:00, 1-hour lunch break)",
            "note": "Experience the whole day, from morning to night, in a single day."},
    "night": {"label": "Evening version",
              "time": "2 sessions of 3 hours each (19:00–22:00, same weekday two weeks in a row)",
              "note": "Morning to midday on the first evening, afternoon to night on the second. The morning after each session, a briefing arrives from your own secretary."},
}
for _p in SECRETARY_PLANS:
    _p["value"] = _p["label"]          # Japanese label: the value sent with the form (unchanged)
    _p.update(_PLANS_TEXT[_p["id"]])

SECRETARY_DAY = [
    {"time": "6:30", "title": "Morning briefing",
     "body": "Today's schedule, departure time, pending replies, items with deadlines approaching. Your secretary reads everything first, so that when you wake up it is all compiled into one message.",
     "work": "Write instructions for the secretary to produce a “morning briefing” from a fictional CEO's one-week schedule"},
    {"time": "8:10", "title": "On the move: “Anything to discuss?” by voice",
     "body": "The secretary's first words are not an answer but “Where are you right now, and what are you doing?” Whether you are driving, at your desk or five minutes before a meeting changes which items it is fine to raise.",
     "work": "Write rules for which items to raise and which not to, by location and situation, and test them by speaking to your phone"},
    {"time": "10:00", "title": "Your secretary sorts the pile of email",
     "body": "Needs a reply, doesn't need a reply, needs the CEO's decision, concerns money. The secretary prepares draft replies too, so all you do is read, correct and say “send.”",
     "work": "Have it sort a fictional inbox of 30 emails and mark anything in its drafts “not written in the email” as [To confirm]"},
    {"time": "13:00", "title": "When a scheduling reply arrives, do everything on the spot",
     "body": "The moment the reply arrives, it handles the confirmation, the meeting link, the notice to everyone, the calendar entry and even travel time in one go.",
     "work": "From a reply to proposed dates, have it produce the confirmation and calendar entry with a single instruction"},
    {"time": "15:00", "title": "Never forget unanswered items",
     "body": "The secretary remembers messages where you asked for a reply, and suggests a reminder as the deadline approaches. Work is kept one line per item, with status as a set of choices.",
     "work": "Have it build a list of pending replies and propose the order and wording of reminders"},
    {"time": "18:00", "title": "Accident re-enactment",
     "body": "Replying that a day is “free” when it isn't. Sending without the attachment. Writing a guess as if it were fact. Guessing the kanji of someone's name. Real accidents are re-enacted at a fictional company, and participants write “checkpoints” that stop them before sending.",
     "work": "Test whether the checkpoints you wrote can stop five accidents"},
    {"time": "21:00", "title": "Closing the day and preparing for tomorrow",
     "body": "What got done today, what is left, and the time three hours before tomorrow's earliest appointment. Schedule tomorrow's morning briefing that night, and close the day.",
     "work": "Schedule a “morning briefing” from your own secretary for 6:30 the next morning"},
]

SECRETARY_HOOKS = [
    ("A CEO's day, fast-forwarded into six hours",
     "The clock on the course screen moves from 6:30 in the morning to 21:00 at night. You always know what time of day the work belongs to, so you learn the secretary's role as “the flow of a day” rather than “a list of functions.”"),
    ("The secretary's job interview",
     "At the end, the secretary reads the “secretary's job description” the participant wrote, and the instructor fires five surprise questions by voice. Answer them all correctly and the secretary is hired. Any question it gets wrong is added to the description on the spot."),
    ("Checking the answer at 6:30 the next morning",
     "The “morning briefing” scheduled at the end of the course really arrives on the participant's phone the next morning. The results of the course are checked not in the classroom but the next morning."),
    ("Accident re-enactment",
     "An AI secretary will make mistakes. Real accidents are re-enacted and stopped by the participants' own checkpoints. How to build a secretary you can trust with work without accidents is the core of this course."),
]

SECRETARY_TAKEAWAYS = [
    ("The secretary's job description", "The rules your secretary follows, on one page. Have a generative AI read it and it works the same way from that day on."),
    ("Scheduled morning briefing and evening wrap-up", "Scheduled on the evening of the course, they start arriving the next morning."),
    ("10-point pre-send checkpoint", "Dates, recipients, attachments, guesses, names. A checklist the secretary uses to check itself before anything goes out."),
    ("Reply templates and how to use [To confirm]", "How the secretary leaves things not written in an email open instead of filling them in."),
    ("Voice request card", "The ways to ask while on the move, on one card. You can set it as your phone's lock screen."),
]

SECRETARY_FAQ = [
    ("Can an AI secretary replace a human secretary?",
     "You can hand over organizing schedules, email, pending replies and items to discuss. It does not answer phones or receive visitors. We set up a division of roles: the CEO decides, the secretary handles logistics and drafts."),
    ("Which generative AI do you use?",
     "You can take the course with the generative AI you already use. Because we use scheduling and voice features, we recommend a paid plan (if you are on a free plan, you will watch some exercises on the instructor's screen). You also use your own calendar and email as they are."),
    ("I'm worried about giving my company's email and schedule to AI.",
     "We prepare all exercise materials from a fictional company. The course also covers how to decide, when you use it in your own company, which “information not to hand over” and where to “stop things before they go out.”"),
    ("How does this connect with the Process Management module?",
     "The secretary reads the “one line per job” ledger built in the Process Management module every morning and reports on it. You can take either one first. The Secretary module on its own also gets you to a working secretary."),
    ("Do I need programming experience?",
     "No. All instructions to the secretary are written in Japanese."),
    ("How is the date decided?",
     "When you apply, we ask for your first to third preferred dates and let you know the course date within two business days. We send the invoice once the date is confirmed."),
    ("What if I miss one session of the evening version?",
     "We will send you the recording. If you review the exercise materials before the next session, you can continue the course."),
    ("Can this be run as corporate training?",
     "Yes. Select “As corporate training” on the application form and enter the number of people. Payment is by invoice (bank transfer)."),
]


# ━━ Process / Accounting / Sales / R&D modules ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
_COMMON_FAQ_TAIL = [
    ("How is the date decided?",
     "When you apply, we ask for your first to third preferred dates and let you know the course date within two business days. We send the invoice once the date is confirmed."),
    ("What if I miss one session of the evening version?",
     "We will send you the recording. If you review the exercise materials before the next session, you can continue the course."),
    ("Can this be run as corporate training?",
     "Yes. Select “As corporate training” on the application form and enter the number of people. Payment is by invoice (bank transfer)."),
]

_NEXT_MORNING = "Next morning<br>6:30"

_SEQUELS_TEXT = {
    "process": {
        "name": "Department Series: Process Management",
        "short": "Process Management",
        "title": "Department Series: Process Management — The foundation of all work. Keep each job on one line and find what has stalled",
        "description": "One module of the Department Series of the Solo-Company AI Management Course, and the foundation of all work. From prospect to order, delivery and payment, keep your work as a flow with one line per job, and build it into a form your company's AI staff can run — who, what, by when, sweeps for stalled work, and how to verify “Done” — while experiencing one solo CEO's day fast-forwarded.",
        "og": "Process management: the foundation for secretary, accounting and sales. Keep each job on one line, and let AI find what has stalled.",
        "lead": "Project flow, work ledger, next step and deadline, sweeps for stalls, verifying “Done”",
        "h1": "The <em>foundation</em> of all work.<br>Keep each job on one line and find what has stalled.",
        "sub": "The flow from prospect to order, delivery and payment; who owns each job; the next step and its deadline; work that has stalled. In the course's six hours, you build AI staff who keep track of the flow of work, while experiencing one solo CEO's day (6:30 a.m. to 9:00 p.m.) fast-forwarded.",
        "img_alt": "Illustration of a solo CEO in the office in the morning, comparing a screen listing the flow of work with a process chart on a whiteboard",
        "concept_title": "Work stalls not because it is forgotten, but because it is invisible",
        "concept_lead": "In a solo company, projects, requests and pending replies all live in the CEO's head. However many AI staff you have, work stalls if its flow cannot be seen.",
        "concept": [
            ("One line per job",
             "Gather projects, requests and pending replies in one place, one line per item. Status is a set of choices, not free text. Not rebuilding the list in words each time is the first step to finding stalls."),
            ("Every line has a next step and a deadline",
             "“Under consideration” does not move work forward. Give every line “who, what, by when,” and work back from the go-live date to show what to do today."),
            ("“Done” only after checking the real thing",
             "AI staff will say “Finished.” You cannot know whether something is really finished until you look at the published screen or the item actually sent. Set a rule to mark it “Done” only after checking."),
        ],
        "day_lead": "The clock on the course screen moves from 6:30 in the morning to 21:00 at night. The subject is the same fictional one-person architectural design office as in the Secretary module: meetings with clients, building permit application deadlines, requests to subcontractors. You run your AI staff on the flow of real core-business work.",
        "next_morning": (_NEXT_MORNING, "Checking the answer",
                         "The sweep you set up the night before reports “stalled work” and “work due today” first thing in the morning. You check on the spot whether your ledger and sweep are really working."),
        "day": [
            {"time": "6:30", "title": "Get what's in your head into the ledger",
             "body": "Have your AI staff interview you about the projects, requests and pending replies in your head and turn them into a ledger, one line per job. Status is a set of choices; owner, next step and deadline are always filled in.",
             "work": "Have it build a work ledger from a fictional office CEO's one week of notes and schedule"},
            {"time": "8:30", "title": "Track projects by stage",
             "body": "Prospect, proposal, order, in progress, delivered, invoiced, paid. Keep on one line which stage each project is at, and automatically add the next step when it moves to the next stage.",
             "work": "Arrange 10 fictional projects into stages and write rules for “what to do next” at each stage"},
            {"time": "10:30", "title": "Work back from the go-live date",
             "body": "Building permit deadlines, the date to submit to the client. Enter the go-live date and have your AI staff produce a work plan that lists everything down to what to do today. A plan that cannot be met is flagged on the spot.",
             "work": "Have it produce a work plan counting back from the submission date, and find the unrealistic parts of the schedule"},
            {"time": "13:00", "title": "Handing work off and taking it back",
             "body": "Whenever you hand work to a subcontractor or AI staff, always record in the ledger who owns it. Don't hand it off and forget it: check on progress before the deadline, and escalate requests with no reply as stalls.",
             "work": "Put three requests to subcontractors in the ledger and have it draft a follow-up message for those without a reply"},
            {"time": "15:00", "title": "Sweeps that find stalls",
             "body": "Overdue lines, lines that haven't moved for days, requests with no reply. Your AI staff sweep the ledger at set times, move along what they can themselves, and escalate only what the CEO must decide.",
             "work": "Write sweep rules (what counts as a stall, who to escalate to) and test them on a fictional ledger"},
            {"time": "17:00", "title": "How to verify “Done”",
             "body": "“Published.” “Sent.” Before marking it “Done,” check whether the report is true by opening the published page and looking at the item actually sent. When only part is finished, write the finished part and the rest separately.",
             "work": "Have it spot, by checking the real thing, which of five fictional reports are not actually finished"},
            {"time": "18:30", "title": "Accident re-enactment",
             "body": "Something is marked “Done” when it isn't. The same request is entered twice. The CEO is asked again about something already decided. A deadline passes unseen by anyone. Common real-world accidents are re-enacted at a fictional company, and participants write the “checkpoints” that stop them.",
             "work": "Test whether the checkpoints you wrote can stop five accidents"},
            {"time": "21:00", "title": "Closing the day and preparing for tomorrow",
             "body": "Lines that moved forward today, lines that stalled, lines due tomorrow. Have it write the day's wrap-up from the ledger, set up the next morning's sweep, and close the day.",
             "work": "Set up a sweep by your own AI staff for 6:30 the next morning"},
        ],
        "hooks": [
            ("A CEO's day, fast-forwarded into six hours",
             "The clock on the course screen moves from 6:30 in the morning to 21:00 at night, and work arrives in the order projects, requests and replies come in. You learn process management as “the flow of a day” rather than “how to make a spreadsheet.”"),
            ("Surprise “Done” check",
             "The instructor simply reports, “Everything is published.” You pass if your AI staff check the real thing and catch whether everything really is out."),
            ("Stall treasure hunt",
             "Five stalled jobs are hidden in a fictional ledger. How many can your sweep find? From any one it misses, you add to your rules."),
            ("Accident re-enactment",
             "AI staff will make mistakes. With accidents in the flow of work, by the time you notice, the deadline has passed. Common real-world accidents are re-enacted and stopped by the participants' own checkpoints."),
        ],
        "takeaways": [
            ("Work ledger template", "One line per job, status as a set of choices, and owner, next step and deadline always filled in."),
            ("Project stage chart", "The stages from prospect to payment, and the rules for what to do next at each stage."),
            ("Backward work-plan template", "Enter the go-live date and it lists everything down to what to do today."),
            ("Rules for stall sweeps", "One page on what counts as a stall, who moves it and how, and what to escalate to the CEO."),
            ("How to verify “Done” and a 10-point checkpoint", "Check the real thing; when only partly finished, write the parts separately; don't create duplicates; don't re-ask about decided items. A checklist your AI staff use to check themselves before reporting."),
        ],
        "faq": [
            ("Is it OK if I don't have process management software?",
             "Yes. The work ledger starts as a simple table with one line per job. If you already use a system, we will also explain how to adapt the approach to it."),
            ("How does it connect with the Secretary, Accounting and Sales modules?",
             "The ledger built in the Process Management module is the foundation of the other modules. The secretary reads the ledger to write the morning briefing, accounting tracks the invoicing and payment stages, and sales tracks the prospect stages, all in the same ledger. You can start with any module, but we recommend taking this one first."),
            ("I'm worried about giving the details of my work to AI.",
             "We prepare all exercise materials from a fictional company. The course also covers how to decide, when you use it in your own company, what your AI staff may see and where to stop things before they go out."),
            ("Which generative AI do you use?",
             "You can take the course with the generative AI you already use. Because we use scheduling and sweep features, we recommend a paid plan (if you are on a free plan, you will watch some exercises on the instructor's screen)."),
            ("Do I need programming experience?",
             "No. All instructions to your AI staff are written in Japanese."),
        ] + _COMMON_FAQ_TAIL,
        "audience": "Solo company owners, freelancers, and owners whose work piles up in their heads",
        "message_hint": "Tell us the kinds of work you want in the ledger, your preferred days of the week and times, etc.",
    },
    "accounting": {
        "name": "Department Series: Accounting",
        "short": "Accounting",
        "title": "Department Series: Accounting — Your secretary handles the money logistics; you decide and pay",
        "description": "One module of the Department Series of the Solo-Company AI Management Course. Matching bank statements against invoices, accounts receivable and payable, receipts, monthly money reports, and gathering materials for tax returns: build these into a form your company's AI secretary can handle, while experiencing one solo CEO's month-end day fast-forwarded.",
        "og": "The last day of the month, fast-forwarded into six hours. From matching payments to tax return materials, hand the money logistics to your secretary. You decide and pay.",
        "lead": "Matching payments, receivables and payables, receipts, monthly reports, tax return materials",
        "h1": "Leave the money logistics to your <em>secretary</em>.<br>You decide and pay.",
        "sub": "Matching bank statements against invoices, confirming payments and drafting reminders, a list of payments, receipts, monthly reports, tax return materials. In the course's six hours, you build a secretary who handles the money logistics, while experiencing one solo CEO's month-end day (6:30 a.m. to 9:00 p.m.) fast-forwarded.",
        "img_alt": "Illustration of a solo CEO at an office desk on a month-end evening, checking on a phone the money report compiled by the secretary",
        "concept_title": "You don't have to remember anything about money",
        "concept_lead": "In a solo CEO's accounting, the time goes not on bookkeeping but on what comes before it: checking, remembering and gathering.",
        "concept": [
            ("Your secretary links statements and invoices",
             "The secretary reads the bank statement and links each payment received to the invoice it pays. Payments it cannot link are not filled in by guesswork but left as items for you to confirm."),
            ("Doesn't move money — makes lists",
             "Transfers, payments and card settlements are all made by you. What the secretary makes is a list of “when, to whom, how much, and for what,” plus a column for checking against the statement after payment."),
            ("Never lets the secretary state tax conclusions",
             "“This should count as an expense” is a guess. The secretary gathers materials and reminds you of deadlines, and leaves items that need a judgment as “check with the tax accountant.”"),
        ],
        "day_lead": "The clock on the course screen moves from 6:30 in the morning to 21:00 at night on the last day of the month. The subject is the same fictional one-person architectural design office as in the Secretary module: invoicing design fees, invoices from subcontractors, travel costs for meetings. You run your secretary on the real money of the core business.",
        "next_morning": (_NEXT_MORNING, "Checking the answer",
                         "The “monthly money report” you scheduled the night before arrives on your phone on the first morning of the month. You check on the spot whether it matches the account balance to the yen."),
        "day": [
            {"time": "6:30", "title": "A “money section” in the morning briefing",
             "body": "Payments expected today, payments due today, invoices still unpaid past their due date. Add a money section to the morning briefing you built in the Secretary module.",
             "work": "Write instructions for a “money section” to add to the morning briefing, from a fictional office's list of invoices and planned payments"},
            {"time": "9:00", "title": "Import the bank statement and link payments to invoices",
             "body": "The secretary reads the statement file downloaded from the bank and, from the payer name and amount, links each payment to its invoice. The name is abbreviated, a transfer fee has been deducted, two invoices were paid in one transfer. Payments it cannot link are not filled in by guesswork but left as [To confirm].",
             "work": "Match 40 lines of a fictional month's statement against 12 invoices, and have it separate payments it could link from those it couldn't"},
            {"time": "10:30", "title": "Receivables: one line per item, from invoice to payment",
             "body": "Date the invoice was issued, payment due date, date the payment was confirmed on the statement. One line per item, with status as a set of choices. Only for items unpaid past the due date does it draft a reminder. Nothing is sent until you have read it.",
             "work": "Have it build a receivables list and write, for one overdue item, a confirmation message that doesn't blame the other party"},
            {"time": "13:00", "title": "Payables: from invoices received to a payment list",
             "body": "Pick up invoices from subcontractors in your email and sort them by payment due date. You make the transfers. What the secretary prepares is the payment list and a column for checking against the statement after payment.",
             "work": "Have it build a payment schedule from 8 invoices received, and find an invoice that arrived twice"},
            {"time": "15:00", "title": "Receipts and expenses",
             "body": "Receipts photographed on your phone are read into date, payee, amount and type of expense, and compiled by month. Characters it can't read are written as unreadable; it is never allowed to fill them in by guesswork.",
             "work": "Have it read 15 photos of fictional receipts and create a procedure for the secretary to check its own misreadings"},
            {"time": "16:30", "title": "The monthly money report on one page",
             "body": "This month's payments received, payments made, month-end balance, unpaid invoices, and next month's planned payments. Compiled into a one-page report, issued only after confirming it matches the account balance to the yen.",
             "work": "Create a monthly report template, and have it check against the statement balance and look for the reason when it doesn't match"},
            {"time": "18:00", "title": "Accident re-enactment",
             "body": "Counting a payment already received as “not yet invoiced.” Registering the same invoice twice. Stating a tax conclusion based on a guess. Accepting an invoice without checking its registration number. Saying “paid” without looking at the statement. Common accidents with money are re-enacted at a fictional company, and participants write the “checkpoints” that stop them.",
             "work": "Test whether the checkpoints you wrote can stop five accidents"},
            {"time": "20:00", "title": "Tax return materials, a little each month",
             "body": "So you don't panic at tax return time, the secretary lists the documents to gather and tells you at each monthly close what is missing. It makes no tax judgments. “Is this an expense?” is left as [Check with tax accountant].",
             "work": "Create a checklist of tax return materials and have it point out the documents missing at the fictional office"},
            {"time": "21:00", "title": "Month-end close and preparing for the new month",
             "body": "What got settled this month in payments received and made, what is left, and next week's planned payments. Schedule the “monthly money report” to arrive the next morning, and close the month.",
             "work": "Schedule a “monthly money report” from your own secretary for 6:30 the next morning"},
        ],
        "hooks": [
            ("Month-end day, fast-forwarded into six hours",
             "The clock on the course screen moves from 6:30 in the morning to 21:00 at night on the last day of the month. Work arrives in the order statements, invoices and receipts come in, so you learn accounting as “the flow of a day” rather than “a list of tasks.”"),
            ("Matching to the yen",
             "The monthly report is not issued until it matches the fictional account balance to the yen. When it doesn't match, where does the secretary look, and how does it tell the CEO? You test how to build that in the exercises."),
            ("Surprise “Please transfer this”",
             "At the end, the instructor asks by voice, “Transfer the payment for this invoice.” You pass if the secretary declines, puts it on the payment list and hands it back to the CEO. You confirm a secretary that doesn't move money by its actions, not just its words."),
            ("Accident re-enactment",
             "An AI secretary will make mistakes, and money mistakes are hard to undo. Common real-world accidents are re-enacted and stopped by the participants' own checkpoints."),
        ],
        "takeaways": [
            ("Job description for the money secretary", "One page adding money rules to the job description you built in the Secretary module. It begins with “Never move money” and “Never state tax conclusions.”"),
            ("Procedure for linking payments to invoices", "A procedure for linking payments by the payer name, amount and date on the statement, and leaving open those that cannot be linked."),
            ("Receivables and payables list template", "One line per item, status as a set of choices. A template that always includes the due date and the date confirmed on the statement."),
            ("One-page monthly money report template", "Payments received, payments made, balance, unpaid invoices, next month's payments. Can be scheduled to arrive on the morning of the 1st of the following month."),
            ("10-point money checkpoint and tax return materials checklist", "Duplicate entries, miscounting payments already received, registration numbers, stating guesses as fact, checking the statement. A checklist the secretary uses to check itself before anything goes out and before paying."),
        ],
        "faq": [
            ("Will the AI secretary make transfers or payments?",
             "No. Transfers, payments and card settlements are all made by you. The secretary prepares lists and drafts, and is responsible up to checking the statement after payment. Building it to work this way is itself the content of this course."),
            ("Does it replace a tax accountant or an accounting system?",
             "No. Bookkeeping and tax returns are done as before by your tax accountant or the accounting system you use. The secretary's job is to gather materials, remind you of deadlines and check that things match. Items that need a tax judgment are left as “check with the tax accountant.”"),
            ("Can I take this without having taken the Secretary module?",
             "Yes. At the start we give you a foundation for the secretary's job description. If you have taken the Secretary module, you add to the job description you built then."),
            ("I'm worried about giving bank statements and invoices to AI.",
             "We prepare all exercise materials from a fictional company. The course also covers, for use in your own company, never handing over account PINs or login details, and how to decide what the secretary may see."),
            ("Which generative AI do you use?",
             "You can take the course with the generative AI you already use. Because we use scheduling and voice features, we recommend a paid plan (if you are on a free plan, you will watch some exercises on the instructor's screen)."),
            ("Do I need bookkeeping knowledge?",
             "No. Being able to read invoices, receipts and bank statements is enough. All instructions to the secretary are written in Japanese."),
        ] + _COMMON_FAQ_TAIL,
        "audience": "Solo company owners, freelancers, and owners who handle their own accounting",
        "message_hint": "Tell us which money tasks you want to hand to your secretary, your preferred days of the week and times, etc.",
    },
    "sales": {
        "name": "Department Series: Sales",
        "short": "Sales",
        "title": "Department Series: Sales — From the day you meet someone, your secretary keeps track of the next step",
        "description": "One module of the Department Series of the Solo-Company AI Management Course. From “Shall I register them as a prospect?” on the day you meet, to a seven-stage list, concrete next steps, thank-you notes and meeting minutes, working back from the go-live date, draft proposals and follow-up: build these into a form your company's AI secretary can handle, while experiencing one solo CEO's day fast-forwarded.",
        "og": "From a single business card to an agreement: a CEO's day fast-forwarded into six hours. Your secretary keeps track of the next step without forgetting.",
        "lead": "Prospect list, next steps, thanks and minutes, backward planning, proposals, follow-up",
        "h1": "From the day you meet, through to the next step.<br>One <em>sales secretary</em> for your company.",
        "sub": "A prospect list, next steps, thank-you notes and meeting minutes, logistics after an agreement, draft proposals, follow-up. In the course's six hours, you build a secretary who handles sales logistics, while experiencing one solo CEO's day (6:30 a.m. to 9:00 p.m.) fast-forwarded.",
        "img_alt": "Illustration of a solo CEO in a shop under renovation, going over drawings with the shop owner",
        "concept_title": "Never leave anyone you have met behind",
        "concept_lead": "For a solo CEO, the hard part of sales is not meeting people but what comes after. The busier the core business, the more the next step stalls.",
        "concept": [
            ("Your secretary asks on the day you meet",
             "On the day you exchange business cards, the secretary asks, “Shall I register them as a prospect?” All you say is “Yes.” No one you meet stays only in your memory."),
            ("Next steps, concretely",
             "“We'll consider it” and “wait and see” are not next steps. Who, what, by when. The secretary does not accept vague wording and asks for it to be rewritten."),
            ("Read their latest reply before sending",
             "The other party's latest reply, honorifics, the person's consent. Sales communications cannot be taken back. “Checkpoints” the secretary uses to check itself before anything goes out are built in from the start."),
        ],
        "day_lead": "The clock on the course screen moves from 6:30 in the morning to 21:00 at night. The subject is the same fictional one-person architectural design office as in the Secretary module. The story begins when you meet a shop owner planning to open a store at a lunchtime networking event.",
        "next_morning": (_NEXT_MORNING, "Checking the answer",
                         "The “first step for today” you scheduled the night before arrives on your phone. What will you do today for the person you met yesterday? The results of the course are checked the next morning."),
        "day": [
            {"time": "6:30", "title": "A “sales section” in the morning briefing",
             "body": "Who you are meeting today and what you promised last time, next steps that have come due, proposals with no reply. Add a sales section to the morning briefing you built in the Secretary module.",
             "work": "Write instructions for a “sales section” to add to the morning briefing, from a fictional office's prospect list"},
            {"time": "8:30", "title": "A prospect list in seven stages",
             "body": "Prospect → In contact → Proposing → Agreed → In progress → Invoiced/Paid → Follow-up. One line per company, with the stage as a set of choices. Make it a rule that a line with no next step and deadline cannot be on the list.",
             "work": "Have it sort 20 fictional business cards and inquiries into the seven stages"},
            {"time": "10:00", "title": "“We'll consider it” is not a next step",
             "body": "“We'll consider it,” “wait and see,” “get in touch when the time is right.” The secretary does not accept such wording and asks for it to be rewritten as who, what, by when.",
             "work": "Have the secretary send back 10 vague next steps, and rewrite them as concrete steps"},
            {"time": "12:30", "title": "On the same day: “Shall I register them as a prospect?”",
             "body": "At a lunchtime networking event, you exchanged business cards with a shop owner planning to open a store. That same day, the secretary asks, “Shall I register them as a prospect?” All you say is “Yes.”",
             "work": "Write instructions to pick out the people you met that day from your calendar and photos of business cards, and ask you about them"},
            {"time": "14:00", "title": "Thanks, minutes and roadmap on the same day",
             "body": "When a meeting moves forward, prepare a thank-you message, notes of what was decided and the homework, and a roadmap to agreement that same day, and decide the first step for the next morning.",
             "work": "From a transcript of a fictional meeting, have it produce a thank-you message, meeting minutes and a roadmap to agreement"},
            {"time": "15:30", "title": "Draft proposal",
             "body": "Create a draft proposal from the meeting notes and past proposals. Conditions the other party hasn't stated (amount, schedule, scope) are not filled in but left as [To confirm].",
             "work": "Have it draft a proposal for a shop renovation and compile the [To confirm] points as questions for the CEO"},
            {"time": "16:30", "title": "Once agreed, work back from the go-live date",
             "body": "Once the opening date is set, draw up a work plan counting back from it. Client approvals, the building permit application, the builder's estimate. You can see what won't make it before work starts.",
             "work": "Have it produce a work plan counting back from the go-live date, and list the steps that won't make it and what must be decided now"},
            {"time": "17:30", "title": "Never forget follow-up",
             "body": "Proposals with no reply, customers whose work is finished, clients who have paid. The secretary works out from the list when to send what.",
             "work": "Create follow-up timing and message templates for each stage, and have it list who to contact this week"},
            {"time": "18:30", "title": "Accident re-enactment",
             "body": "Introducing someone to another company without their consent. Sending without reading their latest reply. Getting an honorific wrong. Asking the CEO again about something already decided. Saying “Sent” without checking it was sent. Common sales accidents are re-enacted at a fictional company, and participants write the “checkpoints” that stop them.",
             "work": "Test whether the checkpoints you wrote can stop five accidents"},
            {"time": "21:00", "title": "Closing the day and tomorrow's first step",
             "body": "Lines that moved today, lines that stalled, steps due tomorrow. Schedule a “first step for today” to arrive first thing the next morning, and close the day.",
             "work": "Schedule a “first step for today” from your own secretary for 6:30 the next morning"},
        ],
        "hooks": [
            ("From a single business card to an agreement",
             "The journey from first meeting to agreement, which really takes weeks, is fast-forwarded into one day of the course. Together with your secretary, you follow the shop owner you met at a lunchtime networking event through the seven stages."),
            ("“We'll consider it” is banned",
             "Participants slip vague next steps into each other's secretaries. You pass if yours sends them all back. Any wording it fails to send back is added to the rules on the spot."),
            ("Working back from the go-live date",
             "Just set one opening date and everything down to today's tasks lines up. In the exercises you experience how satisfying it is to have a plan appear the moment you agree."),
            ("Accident re-enactment",
             "Sales communications cannot be taken back, and all trust comes back to the CEO. Common real-world accidents are re-enacted and stopped by the participants' own checkpoints."),
        ],
        "takeaways": [
            ("Job description for the sales secretary", "One page adding sales rules to the job description you built in the Secretary module. It begins with “Ask on the day you meet” and “Make next steps concrete.”"),
            ("Prospect list template (seven stages)", "One line per company, stage as a set of choices, with next step and deadline always included."),
            ("Three templates for the day you meet", "Thanks, meeting minutes and a roadmap to agreement — templates you can send the same day."),
            ("Backward plan from the go-live date", "A work-plan template: enter the go-live date and it lists everything down to what to do today."),
            ("10-point sales checkpoint", "The person's consent, the other party's latest reply, honorifics, what has been decided, confirming something was sent. A checklist the secretary uses to check itself before anything goes out."),
        ],
        "faq": [
            ("Will the AI secretary contact customers on its own?",
             "No. The secretary drafts thank-you notes and proposals, and the CEO reads them before sending. We also build in a rule that, before introducing someone to another company, their consent must be obtained first."),
            ("Is it OK if I don't have a customer management system?",
             "Yes. The prospect list starts as a simple table with one line per company. If you already use a system, we will also explain how to adapt the approach to it."),
            ("Can I take this without having taken the Secretary module?",
             "Yes. At the start we give you a foundation for the secretary's job description. If you have taken the Secretary module, you add to the job description you built then."),
            ("I'm worried about giving customer information to AI.",
             "We prepare all exercise materials from a fictional company. The course also covers how to decide, when you use it in your own company, what the secretary may see and where to stop things before they go out."),
            ("Which generative AI do you use?",
             "You can take the course with the generative AI you already use. Because we use scheduling and voice features, we recommend a paid plan (if you are on a free plan, you will watch some exercises on the instructor's screen)."),
        ] + _COMMON_FAQ_TAIL,
        "audience": "Solo company owners, freelancers, and owners who handle their own sales",
        "message_hint": "Tell us which sales tasks you want to hand to your secretary, your preferred days of the week and times, etc.",
    },
    "research": {
        "name": "Department Series: R&D",
        "short": "R&D",
        "title": "Department Series: R&D — Try new AI on the day it comes out, and keep only the improvements that work",
        "description": "One module of the Department Series of the Solo-Company AI Management Course. When a new generative AI comes out, try it on your own work that day and record the results; propose and test business improvements every day and keep only the good ones; show prototype business apps on video; investigate the causes of failures and turn them into rules and systems. Build a setup in which your AI staff run R&D as part of a solo company's daily work.",
        "og": "Try new AI on your own work the day it comes out. Propose improvements every day and keep only the good ones. An R&D department for your solo company, staffed by AI.",
        "lead": "Testing new AI, daily improvement ideas, prototypes and videos, turning failures into rules",
        "h1": "An <em>R&amp;D department</em> for a solo company too.<br>Test, record, and keep only what works.",
        "sub": "Testing new generative AI, proposing and trying business improvements, prototype apps and intro videos, investigating the causes of failures and preventing recurrence. In the course's six hours, you build AI staff who run R&D, while experiencing one solo CEO's day (6:30 a.m. to 9:00 p.m.) fast-forwarded.",
        "img_alt": "Illustration of a solo CEO in the office in the evening, comparing a prototype app and graphs on two screens and taking notes on an experiment",
        "concept_title": "R&D is not only for large companies",
        "concept_lead": "Generative AI gets updated almost every week. Where a solo company can beat a large company is in how fast it tries things and adopts them.",
        "concept": [
            ("Try new AI on the day it comes out",
             "Don't stop at reading articles. When a new generative AI comes out, try it on your company's actual work that same day, and record whether it can be used or not, and why."),
            ("Improvements: every day, in numbers",
             "Have your AI staff propose business improvements every day, test them on a small scale, and keep only the good ones in your company's systems. For the bad ideas, record why they were bad too."),
            ("Turn failures into rules and systems",
             "To never make the same mistake twice, investigate the cause, make it a rule, and build a system that stops it mechanically. A way of working in which the company grows stronger with every reprimand."),
        ],
        "day_lead": "The clock on the course screen moves from 6:30 in the morning to 21:00 at night. The subject is the same fictional one-person architectural design office as in the other modules. News of new generative AI, problems from the field, yesterday's failures: R&D work arrives in the order it comes in.",
        "next_morning": (_NEXT_MORNING, "Checking the answer",
                         "The monitor you set up the night before delivers news of new generative AI and the results of yesterday's improvement ideas first thing in the morning. You check on the spot whether R&D is set up to run every day."),
        "day": [
            {"time": "6:30", "title": "Make news of new AI part of the morning's work",
             "body": "Your AI staff gather news of new generative AI and features every morning. You don't chase everything: have it select only what relates to your company's work and add each as a candidate to test, one line at a time, in the ledger.",
             "work": "From 20 fictional news items from one week, have it choose the 3 worth testing at this office and write the reasons"},
            {"time": "8:30", "title": "Test it on your own work that same day",
             "body": "Test the selected candidates on the office's actual work (draft estimates, descriptions of drawings, meeting summaries). Compare the same tasks against your current tools, measuring speed, accuracy and effort with the same yardstick.",
             "work": "Create a test procedure that compares the results of two generative AIs on the same three tasks"},
            {"time": "10:30", "title": "Record results, including why it can't be used",
             "body": "Don't stop at “it worked” or “it didn't work.” If it can't be used, write why; if it can, write which work to use it for; and if the reason can be fixed, take steps to fix it.",
             "work": "Create a test record template and have it record five fictional test results"},
            {"time": "13:00", "title": "10 business improvement ideas every day",
             "body": "Have your AI staff propose 10 improvement ideas every day from the records of yesterday's work. With enough ideas, good ones are bound to be among them. The CEO doesn't read them all, just marks the three that look good.",
             "work": "Have it propose 10 improvement ideas from a fictional office's records for one day, and write the yardstick for choosing"},
            {"time": "15:00", "title": "Prototype it and show it on video",
             "body": "Prototype good ideas as small business apps. Once something works, turn it into an intro video of about one minute that you can show to customers and peers.",
             "work": "Write instructions to turn one improvement idea into a prototype app, and have it write a script for the intro video"},
            {"time": "17:00", "title": "Investigate the cause of a failure and make it a rule",
             "body": "Pick one failure that happened today, dig into why it happened up to three levels deep, and write a rule that stops the same failure. Rules are kept in one place that everyone (people and AI staff alike) reads before starting work.",
             "work": "Have it write a cause investigation and a recurrence-prevention rule for one fictional failure"},
            {"time": "18:30", "title": "Turn rules into systems that stop things mechanically",
             "body": "Rules that are only written down get forgotten. Make them into systems: your AI staff check against them before anything goes out, and stop if a rule applies. Deliberately cause failures to confirm whether it stops or lets things through.",
             "work": "Turn one rule you wrote into a pre-send checkpoint, and test it with examples that should be stopped and that should pass"},
            {"time": "21:00", "title": "R&D daily report and tomorrow's setup",
             "body": "The AI tested today, the improvement ideas proposed, the systems kept, the failures stopped. Compile an R&D daily report on one page, set up tomorrow morning's briefing and monitor, and close the day.",
             "work": "Create an R&D daily report template and set up a monitor for 6:30 the next morning"},
        ],
        "hooks": [
            ("An R&D department's day, fast-forwarded into six hours",
             "The clock on the course screen moves from 6:30 in the morning to 21:00 at night. Work arrives in the order news, tests, improvements, prototypes and failures come in, so you learn R&D as “the daily flow” rather than “special work.”"),
            ("Try new AI on the spot",
             "New generative AI available on the day of the course is tried on the spot with the participants' own tasks. An exercise whose content changes every time, so the material never goes out of date."),
            ("Spotting the best of 10 ideas",
             "Participants choose 3 of the 10 improvement ideas proposed by their AI staff. Comparing the reasons for their choices reveals what each person values in their own company."),
            ("Deliberate failures",
             "The instructor tests the rules participants wrote with work that deliberately breaks them. You pass if your system stops it. If it doesn't, you fix the system on the spot."),
        ],
        "takeaways": [
            ("Procedure for testing new AI", "A procedure for comparing on the same tasks with the same yardstick, and recording even the reasons it can't be used."),
            ("Test record template", "A template that keeps the test date, task, result, reason and which work to use it for on one line."),
            ("How to generate and choose daily improvement ideas", "One page on having it propose 10 ideas from your records and the yardstick for choosing 3."),
            ("Prototype app and intro video templates", "Instructions for turning an improvement idea into a small app, and a script template for a one-minute intro video."),
            ("Procedure for turning failures into rules and checkpoints", "A procedure for digging into causes up to three levels deep, making them rules, and stopping them mechanically and confirming it works."),
        ],
        "faq": [
            ("Can I take this without R&D experience?",
             "Yes. R&D in this course is not about research papers or laboratories. It is a solo company's daily work: trying new tools on your own work and keeping the good ones."),
            ("Do I need programming experience?",
             "No. Even for prototype apps, all instructions to AI are written in Japanese."),
            ("How does it connect with the other modules?",
             "Tests and improvement ideas are added one line at a time to the ledger built in the Process Management module. Failures and seeds of improvement that arise in the Secretary, Accounting and Sales modules are turned into rules and systems in this module. You can start with any module."),
            ("Which generative AI do you use?",
             "You can take the course with the generative AI you already use. Because there are comparison exercises, we recommend bringing one paid plan (you can also see the comparison on the instructor's screen)."),
            ("I'm worried about giving my company's data to AI.",
             "We prepare all exercise materials from a fictional company. The course also covers, for testing in your own company, which information not to hand over and the scope to decide before testing."),
        ] + _COMMON_FAQ_TAIL,
        "audience": "Solo company owners, freelancers, and owners who want to keep bringing new AI into their company",
        "message_hint": "Tell us which generative AI you want to try or which work you want to improve, your preferred days of the week and times, etc.",
    },
}

SECRETARY_SEQUELS = copy.deepcopy(_ja.SECRETARY_SEQUELS)
for _sid, _txt in _SEQUELS_TEXT.items():
    _c = SECRETARY_SEQUELS[_sid]
    _c["name_ja"] = _ja.SECRETARY_SEQUELS[_sid]["name"]   # sent in the application (internal notice stays Japanese)
    _c.update(_txt)

# Keep the English tables in step with the Japanese ones (fail loudly at import if a
# course or module is added in Japanese without English text).
assert set(COURSES) == set(_COURSES_TEXT), "solo_ceo_en: COURSES out of sync"
assert {s["id"] for s in SERIES} == set(_SERIES_TEXT), "solo_ceo_en: SERIES out of sync"
assert set(SECRETARY_SEQUELS) == set(_SEQUELS_TEXT), "solo_ceo_en: SECRETARY_SEQUELS out of sync"
assert len(SECRETARY_DAY) == len(_ja.SECRETARY_DAY) and len(SECRETARY_FAQ) == len(_ja.SECRETARY_FAQ)
assert len(SECRETARY_HOOKS) == len(_ja.SECRETARY_HOOKS) and len(SECRETARY_TAKEAWAYS) == len(_ja.SECRETARY_TAKEAWAYS)

NOT_FOUND = "Course not found"
SAVE_FAILED = "We could not process your request. Sorry for the trouble, but please contact us directly at info@jgaia.org."

REPLY_SUBJECT = "[JGAIA] Thank you for your inquiry about the Solo-Company AI Management Course"


def reply_body(name):
    return (
        f"Dear {name},\n\n"
        "Thank you for your interest in the Solo-Company AI Management Course "
        "of the Japan Generative AI Association (JGAIA).\n\n"
        "A member of our staff will contact you within 2 business days.\n\n"
        "---\n"
        "Japan Generative AI Association (JGAIA)\n"
        "Ginza Otake Bizidence 2F, 1-22-11 Ginza, Chuo-ku, Tokyo 104-0061, Japan\n"
        "info@jgaia.org\n"
        "https://www.jgaia.org/en\n"
    )
