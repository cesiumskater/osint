"use strict";
// All outside data is inserted as text, never as HTML.
const main = document.getElementById("main");
let view = 0; // increases on every page change, so old polling loops know to stop
let TYPES = {};
let BOX = null; // the tool and education folders, as read by the server

function h(tag, props, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (v === undefined || v === null || v === false) continue;
    if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k === "class") el.className = v;
    else if (k in el && k !== "list") el[k] = v;
    else el.setAttribute(k, v);
  }
  el.append(...kids.flat(Infinity).filter(x => x !== null && x !== undefined && x !== false));
  return el;
}

const show = (...kids) => main.replaceChildren(...kids.flat(Infinity).filter(Boolean));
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
const anchor = title => title.toLowerCase().replace(/[^\w\- ]/g, "").replaceAll(" ", "-"); // same rule as app/toolbox.py
const lower = s => /^(?!Windows )[A-Z][a-z ]/.test(s) ? s[0].toLowerCase() + s.slice(1) : s; // "Email" to "email", but "IP address" and "Windows event logs" stay
const status = s => h("span", { class: `status ${s}` }, s[0] + s.slice(1).toLowerCase());

function table(heads, rows) {
  const box = h("div", { class: "scroll" }, h("table", {}, h("thead", {}, h("tr", {}, heads.map(x => h("th", { scope: "col" }, x)))),
    h("tbody", {}, rows.map(r => h("tr", {}, r.map(c => h("td", {}, c)))))));
  if (!box.querySelector("a, button")) box.tabIndex = 0; // nothing inside takes the focus, so let the arrow keys scroll the table itself
  return box;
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

  const waiting = JSON.parse(sessionStorage.getItem("pivot") || "null");
  show(h("h1", {}, "Cases"),
    waiting && h("p", { class: "warn" }, "Open a case to look up ", h("b", { class: "mono" }, waiting.value), ". It will be filled in for you."),
    h("div", { class: "split" },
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
            try { await api(`/cases/${id}`, { method: "DELETE" }); location.hash = "#/cases"; toast("Case deleted"); } catch (e) { toast(e.message); }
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
    const g = r.guidance;
    return [h("h2", {}, "What to do next"),
      h("section", { class: "split next" },
        h("div", { class: "panel" }, g.steps.length ? h("ol", { class: "steps" }, g.steps.map(s => h("li", {}, h("b", {}, s.title),
          h("div", { class: "small" }, s.why), s.caution && h("div", { class: "small flag" }, s.caution), s.pivot && pivotButton(r, s.pivot))))
          : h("p", { class: "soft" }, "No further steps suggested. Check the tools below, or go back to your question."),
        h("p", { class: "small soft" }, "Only follow a step if it helps answer your case's question.")),
        h("div", { class: "panel" }, h("h2", {}, "Boundaries here"),
          h("p", { class: "small" }, h("b", { class: "found" }, "Fine: "), g.boundary.fine),
          h("p", { class: "small" }, h("b", { class: "flag" }, "Pause: "), g.boundary.pause),
          h("p", { class: "small" }, h("b", { class: "failed" }, "Never: "), g.boundary.never),
          h("a", { class: "small", href: "#/learn/boundaries" }, "More on boundaries"))),
      byHand.length > 0 && h("details", { class: "panel" }, h("summary", {}, `Tools to check by hand (${byHand.length})`), valueTools(byHand, r.target))];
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

  let seen = -1, byHand = null;
  for (;;) {
    const r = await api(`/lookups/${id}`);
    byHand ??= (await api("/find", { method: "POST", body: { text: r.target, type: r.type } })).tools;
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
        h("p", { class: "small soft" }, "CVSS is the highest score published by the vendor or CISA. NVD's own score, if it gave one, appears in a full CVE lookup inside a case."));
    },
      h("label", {}, "Text containing CVEs", h("textarea", { name: "text", required: true, rows: 5, placeholder: "CVE-2021-44228, CVE-2024-3094" })),
      h("button", { class: "primary", type: "submit" }, "Triage"))), result);
}

// --- tools: one row each, everywhere they appear ----------------------------------------
const paid = access => access.startsWith("(");
const toolRow = (t, where) => h("li", { class: where ? "tool placed" : "tool" },
  h("div", { class: "name" }, out(t.url, t.name), paid(t.access) && h("span", { class: "paid" }, ` ${t.access}`), t.access === "free account" && h("div", { class: "access" }, "free account")),
  h("div", {}, t.note, t.use && h("div", { class: "use" }, `Use it to ${t.use}.`)),
  where && h("a", { class: "where", href: where.href }, where.text));
const toolRows = (tools, where) => h("ul", { class: "tools" }, tools.map(t => toolRow(t, where && where(t))));
const inTools = t => ({ href: `#/tools/${t.path.join("/")}`, text: `${t.titles[1]}: ${lower(t.titles[2])}` });
const inEducation = t => ({ href: `#/education/${t.path.join("/")}`, text: t.titles[0] });

function firstRows(tools, most) { // the server puts the best tool for each job first, so the rest can wait behind a button
  if (tools.length <= most + 2) return toolRows(tools, inTools);
  const list = toolRows(tools.slice(0, most), inTools), rest = tools.slice(most);
  const more = h("button", { type: "button", class: "more", onclick: () => {
    const rows = rest.map(t => toolRow(t, inTools(t)));
    list.append(...rows); more.remove(); rows[0].querySelector("a").focus();
  } }, `Show ${rest.length} more`);
  return [list, more];
}

function valueTools(tools, value) { // ready to open first, then the ones that need a paste
  const [ready, byHand] = [tools.filter(t => t.filled), tools.filter(t => !t.filled)];
  return [ready.length > 0 && [h("h2", {}, "Open with ", h("span", { class: "mono" }, value), " filled in"), firstRows(ready, 10)],
    byHand.length > 0 && [h("h2", {}, ready.length ? "Paste it in yourself" : "Tools that take it"), firstRows(byHand, ready.length ? 5 : 10)]];
}

const allTools = () => BOX.areas.flatMap(a => a.categories.flatMap(c => c.groups.flatMap(g => g.tools)));
function linkTools(text) { // "Read scam reports (Chainabuse)": the names at the end become links
  const [, job, names] = text.match(/^(.*) \(([^)]+)\)$/) || [];
  const tools = names?.split(", ").map(n => allTools().find(t => t.name === n));
  return tools?.every(Boolean) ? [job, " (", tools.map((t, i) => [i > 0 && ", ", out(t.url, t.name)]), ")"] : text;
}

// --- front page: search on top, the whole directory below ---------------------------------
const EXAMPLES = ["who owns this website", "is this link safe", "track ransomware groups", "hunt for lateral movement", "8.8.8.8"];
const FOOT = "Links open the tool's own site, which can see your visit. The app does not save what you type, and it leaves this computer only when you open a link.";

const subLinks = (base, groups) => h("div", { class: "subs" }, groups.map((g, i) => [i > 0 && ", ", h("a", { href: `${base}/${g.slug}` }, g.title)]));
const categoryList = area => h("ul", { class: "index" }, area.categories.map(c => {
  const base = `#/tools/${area.slug}/${c.slug}`;
  return h("li", {}, h("a", { class: "cat", href: base }, c.title), subLinks(base, c.groups));
}));

const isPath = page => page.title.startsWith("Become"); // a career path has steps in order; the other pages do not
function educationPaths(heading) { // "h3" below the Education heading of the front page, "h2" on the page of its own
  return h("div", { class: "columns four" }, BOX.education.map(p => h("section", {},
    h(heading, { class: "career" }, h("a", { class: "cat", href: `#/education/${p.slug}` }, p.title)), h("p", { class: "small soft" }, p.note),
    h(isPath(p) ? "ol" : "ul", { class: "path" }, p.groups.map(g => h("li", {}, h("a", { href: `#/education/${p.slug}/${g.slug}` }, g.title)))))));
}

function results(r) {
  const path = r.learning && BOX.education.find(p => p.slug === r.education[0]?.path[0] && isPath(p));
  const education = r.education.length > 0 && h("section", { class: r.learning ? "" : "learn" }, h("h2", {}, "Education"),
    h("p", { class: "soft" }, "Courses, practice and reading. These are not tools.", path && [" For every step in order, see ", h("a", { href: `#/education/${path.slug}` }, lower(path.title)), "."]),
    toolRows(r.education, inEducation));
  const guides = r.guides.length > 0 && h("section", {}, h("h2", {}, "Step by step"),
    h("ul", { class: "tools" }, r.guides.map(g => h("li", { class: "tool" }, h("div", { class: "name" }, h("a", { href: `#/learn/playbooks/${g.slug}` }, g.name)), h("div", {}, g.question)))));
  if (r.problem) return [h("p", { class: "warn" }, r.problem)];
  if (r.value) {
    return [h("div", { class: "row center found-value" },
      h("p", {}, h("b", { class: "mono" }, r.value.value), ` looks like ${/^(?!us)[aeiou]/i.test(r.value.name) ? "an" : "a"} ${lower(r.value.name)}.`),
      h("button", { onclick: () => { sessionStorage.setItem("pivot", JSON.stringify(r.value)); location.hash = "#/cases"; } }, "Look it up in a case")),
    r.named.length > 0 && [h("h2", {}, "Looking for the tool itself?"), toolRows(r.named, inTools)], valueTools(r.tools, r.value.value), guides];
  }
  if (!r.tools.length && !r.education.length) {
    return [h("p", { class: "nothing-here" }, "No tool here is described that way. Try what you have (a link, an email address, a photo) or what you want to know (who owns it, is it safe)."),
      r.names.length > 0 && [h("h2", {}, "Is it the name of a group, malware, flaw, company or person?"), h("p", { class: "soft" }, "Search for it with one of these."), toolRows(r.names, inTools)]];
  }
  const tools = r.tools.length > 0 && h("section", {}, h("h2", {}, r.learning ? "Tools" : "Best matches"), toolRows(r.tools, inTools));
  return [r.meaning && h("p", { class: "meaning" }, h("b", {}, r.meaning.word), ": ", r.meaning.meaning), r.learning ? [education, guides, tools] : [tools, guides, education]];
}

async function homePage() {
  // The question lives in this tab only, not in the address: a target's email does not belong in the browser history.
  const query = history.state?.q || "", mine = view, count = allTools().length;
  const answer = h("div", { id: "answer", hidden: true });
  const status = h("p", { class: "sr", role: "status" });
  const kind = h("span", { class: "kind", hidden: true });
  const input = h("input", { type: "search", id: "q", autocomplete: "off", spellcheck: false, maxLength: 300, value: query,
    placeholder: matchMedia("(max-width: 600px)").matches ? "Describe it, or paste a link or IP" : "Describe it, name a tool, or paste an address, link, email or hash", "aria-describedby": "try" });
  const browse = h("div", {},
    h("div", { class: "columns" }, BOX.areas.map(a => h("section", {}, h("h2", {}, h("a", { href: `#/tools/${a.slug}` }, a.title)),
      h("p", { class: "small soft" }, a.note), categoryList(a)))),
    h("section", { class: "education" }, h("h2", {}, h("a", { href: "#/education" }, "Education")),
      h("p", { class: "soft" }, "Courses, books and practice from the people who made them, kept apart from the tools. New here? ", h("a", { href: "#/learn" }, "See how research works"), " first."),
      educationPaths("h3")));

  let asked = 0, timer;
  async function ask() {
    if (view !== mine) return; // left the page with a keystroke still waiting
    const text = input.value.trim(), turn = ++asked;
    history.replaceState(text ? { q: text } : null, "");
    if (!text) { answer.hidden = kind.hidden = true; browse.hidden = false; status.textContent = ""; return; }
    let r;
    try { r = await api("/find", { method: "POST", body: { text: input.value } }); }
    catch (e) { r = null; if (turn === asked && view === mine) answer.replaceChildren(h("p", { class: "error", role: "alert" }, e.message)); }
    const found = r && !r.problem && (r.value || r.tools.length || r.education.length);
    if (r && !found) await new Promise(ok => setTimeout(ok, 500)); // half a word finds nothing, so let you finish it
    if (turn !== asked || view !== mine || input.value.trim() !== text) return; // a later keystroke has a newer answer
    if (r) answer.replaceChildren(...results(r).flat(Infinity).filter(Boolean));
    kind.textContent = r?.value?.name || ""; kind.hidden = !r?.value;
    status.textContent = r ? r.problem || `${plural([r.named, r.tools, r.education, r.names].flat().length, "result")} found` : "";
    answer.hidden = false; browse.hidden = true;
  }
  input.addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(ask, 90); });

  show(h("form", { class: "ask", role: "search", onsubmit: e => { e.preventDefault(); answer.querySelector("a")?.focus(); } },
    h("h1", {}, h("label", { for: "q" }, "What are you trying to find out?")),
    h("div", { class: "field" }, input, kind),
    h("p", { class: "small soft", id: "try" }, "Try ", EXAMPLES.map((x, i) => [i > 0 && ", ", h("button", { type: "button", class: "link", onclick: () => { input.value = x; input.focus(); ask(); } }, x)]))),
  status, answer, browse, h("p", { class: "small soft foot" }, `${count} tools, free unless marked `, h("span", { class: "paid" }, "(paid tool)"), ". ", FOOT));
  if (query) await ask();
  if (matchMedia("(hover: hover)").matches) input.focus({ preventScroll: true });
}

// --- one category, with its neighbors beside it --------------------------------------------
const LEARN_MORE = { osint: "osint-analyst", "threat-intelligence": "threat-intelligence-analyst", "threat-hunting": "threat-hunter" };

function side(label, items) {
  return h("nav", { class: "side", "aria-label": label }, items.map(i => [h("a", { href: i.href, "aria-current": i.here ? "page" : null }, i.title),
    i.here && i.groups.map(g => h("a", { class: "sub", href: `${i.href}/${g.slug}` }, g.title))]));
}

function jump(group) { // to a sub-category, when the address names one
  const target = group && document.getElementById(group);
  if (target) requestAnimationFrame(() => { target.scrollIntoView(); target.focus({ preventScroll: true }); });
}

const groupSection = (g, step) => h("section", {}, h("h2", { id: g.slug, tabIndex: -1 }, step && h("span", { class: "step" }, step), g.title),
  h("p", { class: "soft" }, g.note), toolRows(g.tools));

async function toolsPage(areaSlug, slug, group) {
  const area = BOX.areas.find(a => a.slug === areaSlug) || BOX.areas[0], page = area.categories.find(c => c.slug === slug);
  const path = BOX.education.find(p => p.slug === LEARN_MORE[area.slug]);
  const newHere = path && h("p", { class: "small soft foot" }, "New to this work? ", h("a", { href: `#/education/${path.slug}` }, path.title), ".");
  if (!page) return show(h("h1", {}, area.title), h("p", { class: "soft" }, area.note), h("div", { class: "columns wide" }, categoryList(area)), newHere);
  const inApp = href => { // "../osint/file.md#part" in the folders is "#/tools/osint/file/part" here
    const { pathname, hash } = new URL(href, `http://x/${area.slug}/`);
    return `#/tools${pathname.replace(/\.md$/, "")}${hash.replace("#", "/")}`;
  };
  show(h("div", { class: "browse" },
    side(area.title, area.categories.map(c => ({ ...c, href: `#/tools/${area.slug}/${c.slug}`, here: c === page }))),
    h("div", {}, h("p", { class: "small" }, h("a", { href: `#/tools/${area.slug}` }, area.title)), h("h1", {}, page.title), h("p", { class: "soft" }, page.note),
      page.caution && h("p", { class: "warn small" }, page.caution), page.groups.map(g => groupSection(g)),
      page.see.length > 0 && h("p", { class: "small foot" }, "See also: ", page.see.map((s, i) => [i > 0 && ", ", h("a", { href: inApp(s.href) }, s.title)])), newHere)));
  jump(group);
}

async function educationPage(slug, group) {
  const page = BOX.education.find(p => p.slug === slug);
  if (!page) {
    return show(h("h1", {}, "Education"), h("p", { class: "soft" }, "From first steps to professional. These courses, books and practice sites belong to the people who made them."),
      educationPaths("h2"), h("h2", {}, "Built into this app"), h("ul", { class: "index" }, [["process", "How research works", "Six steps, from a question to a report"],
        ["playbooks", "Playbooks", "Step-by-step guides for common jobs"], ["boundaries", "Boundaries", "What is fine, what needs advice, and what is never fine"],
        ["practice", "Practice cases", "Safe, public targets to try"], ["words", "Words", "What the terms mean"]].map(([to, title, note]) =>
        h("li", {}, h("a", { class: "cat", href: `#/learn/${to}` }, title), h("div", { class: "subs" }, note)))));
  }
  show(h("div", { class: "browse" }, side("Education", BOX.education.map(p => ({ ...p, href: `#/education/${p.slug}`, here: p === page }))),
    h("div", {}, h("p", { class: "small" }, h("a", { href: "#/education" }, "Education")), h("h1", {}, page.title), h("p", { class: "soft" }, page.note),
      page.groups.map((g, i) => groupSection(g, isPath(page) && i + 1)))));
  jump(group);
}

// --- menus ----------------------------------------------------------------------------------
function buildMenus() {
  const plain = items => h("ul", { class: "index" }, items.map(([href, title, note]) => h("li", {}, h("a", { class: "cat", href }, title), h("div", { class: "subs" }, note))));
  const menu = (key, title, ...inside) => h("details", { class: "menu", name: "menu", "data-key": key }, h("summary", {}, title), h("div", { class: "drop" }, h("div", { class: "inner" }, inside)));
  document.getElementById("menus").replaceChildren(
    ...BOX.areas.map(a => menu(`tools/${a.slug}`, a.title, h("p", { class: "small soft" }, a.note, " ", h("a", { href: `#/tools/${a.slug}` }, "See all")), categoryList(a))),
    menu("education", "Education", plain([...BOX.education.map(p => [`#/education/${p.slug}`, p.title, p.note]), ["#/learn", "How research works", "The built-in guide: process, playbooks, boundaries, practice and words."]])),
    menu("workbench", "Workbench", plain([["#/cases", "Cases", "Look something up in many free sources at once, and keep the evidence."], ["#/triage", "CVE triage", "Sort a list of flaws by what needs fixing first."],
      ["#/map", "Map", "Earthquakes, storms, aircraft and the places in a case."], ["#/sources", "Sources", "What the lookups can ask, and what each source is told."], ["#/activity", "Activity", "A log of every lookup, protected against edits."]])));
}
const header = document.querySelector("header"), menuButton = document.getElementById("menu-button"); // the button shows on phones only
const phoneMenu = open => { header.classList.toggle("open", open); menuButton.setAttribute("aria-expanded", open); };
const closeMenus = except => document.querySelectorAll(".menu[open]").forEach(m => { if (m !== except) m.open = false; });
menuButton.addEventListener("click", () => phoneMenu(!header.classList.contains("open")));
document.addEventListener("click", e => {
  const chosen = e.target.closest(".drop a, .brand"), box = document.getElementById("q");
  if (e.target.closest(".brand") && box) { box.value = ""; box.dispatchEvent(new Event("input")); scrollTo(0, 0); } // already home: start over
  closeMenus(chosen ? null : e.target.closest(".menu"));
  if (chosen || !e.target.closest("header")) phoneMenu(false);
});
document.addEventListener("keydown", e => {
  const open = document.querySelector(".menu[open]"), typing = e.target.closest("input, textarea, select");
  if (e.key === "Escape" && open) { open.open = false; open.querySelector("summary").focus(); }
  else if (e.key === "Escape" && header.classList.contains("open")) { phoneMenu(false); menuButton.focus(); }
  if (e.key === "/" && !typing && !e.ctrlKey && !e.metaKey && !e.altKey) {
    e.preventDefault();
    if (document.getElementById("q")) document.getElementById("q").focus(); else location.hash = "#/";
  }
  if ((e.key === "ArrowDown" || e.key === "ArrowUp") && (e.target.id === "q" || e.target.closest("#answer .name"))) { // walk the results
    const stops = [document.getElementById("q"), ...document.querySelectorAll("#answer .name a")], next = stops[stops.indexOf(e.target) + (e.key === "ArrowDown" ? 1 : -1)];
    if (next) { e.preventDefault(); next.focus(); }
  }
});

// --- sources, activity ------------------------------------------------------------------------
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
async function learnPage(tab = "process", part = "") {
  const d = await fetch("learn.json").then(r => r.json());
  const list = items => h("ul", {}, items.map(x => h("li", {}, x)));
  const tabs = { process: "Process", playbooks: "Playbooks", boundaries: "Boundaries", practice: "Practice", words: "Words" };
  const pages = {
    process: () => [h("p", { class: "soft" }, "Good research is a loop, not a pile of searches. Each step has a job."),
      h("div", { class: "cards" }, d.process.map(s => h("section", { class: "panel" }, h("h2", {}, s.title), h("p", {}, s.text), h("p", { class: "small" }, h("b", {}, "In this app: "), s.app)))),
      h("h2", {}, "How to judge what you find"), h("div", { class: "panel" }, table(["Part", "Meaning"], d.rating.map(([a, b]) => [h("b", {}, a), b])))],
    playbooks: () => [h("p", { class: "soft" }, "Each playbook shows how one result feeds the next search."),
      d.playbooks.map(p => h("details", { class: "panel", id: anchor(p.title), open: anchor(p.title) === part }, h("summary", {}, h("b", {}, p.title), h("span", { class: "soft" }, `, starting with ${lower(p.start)}`)),
        h("p", {}, p.question), table(["Step", "What you get", "How to use it"], p.steps.map((s, i) => [[`${i + 1}. `, linkTools(s[0])], s[1], s[2]])),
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
        h("button", { onclick: () => { sessionStorage.setItem("practice", JSON.stringify(p)); location.hash = "#/cases"; } }, "Set up this case"))))],
    words: () => h("div", { class: "panel" }, table(["Word", "Meaning"], d.words.map(([a, b]) => [h("b", {}, a), b]))),
  };
  const current = pages[tab] ? tab : "process";
  show(h("h1", {}, "Learn"), h("nav", { class: "tabs", "aria-label": "Learn" }, Object.entries(tabs).map(([k, v]) =>
    h("a", { href: `#/learn/${k}`, "aria-current": k === current ? "page" : null }, v))), pages[current]());
  document.getElementById(part)?.scrollIntoView();
}

// --- routing ------------------------------------------------------------------------------
const ROUTES = { "": homePage, tools: toolsPage, education: educationPage, cases: casesPage, case: casePage, lookup: lookupPage, map: mapPage,
  triage: triagePage, learn: learnPage, sources: sourcesPage, activity: activityPage };
async function route() {
  view++;
  const decode = s => { try { return decodeURIComponent(s); } catch { return s; } }; // a hand-typed address can be malformed
  const [name = "", ...args] = location.hash.replace(/^#\/?/, "").split("/").map(decode);
  const mine = view;
  document.title = "OSINT Workbench";
  try {
    if (!BOX) { [TYPES, BOX] = await Promise.all([api("/types"), api("/toolbox")]); buildMenus(); }
    const here = name === "tools" ? `tools/${args[0]}` : ["education", "learn"].includes(name) ? "education" : !name || !ROUTES[name] ? "" : "workbench";
    document.querySelectorAll(".menu").forEach(m => m.classList.toggle("here", m.dataset.key === here));
    await (ROUTES[name] || homePage)(...args);
    // Name the page in the tab and the browser history, but never a case or a target: those do not belong there.
    const heading = main.querySelector("h1");
    if (view === mine && heading && ROUTES[name] && !["", "case", "lookup"].includes(name)) document.title = `${heading.textContent} | OSINT Workbench`;
  } catch (e) {
    if (view === mine) show(h("h1", {}, "Could not load this page"), h("p", { class: "error" }, e.message), h("button", { onclick: route }, "Try again"));
  }
}
addEventListener("hashchange", () => {
  scrollTo(0, 0);
  main.focus({ preventScroll: true }); // before the page draws, so a page can move focus on
  route();
});
route();
