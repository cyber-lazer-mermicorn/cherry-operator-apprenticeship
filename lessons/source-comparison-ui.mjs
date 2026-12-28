import {compareOffers} from "./source-comparison.mjs";
const el=id=>document.getElementById(id), form=el("lab"), link=el("export"), status=el("result");
let objectURL=null;
function clearResult() {
  if(objectURL!==null) URL.revokeObjectURL(objectURL);
  objectURL=null; link.hidden=true; link.removeAttribute("href"); status.textContent="";
}
const usd=cents=>"$"+(cents/100).toFixed(2);
form.addEventListener("input",clearResult);
form.addEventListener("submit",event=>{
  event.preventDefault(); clearResult();
  try {
    const data=compareOffers({item:el("item").value,basis:el("basis").value,offers:["a","b"].map(k=>({url:el(k+"-url").value,date:el(k+"-day").value,price:el(k+"-price").value,extras:el(k+"-extras").value}))});
    const totals=data.offers.map(o=>usd(o.total_cents));
    objectURL=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)+"\n"],{type:"application/json"}));
    link.href=objectURL; link.hidden=false;
    status.textContent="Totals: offer 1 "+totals[0]+"; offer 2 "+totals[1]+". "+(data.lower_total_offer===null?"They are equal.":"Offer "+data.lower_total_offer+" costs "+usd(data.difference_cents)+" less.");
  } catch(error) { status.textContent=error.message; }
});
window.addEventListener("pagehide",clearResult);
el("generate").disabled=false;
