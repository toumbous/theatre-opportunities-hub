# Ενσωμάτωση στο CMS
Αφού ενεργοποιηθεί το GitHub Pages, το δημόσιο feed αναμένεται στη διεύθυνση:
https://toumbous.github.io/theatre-opportunities-hub/opportunities.json

Απλούστερη δοκιμή: σύνδεσμος προς το site ή iframe (μόνο εφόσον επιτρέπεται από την πολιτική του CMS):
```html
<iframe src="https://toumbous.github.io/theatre-opportunities-hub/" title="Διεθνείς ευκαιρίες φοιτητών" loading="lazy" style="width:100%;height:1000px;border:0"></iframe>
```

Για εγγενή ενσωμάτωση προσαρμόστε τα site/index.html, site/app.js και site/style.css στο CMS, αλλάζοντας το fetch URL στο απόλυτο URL του feed. Ελέγξτε CORS, CSP, πολιτική εξωτερικής φιλοξενίας και άδεια του Τμήματος. Μην προσθέσετε API keys στο frontend. 
