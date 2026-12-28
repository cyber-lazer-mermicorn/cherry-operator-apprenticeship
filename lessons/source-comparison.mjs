// Record money in integer cents so displayed and exported totals always agree.
function cents(raw) {
  const s=String(raw).trim();
  if (!/^(?:0|[1-9]\d{0,7})(?:\.\d{1,2})?$/.test(s)) throw Error("Use a nonnegative USD amount with at most two decimal places (for example 12.50).");
  const [d,f=""]=s.split(".");
  return Number(d)*100+Number(f.padEnd(2,"0"));
}
function source(offer) {
  let url;
  try { url=new URL(offer.url); } catch { throw Error("Enter a valid public listing URL for each offer."); }
  if (!["https:","http:"].includes(url.protocol)||url.username||url.password) throw Error("Use an HTTP or HTTPS listing URL without credentials.");
  const day=String(offer.date);
  if (!/^\d{4}-\d{2}-\d{2}$/.test(day) || !Number.isFinite(Date.parse(day)) || new Date(day).toISOString().slice(0,10)!==day) throw Error("Enter a valid observation date for each offer.");
  const price=cents(offer.price), extras=cents(offer.extras);
  return {url:url.href,observed_on:day,item_price_cents:price,mandatory_extra_cents:extras,total_cents:price+extras};
}
export function compareOffers({item,basis,offers}) {
  if (typeof item!=="string"||!item.trim()||typeof basis!=="string"||!basis.trim()) throw Error("Describe the item and the basis for comparison.");
  if (!Array.isArray(offers)||offers.length!==2) throw Error("Two offers are required.");
  const [a,b]=offers.map(source);
  if(a.url.split("#")[0]===b.url.split("#")[0]) throw Error("Use two distinct listing URLs.");
  const diff=a.total_cents-b.total_cents;
  return {schema_version:1,artifact:"source-comparison",item:item.trim(),currency:"USD",offers:[a,b],lower_total_offer:diff===0?null:diff<0?1:2,difference_cents:Math.abs(diff),comparison_basis:basis.trim()};
}
