// Shared calculators: a vacancy tax that pays for incentives to house people leaving shelters.
// Used by index.html and property-map.html. Needs PROPERTY (data/property_layers.js).
// Each page supplies inputs vtRate, vtScope, cHH, cInc, cTake, cMonths and output boxes
// vtOut, calcOut, balOut; an optional #balHeadline gets a one-sentence summary.
// Exposes CALC for the map's popups.
const CALC = (function () {
  if (typeof PROPERTY === "undefined") return null;
  const $ = id => document.getElementById(id);
  const usd = v => "$" + Math.round(v).toLocaleString();
  const num = id => Math.max(0, Number($(id).value) || 0);
  const line = (a, b, cls) => `<div${cls ? ` class="${cls}"` : ""}><span>${a}</span><b>${b}</b></div>`;

  // Vacant homes: residential uses on the city's vacant-property list
  const RES_USES = new Set(["Single Family", "2-5 Family", "Residential Condo", "Apartments", "Combination"]);
  const isRes = v => RES_USES.has(v.use);
  const RES_UNITS = PROPERTY.vacant.filter(isRes).reduce((a, v) => a + (v.units || 0), 0);

  // Taxable vacant buildings: has an assessed value, owner not tax-exempt, not the
  // Providence Place tax-agreement parcels, and each address/value counted once.
  const EXEMPT_USES = new Set(["Vote of City", "School", "Church", "Charitable", "Municipal"]);
  const seen = new Set();
  const TAXABLE = PROPERTY.vacant.filter(v => {
    if (!v.total || EXEMPT_USES.has(v.use)) return false;
    const k = v.addr + "|" + v.total;
    if (seen.has(k)) return false;
    seen.add(k);
    return true;
  });
  const isTaxable = v => TAXABLE.includes(v);

  const vtRate = () => num("vtRate") / 100;
  const incentives = () => ({ hh: num("cHH"), inc: num("cInc"), take: Math.min(100, num("cTake")) / 100, months: num("cMonths") || 1 });

  function compute() {
    const rate = vtRate(), c = incentives();
    const list = $("vtScope").value === "res" ? TAXABLE.filter(isRes) : TAXABLE;
    const value = list.reduce((a, v) => a + v.total, 0);
    const resValue = list.filter(isRes).reduce((a, v) => a + v.total, 0);
    const revenue = value * rate;
    const offered = Math.round(RES_UNITS * c.take);
    const housed = Math.min(c.hh, offered);
    const cost = housed * c.inc * c.months;
    // Units rented to the city are no longer vacant, so their owners stop paying the tax
    const yearly = revenue - c.take * resValue * rate;
    const raised = (yearly * c.months) / 12;
    const perHH = c.inc * 12;
    return { rate, c, list, value, revenue, offered, housed, cost, yearly, raised,
      gap: raised - cost, canFund: perHH ? Math.floor(yearly / perHH) : 0,
      covered: cost ? raised / cost : null,
      // tax rate at which the tax exactly covers the incentives
      breakEven: cost && value - c.take * resValue > 0 ? (cost * 12) / c.months / (value - c.take * resValue) : null };
  }

  function draw() {
    const r = compute(), c = r.c;
    $("vtOut").innerHTML =
      line("Properties taxed", r.list.length.toLocaleString()) +
      line("Total assessed value", usd(r.value)) +
      line("Average tax per property", usd(r.list.length ? r.revenue / r.list.length : 0)) +
      line("Revenue per year", usd(r.revenue), "big");
    $("calcOut").innerHTML =
      line("Vacant housing units", Math.round(RES_UNITS).toLocaleString()) +
      line("Units owners offer", r.offered.toLocaleString()) +
      line("Households housed", r.housed.toLocaleString()) +
      line("Still in shelter", Math.max(0, c.hh - r.housed).toLocaleString()) +
      line("Cost per household", usd(c.inc * c.months)) +
      line("Total incentive cost", usd(r.cost), "big");
    $("balOut").innerHTML =
      line(`Tax raised over ${c.months} months`, usd(r.raised)) +
      line(`Incentives paid over ${c.months} months`, usd(r.cost)) +
      line("Share of incentives the tax covers", r.covered == null ? "n/a" : Math.round(r.covered * 100) + "%") +
      line("Households the tax can fund", r.canFund.toLocaleString()) +
      line("Tax rate that exactly pays for it", r.breakEven == null ? "n/a" : (r.breakEven * 100).toFixed(2) + "%") +
      line(r.gap >= 0 ? "Surplus" : "Shortfall", usd(Math.abs(r.gap)), "big " + (r.gap >= 0 ? "ok" : "short"));
    const head = $("balHeadline");
    if (head) {
      head.className = "bal-headline " + (r.gap >= 0 ? "ok" : "short");
      head.innerHTML = r.cost === 0
        ? "Set the incentive inputs to see whether the tax covers them."
        : r.gap >= 0
          ? `The vacancy tax pays for all of it: <b>${usd(r.raised)}</b> raised against <b>${usd(r.cost)}</b> in incentives, housing <b>${r.housed.toLocaleString()}</b> households, with <b>${usd(r.gap)}</b> left over.`
          : `The vacancy tax pays for <b>${Math.round(r.covered * 100)}%</b> of the incentives: <b>${usd(r.raised)}</b> raised against <b>${usd(r.cost)}</b>. A rate of <b>${(r.breakEven * 100).toFixed(2)}%</b> would cover it all.`;
    }
  }

  ["vtRate", "vtScope", "cHH", "cInc", "cTake", "cMonths"].forEach(id => {
    $(id).addEventListener("input", draw);
    $(id).addEventListener("change", draw);
  });
  draw();
  return { isRes, isTaxable, vtRate, incentives, RES_UNITS };
})();
