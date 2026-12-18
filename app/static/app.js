"use strict";
// All outside data is inserted as text, never as HTML.
const main = document.getElementById("main");
let view = 0; // increases on every page change, so old polling loops know to stop
let TYPES = {};

function h(tag, props, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (v === undefined || v === null || v === false) continue;
    if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k === "class") el.className = v;
    else if (k in el && k !== "list") el[k] = v;
    else el.setAttribute(k, v);
  }
  el.append(...kids.flat(3).filter(x => x !== null && x !== undefined && x !== false));
  return el;
}

const show = (...kids) => main.replaceChildren(...kids.flat(3).filter(Boolean));
const percent = p => p >= .999 ? "over 99.9%" : p < .001 ? "under 0.1%" : `${(p * 100).toFixed(1)}%`;

function out(url, text) { // external link, http(s) only
  if (!/^https?:\/\//i.test(url || "")) return h("span", {}, text);
  return h("a", { href: url, target: "_blank", rel: "noopener noreferrer" }, text);
}

async function api(path, options = {}) {
  if (options.body) options = { ...options, body: JSON.stringify(options.body), headers: { "Content-Type": "application/json" } };
  let res;
  try { res = await fetch("/api" + path, options); }
  catch { throw new Error("The app is not responding. Check that the container is running."); }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const detail = Array.isArray(data.detail) ? data.detail.map(d => `${d.loc.at(-1)}: ${d.msg}`).join("; ") : data.detail;
    throw Object.assign(new Error(detail || `Request failed (${res.status})`), { status: res.status });
  }
  return data;
}

function toast(text) {
  const t = document.getElementById("toast");
  t.textContent = text;
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => { t.textContent = ""; }, 5000);
}

const when = iso => iso ? new Date(iso).toLocaleString([], { dateStyle: "medium", timeStyle: "short" }) : "";
const plural = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;
const status = s => h("span", { class: `status ${s}` }, s[0] + s.slice(1).toLowerCase());

function table(heads, rows) {
  return h("div", { class: "scroll" }, h("table", {}, h("thead", {}, h("tr", {}, heads.map(x => h("th", { scope: "col" }, x)))),
    h("tbody", {}, rows.map(r => h("tr", {}, r.map(c => h("td", {}, c)))))));
}

function form(onsubmit, ...kids) {
  const error = h("p", { class: "error", role: "alert", hidden: true });
  const el = h("form", {
    onsubmit: async e => {
      e.preventDefault();
      const button = el.querySelector("button[type=submit]");
      error.hidden = true; button.disabled = true;
      try { await onsubmit(Object.fromEntries(new FormData(el)), el); }
      catch (err) { error.textContent = err.message; error.hidden = false; el.dispatchEvent(new CustomEvent("failed", { detail: err })); }
      finally { button.disabled = false; }
    },
  }, kids, error);
  return el;
}

// --- cases -------------------------------------------------------------------
async function casesPage() {
  const cases = await api("/cases");
  const create = form(async (d, el) => {
    const c = await api("/cases", { method: "POST", body: { ...d, confirmed: el.elements.confirmed.checked } });
    const draft = JSON.parse(sessionStorage.getItem("practice") || "null");
    if (draft) sessionStorage.setItem("pivot", JSON.stringify({ type: draft.type, value: draft.target }));
    sessionStorage.removeItem("practice");
    location.hash = `#/case/${c.id}`;
  },
    h("label", {}, "Case name", h("input", { name: "name", required: true, maxLength: 120 })),
    h("label", {}, "Purpose", h("span", { class: "hint" }, "The question you need answered. It appears in the report."),
      h("textarea", { name: "purpose", required: true, minLength: 10, maxLength: 1000 })),
    h("label", {}, "Authorization", h("span", { class: "hint" }, "For example: signed engagement letter, my own domain, training lab"),
      h("input", { name: "basis", required: true, minLength: 3, maxLength: 500 })),
    h("label", {}, "Scope (optional)", h("span", { class: "hint" }, "One per line: a domain (covers subdomains), an IP range, or an exact value. Lookups outside it need a written reason."),
      h("textarea", { name: "scope", placeholder: "example.com\n203.0.113.0/24" })),
    h("label", { class: "check" }, h("input", { type: "checkbox", name: "confirmed", required: true }),
      h("span", {}, "I am authorized to do this research and will use the results lawfully.")),
    h("button", { class: "primary", type: "submit" }, "Open case"));

  show(h("h1", {}, "Cases"), h("div", { class: "split" },
    h("section", {}, cases.length
      ? h("div", { class: "panel" }, table(["Case", "Lookups", "Opened"], cases.map(c => [
        [h("a", { href: `#/case/${c.id}` }, c.name), h("div", { class: "soft small" }, c.purpose)], c.lookups, when(c.created_at)])))
      : h("div", { class: "panel" }, h("p", {}, "No cases yet. Every lookup belongs to a case, so the reason for it is always on record."),
        h("p", {}, "New to this? ", h("a", { href: "#/learn/practice" }, "Start with a practice case"), " or ", h("a", { href: "#/learn" }, "learn the process"), "."))),
    h("section", { class: "panel" }, h("h2", {}, "New case"), create)));
  const draft = JSON.parse(sessionStorage.getItem("practice") || "null");
  if (draft) { // from Learn > Practice: fill the form, but the researcher still confirms it
    for (const k of ["name", "purpose", "scope"]) create.elements[k].value = draft[k];
    create.elements.basis.value = "Training exercise";
    create.elements.confirmed.focus();
    toast("Practice case filled in. Tick the box and open it.");
  }
}

async function casePage(id) {
  const c = await api(`/cases/${id}`);
  const reason = h("label", { hidden: true }, "Reason for going outside scope", h("input", { name: "justification", maxLength: 500 }));
  const preset = sessionStorage.getItem("pivot");
  sessionStorage.removeItem("pivot");
  const pivot = preset ? JSON.parse(preset) : {};
  const search = form(async d => {
    const r = await api(`/cases/${id}/lookups`, { method: "POST", body: d });
    location.hash = `#/lookup/${r.id}`;
  },
    h("div", { class: "row" },
      h("label", { class: "grow" }, "Look up", h("input", {
        name: "target", required: true, maxLength: 255, autocomplete: "off", spellcheck: false, value: pivot.value || "",
        placeholder: "Domain, IP, email, username, company, phone with +, CVE, VIN, coordinates...",
      })),
      h("label", {}, "Type", h("select", { name: "type" }, h("option", { value: "auto" }, "Detect"),
        Object.entries(TYPES).map(([k, v]) => h("option", { value: k, selected: k === pivot.type }, v)))),
      h("button", { class: "primary", type: "submit" }, "Look up")),
    reason);
  search.addEventListener("failed", e => { if (e.detail.status === 409) { reason.hidden = false; reason.querySelector("input").focus(); } });

  const note = form(async (d) => { await api(`/cases/${id}/notes`, { method: "POST", body: d }); await casePage(id); },
    h("label", {}, "Add a note", h("textarea", { name: "text", required: true, maxLength: 5000 })),
    h("button", { type: "submit" }, "Save note"));

  show(
    h("h1", {}, c.name), h("p", { class: "soft" }, c.purpose),
    h("section", { class: "panel" }, search),
    h("div", { class: "split" },
      h("section", { class: "panel" }, h("h2", {}, "Lookups"), c.lookups.length
        ? table(["Target", "Type", "State", "Started"], c.lookups.map(l => [
          h("a", { href: `#/lookup/${l.id}`, class: "mono" }, l.target), [TYPES[l.type], l.in_scope ? null : h("div", { class: "small flag" }, "outside scope")],
          h("span", { class: l.state }, l.state), when(l.started_at)]))
        : h("p", { class: "soft" }, "Nothing looked up yet.")),
      h("section", {},
        h("div", { class: "panel" }, h("h2", {}, "Details"),
          h("p", { class: "small" }, h("b", {}, "Authorization: "), c.basis),
          h("p", { class: "small" }, h("b", {}, "Scope: "), c.scope.split("\n").filter(Boolean).join(", ") || "no limits recorded"),
          h("div", { class: "row" },
            h("a", { class: "button", href: `/api/cases/${id}/report.md` }, "Download report"),
            h("a", { class: "button", href: `/api/cases/${id}/export.json` }, "Download data"),
            h("a", { class: "button", href: `#/map/${id}` }, "Show on map"))),
        h("div", { class: "panel" }, h("h2", {}, "Notes"), note,
          c.notes.map(n => h("p", { class: "small" }, h("span", { class: "soft" }, when(n.created_at)), h("br"), n.body))),
        h("button", {
          class: "danger", onclick: async () => {
            if (!confirm(`Delete "${c.name}" with all its results and evidence? The activity log keeps its entries. This cannot be undone.`)) return;
            try { await api(`/cases/${id}`, { method: "DELETE" }); location.hash = "#/"; toast("Case deleted"); } catch (e) { toast(e.message); }
          },
        }, "Delete case"))));
}

// --- one lookup ----------------------------------------------------------------
async function lookupPage(id) {
  const mine = view, open = new Set(), expanded = new Set();
  let filter = "ALL", last = null;

  function claimRow(r, c) {
    const key = `${c.claim}|${c.value}`;
    const body = () => h("div", { class: "body small" },
      c.status === "CONFLICT" && h("p", { class: "warn" }, "Other sources give a different value. Compare them before relying on either."),
      c.notes.map(n => h("p", { class: "soft" }, n)),
      h("ul", {}, c.support.map(s => h("li", {}, s.source, ` (reliability ${s.reliability}), `,
        s.origin ? `origin: ${s.origin}` : "origin not established, so not counted",
        s.link && [" · ", out(s.link, "view at source")],
        s.evidence_id && [" · ", h("a", { href: `/api/evidence/${s.evidence_id}` }, `evidence E${s.evidence_id}`)]))),
      c.pivot && h("button", {
        onclick: () => { sessionStorage.setItem("pivot", JSON.stringify(c.pivot)); location.hash = `#/case/${r.case_id}`; },
      }, `Look up ${c.pivot.value}`));
    const el = h("details", { class: "claim", open: open.has(key), ontoggle: () => {
      if (el.open) { open.add(key); if (!el.querySelector(".body")) el.append(body()); } else open.delete(key);
    } }, h("summary", {}, h("span", {}, c.claim), h("span", { class: "mono value" }, c.value), status(c.status),
      h("span", { class: "soft small origins", title: "Source reliability A-E, then confirmation 1-5" },
        `${c.rating} · ${c.origins.length ? plural(c.origins.length, "origin") : "origin unknown"}`)));
    if (open.has(key)) el.append(body());
    return el;
  }

  function claims(r) {
    const shown = r.claims.filter(c => filter === "ALL" || c.status === filter), groups = new Map();
    for (const c of shown) groups.set(c.claim, [...(groups.get(c.claim) || []), c]);
    const rows = [];
    for (const [name, list] of groups) {
      const all = expanded.has(name) || list.length <= 12;
      rows.push(...(all ? list : list.slice(0, 10)).map(c => claimRow(r, c)));
      if (!all) rows.push(h("p", { class: "small" }, h("button", { class: "link", onclick: () => { expanded.add(name); draw(last); } },
        `Show all ${list.length} under "${name}"`)));
    }
    return rows;
  }

  function pivotButton(r, pivot) {
    return h("button", { onclick: () => { sessionStorage.setItem("pivot", JSON.stringify(pivot)); location.hash = `#/case/${r.case_id}`; } }, "Look this up");
  }

  function next(r) { // suggestions, boundaries and matching free sites
    const g = r.guidance, groups = toolbox.filter(x => x.types.includes(r.type));
    return [h("h2", {}, "What to do next"),
      h("section", { class: "split next" },
        h("div", { class: "panel" }, g.steps.length ? h("ol", { class: "steps" }, g.steps.map(s => h("li", {}, h("b", {}, s.title),
          h("div", { class: "small" }, s.why), s.caution && h("div", { class: "small flag" }, s.caution), s.pivot && pivotButton(r, s.pivot))))
          : h("p", { class: "soft" }, "No further steps suggested. Check the free sites below, or go back to your question."),
        h("p", { class: "small soft" }, "Only follow a step if it helps answer your case's question.")),
        h("div", { class: "panel" }, h("h2", {}, "Boundaries here"),
          h("p", { class: "small" }, h("b", { class: "found" }, "Fine: "), g.boundary.fine),
          h("p", { class: "small" }, h("b", { class: "flag" }, "Pause: "), g.boundary.pause),
          h("p", { class: "small" }, h("b", { class: "failed" }, "Never: "), g.boundary.never),
          h("a", { class: "small", href: "#/learn/boundaries" }, "More on boundaries"))),
      groups.length > 0 && h("details", { class: "panel" }, h("summary", {}, `Free sites to check by hand (${groups.reduce((n, x) => n + x.tools.length, 0)})`),
        groups.map(x => [h("h3", {}, x.group), toolList(x.tools, r.target)]))];
  }

  function draw(r) {
    last = r;
    const scroll = window.scrollY, running = r.state === "running";
    const finished = r.runs.filter(x => x.status !== "running").length;
    const bad = r.runs.filter(x => ["failed", "partial"].includes(x.status));
    const count = s => r.claims.filter(c => c.status === s).length;
    show(
      h("p", {}, h("a", { href: `#/case/${r.case_id}` }, "Back to case")),
      h("h1", { class: "mono" }, r.target),
      h("p", { class: "soft" }, `${TYPES[r.type]} · ${when(r.started_at)}`, r.in_scope ? "" : ` · outside scope: ${r.justification}`),
      running && h("div", { role: "status" }, h("progress", { max: r.runs.length, value: finished }),
        h("p", { class: "small soft" }, `${finished} of ${r.runs.length} sources have answered. Ratings can change until all are in.`)),
      r.state === "interrupted" && h("p", { class: "warn" }, "The app restarted during this lookup, so results are incomplete. Run it again."),
      !running && bad.length > 0 && h("p", { class: "warn" },
        `${bad.map(b => b.source).join(", ")} did not fully answer. Missing results from ${bad.length === 1 ? "it" : "them"} do not mean nothing exists.`),
      h("div", { class: "filters", role: "group", "aria-label": "Filter by status" },
        [["ALL", `All ${r.claims.length}`], ...["CONFLICT", "CORROBORATED", "AUTHORITATIVE", "LEAD"].map(s => [s, `${s[0] + s.slice(1).toLowerCase()} ${count(s)}`])]
          .map(([s, text]) => h("button", { "aria-pressed": String(filter === s), onclick: () => { filter = s; draw(last); } }, text))),
      h("section", { class: "panel" }, r.claims.length ? claims(r) : h("p", { class: "soft" }, running ? "Waiting for the first answers." : "No source returned anything. Check the coverage below before concluding there is nothing.")),
      r.guidance && next(r),
      h("h2", {}, "Coverage"),
      h("section", { class: "panel" }, table(["Source", "Result", "Detail", "Time"], r.runs.map(x => [x.source,
        h("span", { class: x.status.split(" ")[0] }, x.status), x.message || "", x.seconds === null ? "" : `${x.seconds.toFixed(1)} s`]))),
      h("h2", {}, "Evidence"),
      h("section", { class: "panel" }, r.evidence.length ? table(["ID", "Source", "Retrieved", "SHA-256", ""], r.evidence.map(e => [
        h("a", { href: `/api/evidence/${e.id}` }, `E${e.id}`), e.source, when(e.fetched_at), h("span", { class: "mono", title: e.sha256 }, e.sha256.slice(0, 16) + "…"),
        h("button", { class: "link", onclick: async () => {
          try { const v = await api(`/evidence/${e.id}/verify`); toast(v.intact ? `E${e.id} is unchanged since it was saved.` : `E${e.id} has been changed or is missing.`); }
          catch (err) { toast(err.message); }
        } }, "Check integrity")])) : h("p", { class: "soft" }, "None yet.")));
    window.scrollTo(0, scroll);
  }

  const toolbox = await api("/toolbox");
  let seen = -1;
  for (;;) {
    const r = await api(`/lookups/${id}`);
    if (view !== mine) return;
    const done = r.runs.filter(x => x.status !== "running").length;
    if (done !== seen || r.state !== "running") draw(r); // redraw only on news, so it doesn't interrupt reading
    seen = done;
    if (r.state !== "running") return;
    await new Promise(ok => setTimeout(ok, 1200));
    if (view !== mine) return;
  }
}

// --- map -------------------------------------------------------------------------
async function mapPage(caseId) {
  const cases = await api("/cases");
  const note = h("div", { class: "small soft", role: "status" });
  const layers = {}, messages = {};
  const COLORS = { quakes: "#d2691e", events: "#b3261e", disasters: "#7b3fa0", weather: "#4a5f9e", fires: "#e0a100", aircraft: "#1769aa", case: "#17806d" };
  const say = () => note.replaceChildren(...Object.values(messages).map(m => h("div", {}, m)));

  async function load(name, path, label) {
    const box = document.getElementById(`layer-${name}`);
    messages[name] = `${label}: loading`; say();
    try {
      const raw = await api(path);
      const data = Array.isArray(raw) ? { items: raw, warnings: [] } : raw;
      layers[name]?.remove();
      if (box && !box.checked) { delete messages[name]; say(); return; }
      layers[name] = L.layerGroup(data.items.map(i => L.circleMarker([i.lat, i.lon], {
        radius: name === "quakes" ? 3 + i.mag : name === "fires" ? 3 : 6, color: COLORS[name], weight: i.sources.length > 1 ? 3 : 1, fillOpacity: .45,
      }).bindPopup(() => h("div", {}, h("b", {}, i.title), h("div", {}, i.detail),
        h("div", {}, `${i.sources.length > 1 ? "Reported by" : "Single source:"} ${i.sources.join(" and ")}`),
        i.time && h("div", {}, when(i.time)), out(i.link, "View at source"))))).addTo(map);
      const both = data.items.filter(i => i.sources.length > 1).length;
      messages[name] = `${label}: ${data.items.length} shown, ${both} reported by more than one source. ${data.warnings.join(". ")}`;
      if (name === "case" && data.items.length) map.fitBounds(L.latLngBounds(data.items.map(i => [i.lat, i.lon])).pad(.3), { maxZoom: 7 });
    } catch (e) { messages[name] = `${label}: ${e.message}`; if (box) box.checked = false; }
    say();
  }

  function toggle(name, label, path, checked) {
    return h("label", { class: "check" }, h("input", {
      type: "checkbox", id: `layer-${name}`, checked, onchange: e => {
        if (e.target.checked) load(name, path(), label); else { layers[name]?.remove(); delete messages[name]; say(); }
      },
    }), h("span", { class: `swatch ${name}` }), label);
  }
  const aircraftPath = () => {
    const c = map.getCenter().wrap(), nm = Math.round(c.distanceTo(map.getBounds().getNorthEast()) / 1852);
    return `/map/aircraft?lat=${c.lat}&lon=${c.lng}&nm=${Math.max(5, Math.min(250, nm))}`;
  };
  const pick = h("select", { "aria-label": "Case locations", onchange: () => { layers.case?.remove(); if (pick.value) load("case", `/cases/${pick.value}/points`, "Case"); else { delete messages.case; say(); } } },
    h("option", { value: "" }, "No case"), cases.map(c => h("option", { value: c.id, selected: String(c.id) === caseId }, c.name)));

  show(h("h1", {}, "Map"),
    h("p", { class: "soft" }, "Public event feeds. A thicker ring means more than one source reports it."),
    h("div", { class: "layers" },
      toggle("quakes", "Earthquakes (24 h)", () => "/map/quakes", true),
      toggle("events", "Natural events", () => "/map/events", false),
      toggle("disasters", "Disaster alerts", () => "/map/disasters", false),
      toggle("weather", "US severe weather", () => "/map/weather", false),
      toggle("fires", "Satellite heat detections", () => "/map/fires", false),
      toggle("aircraft", "Aircraft near map center", aircraftPath, false),
      h("button", { onclick: () => { document.getElementById("layer-aircraft").checked = true; load("aircraft", aircraftPath(), "Aircraft near map center"); } }, "Refresh aircraft here"),
      h("span", { class: "row center" }, h("span", { class: "swatch case" }), pick)),
    h("div", { id: "map" }), note);

  const map = L.map("map", { worldCopyJump: true }).setView([25, 0], 2);
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 18, attribution: "© OpenStreetMap contributors" }).addTo(map);
  load("quakes", "/map/quakes", "Earthquakes (24 h)");
  if (pick.value) load("case", `/cases/${pick.value}/points`, "Case");
}

// --- CVE triage --------------------------------------------------------------------
async function triagePage() {
  const result = h("section", { "aria-live": "polite" });
  show(h("h1", {}, "CVE triage"),
    h("p", { class: "soft" }, "Paste CVE numbers, a scanner export or an article. Each CVE is sorted by confirmed exploitation, severity and likelihood of exploitation."),
    h("div", { class: "panel" }, form(async d => {
      result.replaceChildren(h("p", { class: "soft" }, "Checking CISA, FIRST and CVE.org."));
      let r;
      try { r = await api("/triage", { method: "POST", body: d }); } catch (e) { result.replaceChildren(); throw e; }
      result.replaceChildren(
        r.warnings.length ? h("p", { class: "warn" }, r.warnings.join(". ")) : "",
        h("div", { class: "panel" }, table(["CVE", "Priority", "CVSS", "EPSS", "Why"], r.rows.map(x => [
          [out(`https://www.cve.org/CVERecord?id=${x.cve}`, x.cve), h("div", { class: "small soft" }, x.title)], h("b", {}, x.label),
          [x.cvss === null ? "none" : x.cvss.toFixed(1), x.disagree && h("div", { class: "small error" }, x.scores.map(s => `${s.origin} ${s.score}`).join(", "))],
          x.epss === null ? "none" : percent(x.epss),
          [x.action, x.kev_added && h("div", { class: "small soft" }, `In CISA's exploited list since ${x.kev_added}${x.ransomware ? "; used in ransomware" : ""}.`)]]))),
        h("p", { class: "small soft" }, "CVSS is the highest score published by the vendor or CISA. NVD's own score appears in a full CVE lookup inside a case."));
    },
      h("label", {}, "Text containing CVEs", h("textarea", { name: "text", required: true, rows: 5, placeholder: "CVE-2021-44228, CVE-2024-3094" })),
      h("button", { class: "primary", type: "submit" }, "Triage"))), result);
}

// --- toolbox, sources, activity -------------------------------------------------------
const toolList = (tools, value) => h("div", { class: "tools" }, tools.map(t => {
  const fill = value && t.template;
  return h("div", {}, out(fill ? t.template.replace("{q}", encodeURIComponent(value)) : t.url, t.name), fill && h("span", { class: "small soft" }, " (filled in)"),
    h("div", { class: "small soft" }, t.note), h("div", { class: "small access" }, t.access));
}));

async function toolboxPage() {
  const groups = await api("/toolbox");
  const list = h("div");
  const q = h("input", { type: "search", oninput: draw, placeholder: "example.com", spellcheck: false });
  const find = h("input", { type: "search", oninput: draw });
  function draw() {
    const value = q.value.trim(), word = find.value.trim().toLowerCase();
    list.replaceChildren(...groups.map(g => {
      const tools = g.tools.filter(t => !word || `${g.group} ${t.name} ${t.note}`.toLowerCase().includes(word));
      return tools.length ? h("section", {}, h("h2", {}, g.group), g.note && h("p", { class: "small soft" }, g.note), toolList(tools, value)) : "";
    }));
    if (!list.textContent) list.replaceChildren(h("p", { class: "soft" }, "No tool matches that."));
  }
  show(h("h1", {}, "Toolbox"),
    h("p", { class: "soft" }, "Free sites to check by hand. Some also sell upgrades. You never need one here, so if a site asks for payment, pick another. Links open the site directly, so it can see your visit. Nothing here is saved to a case; add a note with what you find."),
    h("div", { class: "row panel" }, h("label", { class: "grow" }, "Value to fill in where a site supports it", q), h("label", { class: "grow" }, "Find a tool", find)), list);
  draw();
}

async function sourcesPage() {
  const sources = await api("/sources");
  show(h("h1", {}, "Sources"),
    h("p", { class: "soft" }, "Every service the app can query, how reliable it is rated, and what it is told. The target itself is never contacted or scanned."),
    h("div", { class: "panel" }, table(["Source", "Covers", "Reliability", "What is sent", "Status"], sources.map(s => [
      s.name, s.types.map(t => TYPES[t]).join(", "), s.reliability, s.sends,
      s.ready ? h("span", { class: "found" }, "ready") : h("span", { class: "skipped" }, "add ", h("span", { class: "mono" }, s.key), " to .env")]))));
}

async function activityPage() {
  const { check, entries } = await api("/log");
  show(h("h1", {}, "Activity"),
    h("p", { class: check.ok ? "soft" : "error" }, check.ok
      ? `${plural(check.entries, "entry").replace("entrys", "entries")}, hash chain intact. Editing or removing an earlier entry would break the chain.`
      : `The log has been altered. The chain breaks at entry ${check.broken_at}.`),
    h("div", { class: "panel" }, entries.length ? table(["Time", "Case", "Action", "Detail"], entries.map(e => [when(e.at), e.case_id ?? "", e.action, h("span", { class: "mono" }, e.detail)]))
      : h("p", { class: "soft" }, "Nothing recorded yet.")));
}

// --- learn -----------------------------------------------------------------------------
async function learnPage(tab = "process") {
  const d = await fetch("learn.json").then(r => r.json());
  const list = items => h("ul", {}, items.map(x => h("li", {}, x)));
  const tabs = { process: "Process", playbooks: "Playbooks", boundaries: "Boundaries", practice: "Practice", words: "Words" };
  const pages = {
    process: () => [h("p", { class: "soft" }, "Good research is a loop, not a pile of searches. Each step has a job."),
      h("div", { class: "cards" }, d.process.map(s => h("section", { class: "panel" }, h("h2", {}, s.title), h("p", {}, s.text), h("p", { class: "small" }, h("b", {}, "In this app: "), s.app)))),
      h("h2", {}, "How to judge what you find"), h("div", { class: "panel" }, table(["Part", "Meaning"], d.rating.map(([a, b]) => [h("b", {}, a), b])))],
    playbooks: () => [h("p", { class: "soft" }, "Each playbook shows how one result feeds the next search."),
      d.playbooks.map(p => h("details", { class: "panel" }, h("summary", {}, h("b", {}, p.title), h("span", { class: "soft" }, ` · start with: ${p.start.toLowerCase()}`)),
        h("p", {}, p.question), table(["Step", "What you get", "How to use it"], p.steps.map((s, i) => [`${i + 1}. ${s[0]}`, s[1], s[2]])),
        h("p", { class: "warn" }, p.stop)))],
    boundaries: () => [h("p", { class: "soft" }, "Being able to find something does not mean you should."),
      h("section", { class: "panel" }, h("h2", {}, "Ask before every search"), list(d.before)),
      h("div", { class: "cards" }, h("section", { class: "panel" }, h("h2", { class: "found" }, "Usually fine"), list(d.boundaries.fine)),
        h("section", { class: "panel" }, h("h2", { class: "flag" }, "Pause and get advice"), list(d.boundaries.pause)),
        h("section", { class: "panel" }, h("h2", { class: "failed" }, "Never"), list(d.boundaries.stop))),
      h("h2", {}, "What would you do?"), d.scenarios.map(([q, a]) => h("details", { class: "panel" }, h("summary", {}, q), h("p", {}, a))),
      h("h2", {}, "The law"), h("div", { class: "panel" }, list(d.laws))],
    practice: () => [h("p", { class: "soft" }, "Safe, public targets. Try to answer the questions before moving on."),
      h("div", { class: "cards" }, d.practice.map(p => h("section", { class: "panel" }, h("h2", {}, p.title), h("p", { class: "mono" }, p.target), list(p.look),
        h("button", { onclick: () => { sessionStorage.setItem("practice", JSON.stringify(p)); location.hash = "#/"; } }, "Set up this case"))))],
    words: () => h("div", { class: "panel" }, table(["Word", "Meaning"], d.words.map(([a, b]) => [h("b", {}, a), b]))),
  };
  const current = pages[tab] ? tab : "process";
  show(h("h1", {}, "Learn"), h("nav", { class: "tabs", "aria-label": "Learn" }, Object.entries(tabs).map(([k, v]) =>
    h("a", { href: `#/learn/${k}`, "aria-current": k === current ? "page" : null }, v))), pages[current]());
}

// --- routing ------------------------------------------------------------------------------
const ROUTES = { "": casesPage, case: casePage, lookup: lookupPage, map: mapPage, triage: triagePage, toolbox: toolboxPage, learn: learnPage, sources: sourcesPage, activity: activityPage };
async function route() {
  view++;
  const [name = "", arg] = location.hash.replace(/^#\/?/, "").split("/");
  const nav = ["case", "lookup"].includes(name) ? "" : name;
  document.querySelectorAll("header nav a").forEach(a => a.getAttribute("href") === `#/${nav}` ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current"));
  const mine = view;
  try {
    if (!Object.keys(TYPES).length) TYPES = await api("/types");
    await (ROUTES[name] || casesPage)(arg);
  } catch (e) {
    if (view === mine) show(h("h1", {}, "Could not load this page"), h("p", { class: "error" }, e.message), h("button", { onclick: route }, "Try again"));
  }
}
addEventListener("hashchange", () => { route(); scrollTo(0, 0); main.focus({ preventScroll: true }); });
route();
