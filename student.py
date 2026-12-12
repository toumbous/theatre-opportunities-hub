"""Student-first multilingual hints, not eligibility certification."""
import re

BLOCK = re.compile(r"\b(?:valid OID|organisation(?:al)? ID|organization(?:al)? ID|organisations only|organizations only|must be affiliated|must be linked to an organi[sz]ation|professional artists only|PhD (?:required|only)|doctoral candidates only|established professionals only|youth workers only|teachers only)\b",re.I)
STUDENT = re.compile(r"\b(?:undergraduate students?|university students?|students? (?:are welcome|may apply|can apply|are eligible)|open to students?|no (?:previous |prior )?experience (?:is )?(?:required|necessary)|young people aged|aged 18\s*[–-]\s*30|aged 15\s*[–-]\s*25|youth exchange|18\s*[–-]\s*30\s*ετών|18\s*[–-]\s*25\s*ετών|νέοι ηλικίας|φοιτητ\w*|ανταλλαγή νέων)\b",re.I)
SPECIAL = re.compile(r"\b(?:portfolio (?:is )?required|professional experience (?:is )?required|professional artists?|established critics?|experienced (?:artists|writers|critics)|doctoral candidates|postgraduate students only|youth workers?|trainers?)\b",re.I)
GREECE = re.compile(r"\b(?:Greece|Greek residents|EU residents|EU citizens|EU member states|European Union countries|από την Ελλάδα|κάτοικοι Ελλάδας)\b",re.I)
MOBILITY = re.compile(r"\b(?:travel|abroad|in.person|on.site|volunteering teams|international exchange|accommodation|summer school|youth exchange|εξωτερικό|ταξιδιού|μετακίνησης|διαμονή)\b",re.I)
COVER = re.compile(r"\b(?:fully funded|travel (?:costs|expenses) (?:are |will be )?(?:covered|reimbursed)|travel grant|mobility support|accommodation (?:is |will be )?(?:covered|provided)|scholarship|bursary|κάλυψη εξόδων ταξιδιού|κάλυψη εξόδων μετακίνησης|καλύπτονται τα έξοδα|δωρεάν διαμονή)\b",re.I)
NEG = re.compile(r"\b(?:self.funded|no funding|no travel support|travel costs (?:are )?not covered|at (?:your|their) own expense|δεν καλύπτονται|χωρίς χρηματοδότηση)\b",re.I)
ONLINE = re.compile(r"\b(?:online.only|fully online|virtual only|webinar|αποκλειστικά διαδικτυακά)\b",re.I)
LOCAL = re.compile(r"\b(?:location|venue|host country|activity location|πού)\s*[:; ]+\s*(?:[^.;\n]{0,60},\s*)?(?:Greece|Ελλάδα)\b",re.I)
TOPICS = {
    "theatre":r"theat(?:re|er)|dramaturg|performing arts|performance criticism|θεατρ|δραματουργ",
    "dance":r"dance|choreograph|movement|χορογρ|χορός|χορού|χορό",
    "education":r"educat|pedagog|non.formal learning|school|kindergarten|children|παιδαγωγ|εκπαιδ|σχολεί|παιδι",
    "management":r"cultural management|arts management|festival organisation|event management|creative industries|project management|organis[ei].{0,30}(?:event|festival)|πολιτιστικ.{0,30}διαχείρι|οργάνωση.{0,30}(?:φεστιβάλ|προγραμμάτων)|διαχείριση",
    "heritage":r"museum|heritage|archive|μουσεί|κληρονομ|αρχεί",
    "film":r"film|cinema|audiovisual|κινηματογρ|οπτικοακουσ",
    "digital":r"digital|animation|virtual reality|storytelling|social media|ψηφιακ",
    "writing":r"creative writing|literature|scriptwriting|κριτικ|λογοτεχν|γραφή",
    "social":r"inclusion|intercultural|solidarity|community|human rights|συμπερίληψ|διαπολιτισμ|αλληλεγγύ|κοινωνικ",
    "enterprise":r"entrepreneur|leadership|soft skills|επιχειρημα|ηγεσί|δεξιότη",
    "arts":r"\barts\b|cultur|creative|πολιτισ|τέχν|δημιουργ",
}
def topics(text):
    return [k for k,p in TOPICS.items() if re.search(p,text,re.I)] or ["mobility"]

def assess(title,text):
    text=text[:35000]
    combined=title+"\n"+text
    blocked=bool(BLOCK.search(combined))
    student=bool(STUDENT.search(combined))
    specialist=bool(SPECIAL.search(combined))
    greek=bool(GREECE.search(text))
    mobility=bool(MOBILITY.search(combined)) and not ONLINE.search(title) and not LOCAL.search(text)
    funded=bool(COVER.search(text)) and not NEG.search(text)
    tags=topics(combined)
    subject=15 if any(k in tags for k in ("theatre","dance","education","management","heritage","film","digital","writing","arts")) else 8 if tags!=["mobility"] else 0
    audience="organisation" if blocked else "undergraduate" if student and not specialist else "specialist" if specialist else "unknown"
    score=(35 if audience=="undergraduate" else 0)+(25 if funded else 0)+subject+(20 if greek else 0)+(5 if mobility else 0)
    if blocked or ONLINE.search(title) or LOCAL.search(text): score=0
    return {"student_score":score,"audience_hint":audience,"greece_hint":greek,
            "mobility_hint":bool(mobility),"funding_signal":funded,"subject_score":subject,
            "topics":tags,"student_rule_version":3,"blocked":blocked,"local_or_online":bool(ONLINE.search(title) or LOCAL.search(text))}

def assess_hyp(title,text):
    """Use labelled fields on the Greek sending organisation's own international calls."""
    x=assess(title,text)
    age=re.search(r"Ποιοι\s*[:;]\s*(.{0,100}?)(?=Πότε\s*[:;]|Γλώσσα εργασίας|Προθεσμία|$)",text,re.I)
    location=re.search(r"Πού\s*[:;]\s*(.{2,100}?)(?=Ποιοι\s*[:;]|Πότε\s*[:;]|Γλώσσα εργασίας|Προθεσμία|$)",text,re.I)
    kind=re.search(r"Τύπος\s*:\s*(.{2,80}?)(?=Πού\s*[:;]|Ποιοι\s*[:;]|$)",text,re.I)
    if not (age and location and kind): return x
    label=kind.group(1).strip()
    if not re.search(r"Solidarity Corps|Youth Exchanges?|ανταλλαγ",label,re.I): return x
    bounds=re.search(r"(\d{2})\s*[–−-]\s*(\d{2})\s*(?:ετών|χρονών|years|$)",age.group(1),re.I)
    place=location.group(1).strip()
    if not bounds or int(bounds.group(1))>25 or int(bounds.group(2))<18 or not 1<=int(bounds.group(1))<=int(bounds.group(2))<=99: return x
    if re.search(r"Ελλάδα|Greece|Αθήνα|Athens|Θεσσαλονίκη|online|διαδικτυακ",place,re.I) or x["blocked"] or NEG.search(text): return x
    if not re.search(r"κάλυψη|καλύπτεται|καλύπτονται|διαμονή|διατροφή|reimburs|covered",text,re.I): return x
    x.update(audience_hint="undergraduate",greece_hint=True,mobility_hint=True,
             funding_signal=True,local_or_online=False,student_score=85+x["subject_score"],
             country_hint=place[:100],category_hint="volunteering" if re.search(r"Solidarity",label,re.I) else "exchange")
    return x


def assess_esc(title,text):
    x=assess(title,text)
    countries=re.search(r"(?:looking for participants from|participants from|eligible countries)\s*:?\s*(.{0,1600}?)(?=activity topics|activity dates|deadline|activity type|$)",text,re.I)
    location=re.search(r"activity location\s*:?\s*(.{2,160}?)(?=activity type|looking for participants|activity topics|activity dates|deadline|$)",text,re.I)
    if not countries or not location or not re.search(r"\bGreece\b",countries.group(1),re.I): return x
    place=location.group(1).strip()
    if re.search(r"\bGreece\b|Ελλάδα",place,re.I) or x["blocked"]: return x
    if not re.search(r"individual volunteering|volunteering teams|volunteering team",text,re.I): return x
    if re.search(r"humanitarian aid volunteering",text,re.I): return x
    x.update(audience_hint="undergraduate",greece_hint=True,mobility_hint=True,
             local_or_online=False,country_hint=place[:100],category_hint="volunteering",
             student_score=60+x["subject_score"]+(25 if x["funding_signal"] else 0))
    return x

def assess_civis(title,text):
    x=assess(title,text)
    if not re.search(r"\bBIPs?\b|Blended Intensive Programmes",title,re.I): return x
    if not re.search(r"φοιτητ|φοιτήτ",text,re.I) or not re.search(r"Ε\.?Κ\.?Π\.?Α|Πανεπιστήμιο Αθηνών",text,re.I): return x
    if re.search(r"αποτελέσματα|διδακτορ|προσωπικού|call for proposals",title,re.I):
        x.update(blocked=True, audience_hint="specialist", student_score=0)
        return x
    if not re.search(r"φυσική κινητικότητα|εξωτερικό",text,re.I): return x
    if not re.search(r"προθεσμία|έως",text,re.I): return x
    funded=bool(re.search(r"οικονομική (?:υποστήριξη|ενίσχυση)|επιχορήγηση",text,re.I))
    x.update(audience_hint="undergraduate",greece_hint=True,mobility_hint=True,blocked=False,
             local_or_online=False,funding_signal=funded,student_score=60+x["subject_score"]+(25 if funded else 0),category_hint="exchange")
    return x


def assess_agora(title,text):
    """Bachelor access and physical mobility must be explicit, not inferred from CIVIS branding."""
    x=assess(title,text)
    bachelor = re.search(r"\b(?:bachelor(?:['’]s)?|undergraduate)\b",text,re.I)
    member = re.search(r"CIVIS (?:member )?universit|CIVIS students",text,re.I)
    physical = re.search(r"physical (?:mobility|component)|face.to.face|on.site|in.person",text,re.I)
    relevant = x["subject_score"] >= 15 and not re.search(r"\b(?:medicine|biochemistry|neuroscience|molecular biology|clinical|engineering)\b",title,re.I)
    if not (bachelor and member and physical and relevant) or x["blocked"] or x["local_or_online"]:
        return x
    # General eligibility does not override a restricted discipline or enrolment prerequisite.
    if re.search(r"(?:only|must|required).{0,80}(?:master|phd|doctorat)|(?:master|phd|doctorat).{0,35}(?:only|required)",text,re.I):
        return x
    x.update(audience_hint="undergraduate",greece_hint=True,mobility_hint=True,
             student_score=60+x["subject_score"]+(25 if x["funding_signal"] else 0),category_hint="exchange")
    return x

def assess_eurodesk(title,text):
    """Only explicit youth/student access, EU eligibility and travel evidence."""
    x=assess(title,text)
    if x["blocked"] or x["local_or_online"]: return x
    young=re.search(r"\b(?:young people|young adults|university students?|undergraduate|aged 18)\b",text,re.I)
    eu=re.search(r"\b(?:citizens?|residents?|nationals?) of (?:an? |the )?(?:EU|European Union)|(?:EU|European Union) (?:citizens?|residents?|nationals?)|(?:from|in) (?:the )?EU member states|(?:from|in) Greece\b",text,re.I)
    restricted=re.search(r"\b(?:graduates only|university degree required|must have graduated|postgraduate only|professional experience required)\b",text,re.I)
    if young and eu and not restricted and x["mobility_hint"]:
        x.update(audience_hint="undergraduate",greece_hint=True,student_score=60+x["subject_score"]+(25 if x["funding_signal"] else 0))
    return x


def assess_greek_youth(title,text,source):
    """Only explicit youth mobility abroad; Greek publishers alone do not prove eligibility."""
    x=assess(title,text)
    combined=title+"\n"+text
    youth=bool(re.search(r"youth exchange|ανταλλαγ[ήέ] νέων|European Solidarity Corps|\bESC\b|ευρωπαϊκ.{0,30}σώμα αλληλεγγύης",combined,re.I))
    young=bool(re.search(r"(?:young people|young adults|νέοι|νέους|νέων|ηλικίας|participants).{0,60}(?:from Greece|από την Ελλάδα|18\s*[–−-]\s*(?:25|26|29|30)|18\s*(?:to|έως)\s*30)|\b18\s*[–−-]\s*(?:25|26|29|30)\b",combined,re.I))
    greek=bool(re.search(r"(?:young people|youth|participants|residents|volunteers)\s+from Greece|resid(?:ing|ent)s? in Greece|based in Greece|από την Ελλάδα|διαμένουν στην Ελλάδα|κάτοικοι Ελλάδας|Greek participants",combined,re.I))
    if source=="CET Platform Hellas" and youth and young:
        # The Greek sending organisation explicitly recruits a national group.
        greek=greek or bool(re.search(r"πρόσκληση συμμετοχής.{0,150}ανταλλαγή νέων",title,re.I))
    loc=re.search(r"(?:where|destination|venue|location|προορισμός|πού|που)\s*[:;]\s*(.{3,100}?)(?=\s+(?:when|dates|deadline|host|organis[ae]r|participants|ημερομηνίες|προθεσμία|πότε|οργανισμός)\b|$)",text,re.I)
    foreign=bool(loc and not re.search(r"Greece|Ελλάδα|Athens|Αθήνα|Corfu|Κέρκυρα|Thessaloniki|Θεσσαλονίκη|online|διαδικτυα",loc.group(1),re.I) and re.search(r",|Italy|Spain|Germany|Poland|France|Portugal|Croatia|Denmark|Sweden|Czechia|Belgium|Ιταλία|Ισπανία|Γερμανία|Πολωνία|Γαλλία|Πορτογαλία|Κροατία|Δανία|Σουηδία|Τσεχία|Βέλγιο",loc.group(1),re.I))
    foreign=foreign or bool(re.search(r"(?:youth exchange|exchange|project|programme|ανταλλαγή|πρόγραμμα).{0,80}(?:in|στην|στη|στο)\s+(?:Palermo|Italy|Spain|Germany|Poland|France|Portugal|Croatia|Oldenburg|Denmark|Sweden|Czechia|Belgium|Ιταλία|Ισπανία|Γερμανία|Πολωνία|Γαλλία|Πορτογαλία|Κροατία|Δανία|Σουηδία|Τσεχία|Βέλγιο)",combined,re.I))
    closed=bool(re.search(r"applications (?:are |have )?closed|οι αιτήσεις έχουν κλείσει|έληξε η προθεσμία|deadline has passed|fully online|online.only",combined,re.I))
    restricted=bool(re.search(r"youth workers only|teachers only|only for trainers|αποκλειστικά.{0,35}(?:εκπαιδευτικούς|επαγγελματίες)|must have professional experience",combined,re.I))
    if not (youth and young and greek and foreign) or x["blocked"] or x["local_or_online"] or closed or restricted:
        # Do not let a generic text score bypass the source-specific checks.
        x.update(audience_hint="unknown",greece_hint=False,mobility_hint=False,student_score=0)
        return x
    funded=x["funding_signal"] or bool(re.search(r"καλύπτονται πλήρως διαμονή και διατροφή|επιστρέφονται ταξιδιωτικά έξοδα|travel reimbursement|travel costs.{0,35}reimburs|food and accommodation.{0,25}covered",text,re.I))
    x.update(audience_hint="undergraduate",greece_hint=True,mobility_hint=True,
             funding_signal=funded,student_score=60+x["subject_score"]+(25 if funded else 0),
             category_hint="exchange" if re.search(r"youth exchange|ανταλλαγ[ήέ] νέων",combined,re.I) else "volunteering")
    return x


def _label(text, start, end):
    m=re.search(r"\b(?:"+start+r")\s*:?\s*(.{1,1800}?)(?=\s+(?:"+end+r")\b|$)",text,re.I)
    return m.group(1).strip() if m else ""

def assess_swipe(title,text):
    """Public call details only: a country listing alone never proves eligibility."""
    kind=_label(text,"Type","Organised by|Where|When")
    where=_label(text,"Where","When|Who can apply")
    age=_label(text,"Who can apply","Open to participants from|Deadline")
    countries=_label(text,"Open to participants from","Deadline|Participation fee|Travel costs|Topics")
    content=_label(text,"About this call","How to apply|Before applying")
    x=assess(title,content or text[:2000])
    x.update(audience_hint="unknown",greece_hint=False,mobility_hint=False,student_score=0,funding_signal=False)
    m=re.search(r"\b(?:ages?|aged)\s+(\d{2})\s*[–−-]\s*(\d{2})\b",age,re.I)
    if not m or not 18<=int(m.group(2))<=99 or not 1<=int(m.group(1))<=25: return x
    eligible=bool(re.search(r"\bGreece\b|\bEU and Erasmus\+ programme countries\b|\bEU member states\b|\bErasmus\+ programme countries\b",countries,re.I))
    if not eligible or not where or "," not in where or re.search(r"\bGreece\b|online|Ελλάδα",where,re.I): return x
    if not re.search(r"ESC volunteering|Erasmus\+ youth exchange|youth exchange",kind,re.I) or re.search(r"training course|webinar",kind,re.I): return x
    if re.search(r"applications (?:are |have )?closed|no longer accepting|deadline has passed|fully online",text,re.I): return x
    if re.search(r"professional experience (?:is )?required|university degree (?:is )?required|youth workers only",content,re.I): return x
    costs=_label(text,"Travel costs","Topics|About this call|How to apply")
    funded=bool(re.search(r"reimburs|covered|provided",costs,re.I)) and not NEG.search(costs)
    x.update(audience_hint="undergraduate",greece_hint=True,mobility_hint=True,local_or_online=False,
             blocked=False,country_hint=where[:100],funding_signal=funded,
             category_hint="exchange" if "exchange" in kind.lower() else "volunteering",
             student_score=60+x["subject_score"]+(25 if funded else 0))
    return x

def assess_duth(title,text):
    """Use university republications, retaining the actual public DUTH URL."""
    x=assess(title,text)
    x.update(audience_hint="unknown",greece_hint=False,mobility_hint=False,student_score=0)
    if not re.search(r"Γεωγραφική Περιοχή\s*:?\s*Εξωτερικό",text,re.I): return x
    if re.search(r"Θεσσαλονίκη|στην Αθήνα|στην Ελλάδα|online|διαδικτυακ",title,re.I): return x
    if not re.search(r"ανταλλαγ[ήέ] νέων|youth exchange|πρόγραμμ\w* εθελοντισμού",title,re.I): return x
    if not re.search(r"(?:νέ(?:ους|οι|ων)|συμμετέχοντες|participants|young people).{0,55}(?:από (?:την )?Ελλάδα|from Greece)",text,re.I):
        # A Greek sending organisation and an explicit age range are useful evidence
        # of potential access, not verification of the individual's nationality.
        if not (re.search(r"μέσω (?:του |των )?(?:You in Europe|Ενωμένων Κοινωνιών των Βαλκανίων|Hellenic Youth Participation)",title,re.I) and re.search(r"\b18\s*[–−-]\s*30\b",text)): return x
    if re.search(r"αιτήσεις έχουν κλείσει|applications (?:are |have )?closed|youth workers only|teachers only",text,re.I): return x
    funded=bool(re.search(r"Οικονομικό Καθεστώς Προγράμματος Διά Βίου Μάθησης\s*:?\s*Υποτροφία|travel costs.{0,30}covered|καλύπτει τα (?:εισιτήρια|μεταφορικά|έξοδα)",text,re.I))
    x.update(audience_hint="undergraduate",greece_hint=True,mobility_hint=True,
             local_or_online=False,blocked=False,funding_signal=funded,
             category_hint="exchange" if re.search(r"ανταλλαγ|exchange",title,re.I) else "volunteering",
             student_score=60+x["subject_score"]+(25 if funded else 0))
    return x
