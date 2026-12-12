"""Student-first relevance. All automatically extracted fields are hints."""
import re

BLOCK = re.compile(r"\b(?:valid OID|organisation(?:al)? ID|organization(?:al)? ID|organisations only|organizations only|must be affiliated|must be linked to an organi[sz]ation|professional artists only|PhD (?:required|only)|doctoral candidates only|established professionals only)\b",re.I)
STUDENT = re.compile(r"\b(?:undergraduate students?|university students?|students? (?:are welcome|may apply|can apply|are eligible)|open to students?|no (?:previous |prior )?experience (?:is )?(?:required|necessary)|young people aged|aged 18.{0,3}30|aged 15.{0,3}25)\b",re.I)
SPECIAL = re.compile(r"\b(?:professional artists?|established critics?|experienced (?:artists|writers|critics)|portfolio required|artistic practice|researchers?|doctoral|postgraduate|youth workers?|trainers?)\b",re.I)
GREECE = re.compile(r"\b(?:Greece|Greek residents|EU residents|EU citizens|EU member states|European Union countries)\b",re.I)
THEATRE = re.compile(r"\b(?:theat(?:re|er)|dramaturg\w*|performance criticism|performing arts|dance criticism|drama education|theatrical|scenograph\w*)\b",re.I)
ARTS = re.compile(r"\b(?:arts|cultur\w*|dance|museum\w*|heritage|non.formal education|creative workshops)\b",re.I)
MOBILITY = re.compile(r"\b(?:travel|abroad|in.person|on.site|volunteering teams|international exchange|accommodation|summer school)\b",re.I)
COVER = re.compile(r"\b(?:fully funded|travel (?:costs|expenses) (?:are |will be )?(?:covered|reimbursed)|travel grant|mobility support|accommodation (?:is |will be )?(?:covered|provided)|scholarship|bursary)\b",re.I)
NEG = re.compile(r"\b(?:self.funded|no funding|no travel support|travel costs (?:are )?not covered|at (?:your|their) own expense)\b",re.I)
ONLINE = re.compile(r"\b(?:online.only|fully online|virtual only|webinar)\b",re.I)
LOCAL = re.compile(r"\b(?:location|venue|host country|activity location)\s*[: ]+\s*(?:[^.;]{0,60},\s*)?Greece\b",re.I)

def assess(title,text):
    text = text[:35000]
    combined = title + "\n" + text
    blocked = bool(BLOCK.search(combined))
    student = bool(STUDENT.search(combined))
    specialist = bool(SPECIAL.search(combined))
    greek = bool(GREECE.search(text))
    mobility = bool(MOBILITY.search(combined)) and not ONLINE.search(title) and not LOCAL.search(text)
    funded = bool(COVER.search(text)) and not NEG.search(text)
    subject = 20 if THEATRE.search(combined) else 12 if ARTS.search(combined) else 0
    audience = "organisation" if blocked else "undergraduate" if student and not specialist else "specialist" if specialist else "unknown"
    score = (30 if audience=="undergraduate" else 0) + (25 if funded else 0) + subject + (15 if greek else 0) + (10 if mobility else 0)
    if blocked or ONLINE.search(title) or LOCAL.search(text):
        score = 0
    return {"student_score":score,"audience_hint":audience,"greece_hint":greek,
            "mobility_hint":bool(mobility),"funding_signal":funded,"subject_score":subject,
            "student_rule_version":2}
