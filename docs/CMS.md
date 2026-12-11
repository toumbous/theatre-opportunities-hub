# Ενσωμάτωση στο CMS του ΤΘΣ

## Προτεινόμενη ενσωμάτωση

Η ειδική έκδοση embed.html παράγεται αυτόματα από το ίδιο frontend σε κάθε build. Δεν απαιτείται δεύτερη βάση ή αντιγραφή του JavaScript στο CMS. Το iframe απομονώνει CSS και JavaScript από το πανεπιστημιακό site.

Δημιουργήστε σελίδα «Διεθνείς ευκαιρίες για φοιτητές» και επικολλήστε το ακόλουθο σε στοιχείο HTML, εφόσον επιτρέπεται η εξωτερική ενσωμάτωση:

```html
<div style="max-width:1100px;margin:0 auto;">
  <iframe
    src="https://toumbous.github.io/theatre-opportunities-hub/embed.html"
    title="Διεθνείς ευκαιρίες για φοιτητές"
    loading="lazy"
    sandbox="allow-scripts allow-same-origin allow-popups allow-popups-to-escape-sandbox"
    referrerpolicy="no-referrer"
    style="display:block;width:100%;height:1000px;border:0;">
  </iframe>
  <p style="text-align:right;">
    <a href="https://toumbous.github.io/theatre-opportunities-hub/"
       target="_blank" rel="noopener noreferrer">
      Άνοιγμα σε ξεχωριστή σελίδα
    </a>
  </p>
</div>
```

Το ύψος είναι σταθερό: το iframe διαθέτει εσωτερική κύλιση όταν υπάρχουν πολλές καταχωρίσεις. Ρυθμίστε το ύψος κατά την αρχική εγκατάσταση αν χρειάζεται. Δεν χρησιμοποιείται εξωτερικό script στο CMS για αυτόματη αλλαγή ύψους.

## Endpoints

- Αυτόνομη εφαρμογή: https://toumbous.github.io/theatre-opportunities-hub/
- Ενσωμάτωση: https://toumbous.github.io/theatre-opportunities-hub/embed.html
- Επαληθευμένες ευκαιρίες: https://toumbous.github.io/theatre-opportunities-hub/opportunities.json
- Αυτόματες, μη επαληθευμένες ευκαιρίες: https://toumbous.github.io/theatre-opportunities-hub/discovery.json

## Έλεγχος πριν από δημοσίευση

1. Επιβεβαιώστε επιτυχές GitHub Pages deployment και ότι ανοίγει το embed.html.
2. Δοκιμάστε σε μη δημοσιευμένη σελίδα του CMS: εμφάνιση, κινητό, αναζήτηση, φίλτρα και εξωτερικούς συνδέσμους.
3. Ελέγξτε την πολιτική CSP (frame-src), τυχόν καθαρισμό HTML από το CMS, τις πολιτικές εξωτερικής φιλοξενίας και την έγκριση του Τμήματος.
4. Αν δεν επιτρέπονται iframes, χρησιμοποιήστε απλό σύνδεσμο προς την αυτόνομη εφαρμογή. Εναλλακτικά, απαιτείται ξεχωριστή εγκεκριμένη εγγενής ενσωμάτωση με CORS/CSP για τα JSON.
5. Διατηρήστε τον διαχωρισμό επαληθευμένων και αυτόματα εντοπισμένων προσκλήσεων, καθώς και την επισήμανση ανεξάρτητης πιλοτικής λειτουργίας μέχρι να υπάρξει θεσμική έγκριση.

Δεν χρειάζονται κωδικοί, API keys, συνδρομές ή νέος πανεπιστημιακός server.
