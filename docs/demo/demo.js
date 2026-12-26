// AI AUDIT ACT KP26, live demo. Author: KEYUR SHAILESHKUMAR PATEL (ORCID 0009-0008-5261-043X), KP26 Research Lab.
// Conducted independently; not an official Brunel University London project. SPDX-License-Identifier: AGPL-3.0-only
// Runs in the browser, sends nothing, stores nothing. The data are in data.js (made by tools/make_demo.py).
"use strict";
(() => {
  const D = window.DEMO, $ = id => document.getElementById(id);

  // el("p", {class: "x"}, "text", node): text is always set as text, never as HTML.
  const el = (tag, attrs = {}, ...children) => {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) k.startsWith("on") ? node.addEventListener(k.slice(2), v) : v !== false && node.setAttribute(k, v === true ? "" : v);
    node.append(...children.filter(c => c !== null && c !== undefined));
    return node;
  };
  const svg = (tag, attrs) => {
    const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
    return node;
  };
  const choice = (box, options, now, pick) => box.replaceChildren(...options.map(([key, text]) =>
    el("button", {type: "button", "aria-pressed": String(key === now), onclick: () => pick(key)}, text)));

  // ---- 1. Set the limits ------------------------------------------------------------------------------------
  const STATUS = {pass: "✓ Pass", needs_review: "? Needs a look", fail: "✗ Fail"};
  const SCOPES = [["logistic_regression", "Simple model"], ["random_forest", "Complex model"], ["data", "The training data"]];
  const ABOUT = {logistic_regression: "A logistic regression: it adds up points for each answer on the loan form.",
    random_forest: "A random forest: many decision trees that vote. It is harder to look into.",
    data: "The public German Credit data both models learned from. These checks have no interval, only a measured value."};
  const limits = new Map(D.checks.map(c => [c.id, c.limit]));
  let scope = SCOPES[0][0];

  // The study's own rule, src/audit_runner/result.py. Without an interval, low = high = the measured value.
  const verdict = (c, limit) => {
    if (c.low === null) return "needs_review";
    if (c.up ? c.high < limit : c.low > limit) return "fail";
    return (c.up ? c.low >= limit : c.high <= limit) ? "pass" : "needs_review";
  };
  const show = x => (x < 0 ? "−" : "") + Math.abs(x).toFixed(2);

  const summary = () => {
    const mine = D.checks.filter(c => c.scope === scope);
    const n = {pass: 0, needs_review: 0, fail: 0};
    for (const c of mine) n[verdict(c, limits.get(c.id))]++;
    const moved = mine.some(c => limits.get(c.id) !== c.limit);
    const reset = () => { for (const c of mine) limits.set(c.id, c.limit); drawChecks(); };
    $("sum").replaceChildren(el("span", {class: "chip pass"}, `✓ ${n.pass} pass`), el("span", {class: "chip needs_review"}, `? ${n.needs_review} to look at`),
      el("span", {class: "chip fail"}, `✗ ${n.fail} fail`), ...(moved ? [el("button", {type: "button", onclick: reset}, "Undo")] : []));
  };

  const checkRow = c => {
    const x = v => 100 * Math.min(1, Math.max(0, (v - c.from) / (c.to - c.from)));
    const chip = el("span"), limitText = el("b"), changed = el("span");
    const plot = svg("svg", {class: "plot", "aria-hidden": "true"});
    plot.append(svg("line", {class: "axis", x1: "0%", x2: "100%", y1: 22, y2: 22}));
    if (c.low !== null && c.low !== c.high) plot.append(svg("line", {class: "band", x1: `${x(c.low)}%`, x2: `${x(c.high)}%`, y1: 22, y2: 22}));
    if (c.value !== null) plot.append(svg("circle", {class: "dot", cx: `${x(c.value)}%`, cy: 22, r: 8}));
    const line = plot.appendChild(svg("line", {class: "lim", y1: 3, y2: 41}));
    const update = () => {
      const limit = limits.get(c.id), v = verdict(c, limit);
      line.setAttribute("x1", `${x(limit)}%`); line.setAttribute("x2", `${x(limit)}%`);
      chip.className = `chip ${v}`; chip.textContent = STATUS[v];
      limitText.textContent = show(limit);
      changed.textContent = limit === c.limit ? "" : `The study's limit was ${show(c.limit)}: ${STATUS[c.status].slice(2).toLowerCase()}.`;
    };
    const slider = el("input", {type: "range", min: c.from, max: c.to, step: 0.01, value: limits.get(c.id), "aria-label": `Limit for: ${c.name}`,
      oninput: e => { const v = Number(e.target.value); limits.set(c.id, Math.abs(v - c.limit) < 0.005 ? c.limit : v); update(); summary(); }});
    update();
    return el("div", {class: "check"},
      el("div", {class: "head"}, el("h3", {}, c.name), chip),
      el("div", {class: "small muted"}, `${c.what} ${c.up ? "Higher is better." : "Lower is better."}`),
      el("div", {class: "plotbox"}, plot), c.value === null ? null : slider,
      el("div", {class: "nums"},
        c.value === null ? el("span", {}, "The model stopped with an error, so there is nothing to measure.") : el("span", {}, "Measured ", el("b", {}, show(c.value))),
        c.low === null || c.low === c.high ? null : el("span", {}, `Interval ${show(c.low)} to ${show(c.high)}`),
        el("span", {}, c.up ? "Limit: at least " : "Limit: at most ", limitText), changed),
      el("details", {}, el("summary", {}, `Details, and the law: ${c.law}`), el("p", {class: "small"}, c.note)));
  };
  const drawChecks = () => {
    choice($("scopes"), SCOPES, scope, key => { scope = key; drawChecks(); });
    $("about").textContent = ABOUT[scope];
    $("checks").replaceChildren(...D.checks.filter(c => c.scope === scope).map(checkRow));
    summary();
  };

  // ---- 2. Guess ---------------------------------------------------------------------------------------------
  const WHO = {automatic: "A program can check it", semi_automatic: "A program helps, a person decides", human: "Only a person can check it"};
  const TIER = {prohibited_practice: "Forbidden", high_risk: "High risk", transparency_obligations: "Must tell people it is AI",
    insufficient_context: "Not enough information", minimal_risk: "Little or no risk", not_covered_by_retrieved: "Not covered by the passages it read"};
  const GAMES = {
    who: {name: "Who can check this duty?", ask: "Who can check this?", options: Object.keys(WHO), words: WHO,
      items: D.duties.filter(d => d.author).map(d => ({text: d.text, quote: d.quote, where: `Article ${d.article}(${d.paragraphs.join(", ")})`, author: d.author, program: d.who, why: d.why}))},
    risk: {name: "How risky is this AI?", ask: "What does the law make of it?", options: ["prohibited_practice", "high_risk", "transparency_obligations", "insufficient_context"], words: TIER,
      items: D.cases.map(c => ({text: c.text, author: c.author, program: c.program}))},
  };
  for (const g of Object.values(GAMES)) Object.assign(g, {at: 0, you: 0, program: 0, done: 0, order: g.items.map((_, i) => i).sort(() => Math.random() - 0.5)});
  let game = "who";

  const drawGame = (answer = null, focus = false) => {
    choice($("games"), Object.entries(GAMES).map(([k, g]) => [k, g.name]), game, key => { game = key; drawGame(); });
    const g = GAMES[game], total = g.items.length;
    if (g.at >= total) {
      const again = () => { Object.assign(g, {at: 0, you: 0, program: 0, done: 0}); g.order.sort(() => Math.random() - 0.5); drawGame(null, true); };
      const word = g.you > g.program ? "You beat the program." : g.you === g.program ? "A draw." : "The program won this time.";
      $("game").replaceChildren(el("p", {class: "ask", tabindex: -1}, word), el("p", {class: "score"}, `You agreed with the author ${g.you} times out of ${total}, the program ${g.program} times.`),
        el("button", {type: "button", class: "main", onclick: again}, "Play again"));
      if (focus) $("game").firstChild.focus();
      return;
    }
    const item = g.items[g.order[g.at]];
    const guess = key => { if (answer) return; g.done++; g.you += key === item.author; g.program += item.program === item.author; drawGame(key, true); };
    const next = el("button", {type: "button", class: "main", onclick: () => { g.at++; drawGame(null, true); }}, g.at + 1 < total ? "Next one" : "See the result");
    const question = el("p", {class: "ask", tabindex: -1}, item.text);
    $("game").replaceChildren(
      el("div", {class: "head small muted score"}, el("span", {}, `${g.at + 1} of ${total}`), g.done ? el("span", {}, `You ${g.you} · Program ${g.program} · of ${g.done}`) : null),
      question, item.quote ? el("blockquote", {class: "small"}, `“${item.quote}” `, el("span", {class: "muted"}, item.where)) : null,
      el("p", {class: "muted", style: "margin:0"}, g.ask),
      el("div", {class: "opts"}, ...g.options.map(k => el("button", {type: "button", disabled: Boolean(answer),
        class: [answer && k === item.author ? "pass" : "", answer === k ? "you" : ""].join(" ").trim(), onclick: () => guess(k)}, (answer && k === item.author ? "✓ " : "") + g.words[k]))));
    if (answer) {
      $("game").append(el("p", {role: "status", style: "margin:0;font-weight:600"}, answer === item.author ? "You and the author agree." : "The author sees it differently."),
        el("div", {class: "verdicts"}, el("div", {}, el("span", {}, "The author said"), g.words[item.author]), el("div", {}, el("span", {}, "The program said"), g.words[item.program] ?? item.program)),
        item.why ? el("p", {class: "small muted"}, `The program's reason: ${item.why}`) : "", next);
      if (focus) next.focus({preventScroll: true});
    } else if (focus) question.focus({preventScroll: true});
  };

  // ---- 3. Fool the checker ----------------------------------------------------------------------------------
  // The study's own rule, src/regulation_mapper/llm.py: compare letters and digits only, at least 20 of them.
  const bare = t => t.toLowerCase().replace(/[^\p{L}\p{N}]/gu, "");
  const LAW = D.law.map(p => ({...p, bare: bare(p.text)}));
  const SWAPS = [["shall", "may"], ["shall", "should"], ["high-risk", "low-risk"], ["appropriate", "optional"], ["ensure", "consider"], ["including", "excluding"], ["possible", "impossible"], ["all", "some"], ["and", "or"], ["the", "every"]];
  const FAKES = ["Providers shall publish the source code of every high-risk AI system on a public website.",
    "High-risk AI systems shall reach an accuracy of at least ninety percent before they are placed on the market.",
    "Every decision of a high-risk AI system shall be approved by a judge."];
  const pickOne = list => list[Math.floor(Math.random() * list.length)];
  const QUOTES = [...new Set(D.duties.map(d => d.quote))].filter(q => bare(q).length >= 20);
  let real = "";

  const highlight = (text, needle) => {          // the passage, with the quoted words marked
    let clean = "";
    const at = [];                               // where each letter that counts sits in the text
    let i = 0;
    for (const ch of text) { for (const b of bare(ch)) { clean += b; at.push([i, i + ch.length]); } i += ch.length; }
    const start = clean.indexOf(needle), from = at[start][0], to = at[start + needle.length - 1][1];
    return el("blockquote", {class: "small"}, text.slice(0, from), el("mark", {}, text.slice(from, to)), text.slice(to));
  };
  const checkQuote = () => {
    const needle = bare($("q").value), out = $("q-out");
    const say = (kind, title, ...rest) => out.replaceChildren(el("p", {}, el("span", {class: `chip ${kind}`}, title)), ...rest);
    if (!needle) return say("plain", "Type or paste a quote");
    const hit = LAW.find(p => p.bare.includes(needle));
    if (!hit) return say("fail", "✗ Not in the law", el("p", {}, "These words are not in Articles 9 to 15 in this order. The study would throw the quote out."));
    if (needle.length < 20) return say("needs_review", "? Too short", el("p", {}, "The words are there, but so few of them prove nothing."));
    say("pass", "✓ Found word for word", el("p", {}, `Article ${hit.article}${hit.paragraph ? `(${hit.paragraph})` : ""}, ${hit.title}`), highlight(hit.text, needle));
  };
  const setQuote = text => { $("q").value = text; checkQuote(); };
  const newReal = () => { let q; do q = pickOne(QUOTES); while (q === real); real = q; setQuote(q); };
  const swapWord = () => {
    const usable = quote => SWAPS.filter(([a]) => new RegExp(`(?<![\\p{L}-])${a}(?![\\p{L}-])`, "iu").test(quote));
    let options = usable(real);
    while (!options.length) { real = pickOne(QUOTES); options = usable(real); }
    const [a, b] = pickOne(options);
    setQuote(real.replace(new RegExp(`(?<![\\p{L}-])${a}(?![\\p{L}-])`, "iu"), w => w[0] === w[0].toUpperCase() ? b[0].toUpperCase() + b.slice(1) : b));
  };

  // ---- 4. All duties ----------------------------------------------------------------------------------------
  const UK = {align: "Britain expects much the same", differ: "Britain differs", no_counterpart: "Nothing British found"};
  const TITLES = Object.fromEntries(D.law.map(p => [p.article, p.title]));
  const STEP = 8;
  let shown = STEP;
  const fill = (id, all, pairs) => { $(id).append(el("option", {value: ""}, all), ...pairs.map(([v, t]) => el("option", {value: v}, t))); };
  const duty = d => el("article", {class: "card"},
    el("div", {class: "head"}, el("h3", {}, d.text), el("span", {class: "muted small", style: "white-space:nowrap"}, `Art. ${d.article}(${d.paragraphs.join(", ")})`)),
    el("blockquote", {class: "small"}, `“${d.quote}”`),
    el("div", {class: "row"}, el("span", {class: "chip plain"}, WHO[d.who]), d.uk ? el("span", {class: "chip plain"}, UK[d.uk.label]) : null,
      d.applies ? null : el("span", {class: "chip plain"}, "Does not apply to the loan models"), d.changed ? el("span", {class: "chip needs_review"}, "! Changed in July 2026") : null),
    el("details", {}, el("summary", {}, "Why, and the British side"), el("p", {class: "small"}, d.why),
      d.changed ? el("p", {class: "small"}, `Change in the law: ${d.changed}`) : null,
      d.uk ? el("p", {class: "small"}, d.uk.why) : el("p", {class: "small"}, "Not compared with British guidance."),
      d.uk && d.uk.quote ? el("blockquote", {class: "small"}, `“${d.uk.quote}”`) : null, el("p", {class: "small muted"}, d.id)));
  const drawDuties = () => {
    const words = $("f-text").value.toLowerCase().split(/\s+/).filter(Boolean), art = $("f-art").value, who = $("f-who").value, uk = $("f-uk").value;
    const hits = D.duties.filter(d => (!art || d.article === art) && (!who || d.who === who) && (!uk || (uk === "changed" ? d.changed : d.uk && d.uk.label === uk))
      && words.every(w => `${d.text} ${d.quote} ${d.id}`.toLowerCase().includes(w)));
    $("count").textContent = hits.length ? `${hits.length} of ${D.duties.length} duties` : "No duty matches. Try another word or clear a filter.";
    $("list").replaceChildren(...hits.slice(0, shown).map(duty));
    $("more").hidden = hits.length <= shown;
  };

  // ---- 5. The marks -----------------------------------------------------------------------------------------
  const F = D.facts;
  $("exam").append(el("h3", {}, "How the program did in the exam"), el("ul", {},
    el("li", {}, `${F.gold_right} of ${F.gold_req_judged} judged items are real duties.`),
    el("li", {}, `Who can check a duty: ${F.gold_testability_right} of ${F.gold_testability_n} right.`),
    el("li", {}, `Risk level: ${Math.round(F.risk_accuracy * F.risk_cases)} of ${F.risk_cases} right.`),
    el("li", {}, `Same verdict as the author's own audit: ${F.manual_right} of ${F.manual_compared} checks.`)));

  fill("f-art", "All articles", Object.entries(TITLES).map(([n, t]) => [n, `${n}: ${t}`]));
  fill("f-who", "Anyone", Object.entries(WHO));
  fill("f-uk", "All", [...Object.entries(UK), ["changed", "Changed in July 2026"]]);
  for (const id of ["f-text", "f-art", "f-who", "f-uk"]) $(id).addEventListener("input", () => { shown = STEP; drawDuties(); });
  $("more").addEventListener("click", () => { const from = shown; shown += STEP; drawDuties(); $("list").children[from]?.querySelector("summary").focus({preventScroll: true}); });
  $("q").addEventListener("input", checkQuote);
  $("q-real").addEventListener("click", newReal);
  $("q-word").addEventListener("click", swapWord);
  $("q-fake").addEventListener("click", () => setQuote(pickOne(FAKES.filter(f => f !== $("q").value))));
  drawChecks(); drawGame(); newReal(); drawDuties();
})();
