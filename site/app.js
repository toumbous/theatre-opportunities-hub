"use strict";
const categories = {"workshop":"Εργαστήριο","festival":"Φεστιβάλ","volunteering":"Εθελοντισμός","summer-school":"Θερινό σχολείο","conference":"Συνέδριο","exchange":"Ανταλλαγή","residency":"Residency","other":"Άλλο"};
const funding = {full:"Πλήρης",partial:"Μερική",none:"Χωρίς κάλυψη",unknown:"Δεν διευκρινίζεται"};
const el = id => document.getElementById(id);
let rows = [], discoveries = [];
const topics={theatre:"Θέατρο",dance:"Χορός",education:"Παιδαγωγική",management:"Πολιτιστική διαχείριση",heritage:"Πολιτιστική κληρονομιά",film:"Κινηματογράφος",digital:"Ψηφιακές τέχνες και μέσα",writing:"Γραφή και κριτική",social:"Κοινωνικές δράσεις",enterprise:"Επιχειρηματικότητα και δεξιότητες",arts:"Τέχνες και πολιτισμός",mobility:"Γενική κινητικότητα"};
for(const [v,l] of Object.entries(topics))el("topic").add(new Option(l,v));
const topicMatches=x=>!el("topic").value||(x.topics||[]).includes(el("topic").value);
const audienceMatches = x => !el("audience").value || (x.audiences || ["specialist"]).includes(el("audience").value);
for (const [value,label] of Object.entries(categories)) el("category").add(new Option(label,value));
const make = (tag,text,cls) => {const node=document.createElement(tag);node.textContent=text;if(cls)node.className=cls;return node;};
const norm = v => String(v).normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
function render(){
  const q=norm(el("search").value);
  const items=rows.filter(x => audienceMatches(x) && topicMatches(x) && (!el("category").value||x.category===el("category").value)&&(!el("funding").value||x.funding===el("funding").value)&&norm([x.title,x.country,x.summary,x.eligibility,...(x.topics||[]).map(t=>topics[t])].join(" ")).includes(q));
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
  render();
 }catch{el("status").textContent="Η ενημέρωση δεν είναι προσωρινά διαθέσιμη. Δες τις πηγές παρακάτω.";}
}

function renderDiscovery(){
  const target=el("discovery-results"), status=el("discovery-status");
  target.replaceChildren();
  const q=norm(el("search").value);
  const candidates=discoveries.filter(x=>audienceMatches(x)&&topicMatches(x)&&(!el("category").value||x.category_hint===el("category").value)&&(!el("funding").value||el("funding").value==="unknown")&&norm([x.title,x.source,x.country_hint,...(x.topics||[]).map(t=>topics[t])].join(" ")).includes(q));
  status.textContent=candidates.length?candidates.length+" πιθανές ευκαιρίες":"Δεν υπάρχουν αυτόματες προτάσεις για τα φίλτρα σου.";
  for(const x of candidates){
    const u=new URL(x.url);if(u.protocol!=="https:")continue;
    const card=make("article","","card");
    card.append(make("p","Πιθανή φοιτητική ευκαιρία · μη επαληθευμένη","eyebrow"),make("h2",x.title),make("p",(x.country_hint?x.country_hint+" · ":"")+(x.topics||[]).map(t=>topics[t]||t).join(", ")),make("p","Πιθανή προθεσμία: "+x.deadline_hint),make("p",x.funding_signal?"Πιθανή οικονομική υποστήριξη · επιβεβαίωση στην πηγή":"Χρηματοδότηση: δεν έχει επιβεβαιωθεί"),make("p","Επιλεξιμότητα: έλεγχος στην πηγή"),make("p","Τελευταίος έλεγχος: "+x.checked_at.slice(0,10)+(x.carried_forward?" · προηγούμενη συλλογή":""),"meta"),make("p","Πηγή: "+x.source,"meta"));
    if(x.crosscheck_status==="deadline_agrees")card.append(make("p","Η προθεσμία συμφωνεί με τη δεύτερη πηγή · όχι πλήρης επαλήθευση","meta"));
    else if(x.crosscheck_status==="unavailable"||x.crosscheck_status==="inconclusive")card.append(make("p","Δεν επιβεβαιώθηκε από τον αρχικό διοργανωτή","meta"));
    if(x.original_url){try{const original=new URL(x.original_url);if(original.protocol==="https:"){const link=make("a","Αρχική πρόσκληση");link.href=original.href;link.target="_blank";link.rel="noopener noreferrer";card.append(link);}}catch{}}
    const a=make("a","Έλεγχος στην πηγή");a.href=u.href;a.target="_blank";a.rel="noopener noreferrer";card.append(a);target.append(card);
  }
}
async function discovery(){
  const target=el("discovery-results"), status=el("discovery-status");
  if(!target||!status)return;
  try{
    const r=await fetch("./discovery.json",{cache:"no-cache"});if(!r.ok)throw Error();
    const data=await r.json(), now=Date.now(), today=new Date().toISOString().slice(0,10);
    discoveries=data.opportunities.filter(x=>x.status==="automatic_unverified"&&x.deadline_hint>=today&&now-Date.parse(x.checked_at)<=172800000&&Date.parse(x.checked_at)<=now);
    renderDiscovery();
  }catch{status.textContent="Δεν υπάρχουν προσωρινά διαθέσιμα αποτελέσματα αυτόματης αναζήτησης.";}
}
["search","category","funding","audience","topic"].forEach(id=>el(id).addEventListener("input",()=>{render();renderDiscovery();}));
init();
discovery();
