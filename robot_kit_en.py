"""ロボットキットの英語版の表示文（/en/kids/robot-kit）。価格・キーは robot_kit.PLANS から引き継ぐ。"""
import copy

from robot_kit import PLANS as _PLANS_JA

PLANS = copy.deepcopy(_PLANS_JA)
PLANS['home'].update({
    'name': 'For families: Robot kit (1 robot)',
    'unit': 'robot',
    'desc': 'Parts for one robot, a 3D-printed body, an assembly guide and a tablet app',
})
PLANS['school'].update({
    'name': 'For schools and after-school programs: 10 robots + 1 visiting lesson',
    'unit': 'set',
    'desc': '10 robots, a full set of teaching materials, and one visiting lesson (90 min) by a JGAIA instructor',
})


def customer_mail(name, org, email, phone, plan_key, qty, child_age, message):
    """英語ページから来た予約者本人への自動返信（件名・本文）。"""
    p = PLANS[plan_key]
    summary = f"""Name: {name}
School/organization: {org or 'None'}
Email: {email}
Phone: {phone or 'Not provided'}
Reservation: {p['name']} (planned price ¥{p['price']:,}, tax incl. / {p['unit']})
Quantity: {qty}
Child's age/grade: {child_age or 'Not provided'}
Message: {message or 'None'}"""
    subject = '[JGAIA] Your robot kit reservation has been received'
    text = f"""Dear {name},

Thank you for reserving the JGAIA Voice-Controlled Robot Kit.
We have received your reservation with the following details.

━━━━━━━━━━━━━━━━━━━━
{summary}
━━━━━━━━━━━━━━━━━━━━

This kit is currently in development. No payment is required at this time.
Once the release date and official price are set, we will notify those who have reserved first.
You can then decide whether to purchase (cancelling costs nothing).

If you have any questions, please feel free to contact info@jgaia.org.

Japan Generative AI Association (JGAIA)
https://www.jgaia.org/en/kids/robot-kit
"""
    return subject, text
