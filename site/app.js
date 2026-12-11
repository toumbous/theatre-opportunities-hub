"use strict";
const categories = {"workshop":"Εργαστήριο","festival":"Φεστιβάλ","volunteering":"Εθελοντισμός","summer-school":"Θερινό σχολείο","conference":"Συνέδριο","exchange":"Ανταλλαγή","residency":"Residency","other":"Άλλο"};
const funding = {full:"Πλήρης",partial:"Μερική",none:"Χωρίς κάλυψη",unknown:"Δεν διευκρινίζεται"};
const el = id => document.getElementById(id);
let rows = [];
for (const [value,label] of Object.entries(categories)) el("category").add(new Option(label,value));
const make = (tag,text,cls) => {const node=document.createElement(tag);node.textContent=text;if(cls)node.className=cls;return node;};
const norm = v => String(v).normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
function render(){
  const q=norm(el("search").value);
  const items=rows.filter(x => (!el("category").value||x.category===el("category").value)&&(!el("funding").value||x.funding===el("funding").value)&&norm([x.title,x.country,x.summary,x.eligibility].join(" ")).includes(q));
  el("results").replaceChildren();
  el("status").textContent=items.length ? items.length+" ενεργές ευκαιρίες" : "Δεν υπάρχουν εγκεκριμένες ευκαιρίες για τα συγκεκριμένα φίλτρα.";
  for(const x of items){
    const card=make("article","","card");
    card.append(make("p",x.country+" · "+(categories[x.category]||x.category),"eyebrow"),make("h2",x.title),make("p",x.summary),make("p","Χρηματοδότηση: "+(funding[x.funding]||"Άγνωστη")),make("p","Επιλεξιμότητα: "+x.eligibility),make("p","Προθεσμία: "+x.deadline),make("p","Πηγή: "+x.source+" · Έλεγχος: "+x.verified_on,"meta"));
    try {const u=new URL(x.url);if(u.protocol==="https:"){const a=make("a","Πληροφορίες / Αίτηση");a.href=u.href;a.target="_blank";a.rel="noopener noreferrer";card.append(a);}} catch {}
    el("results").append(card);
  }
}
async function init(){
 try{
  const r=await fetch("./opportunities.json",{cache:"no-cache"});if(!r.ok)throw Error();
  const data=await r.json();if(!Array.isArray(data.opportunities))throw Error();
  const today=new Date().toISOString().slice(0,10);
  rows=data.opportunities.filter(x=>x.deadline>=today);
  ["search","category","funding"].forEach(id=>el(id).addEventListener("input",render));render();
 }catch{el("status").textContent="Η ενημέρωση δεν είναι προσωρινά διαθέσιμη. Δες τις πηγές παρακάτω.";}
}
init();

async function discovery(){
  const target=el("discovery-results"), status=el("discovery-status");
  if(!target||!status)return;
  try{
    const r=await fetch("./discovery.json",{cache:"no-cache"});if(!r.ok)throw Error();
    const data=await r.json(), now=Date.now(), today=new Date().toISOString().slice(0,10);
    const candidates=data.opportunities.filter(x=>x.status==="automatic_unverified"&&x.deadline_hint>today&&now-Date.parse(x.checked_at)<=172800000&&Date.parse(x.checked_at)<=now);
    status.textContent=candidates.length?candidates.length+" πιθανές ευκαιρίες":"Δεν υπάρχουν νέες καταχωρίσεις που περνούν τα φίλτρα.";
    for(const x of candidates){
      const u=new URL(x.url);if(u.protocol!=="https:")continue;
      const card=make("article","","card");
      card.append(make("p","Αυτόματος εντοπισμός · μη επαληθευμένο","eyebrow"),make("h2",x.title),make("p","Πιθανή προθεσμία: "+x.deadline_hint),make("p","Πηγή: "+x.source,"meta"));
      const a=make("a","Έλεγχος στην πηγή");a.href=u.href;a.target="_blank";a.rel="noopener noreferrer";card.append(a);target.append(card);
    }
  }catch{status.textContent="Δεν υπάρχουν προσωρινά διαθέσιμα αποτελέσματα αυτόματης αναζήτησης.";}
}
discovery();
