/* Urban Gardening Assistant: the three tools (crop planner, pest guide, companion planting).
   Results are built with text nodes only, so nothing a user types is ever run as HTML. */
(function () {
  'use strict';

  // ---------- small helpers ----------
  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined && text !== null) n.textContent = String(text);
    return n;
  }
  function clear(node) { while (node.firstChild) node.removeChild(node.firstChild); }
  function status(node, kind, text) {
    if (!text) { node.className = ''; node.textContent = ''; return; }
    node.className = 'alert alert-' + kind;
    node.textContent = text;
  }
  function busy(button, on, label) {
    if (on) { button.dataset.label = button.textContent; button.textContent = label; button.disabled = true; }
    else { button.textContent = button.dataset.label || button.textContent; button.disabled = false; }
  }
  function getJSON(url) {
    return fetch(url, { headers: { 'Accept': 'application/json' } }).then(function (r) {
      return r.json().catch(function () { throw new Error('The server sent an unexpected reply.'); });
    });
  }
  // Bring the results into view if they are above or below the visible area.
  function reveal(node) {
    var r = node.getBoundingClientRect();
    if (r.top < 80 || r.top > window.innerHeight - 120) node.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  function stat(value, label) {
    var s = el('div', 'stat');
    s.appendChild(el('b', null, value));
    s.appendChild(el('span', null, label));
    return s;
  }

  // ---------- crop planner ----------
  function initPlanner(root) {
    var form = document.getElementById('planner-form');
    var out = document.getElementById('planner-results');
    var note = document.getElementById('planner-status');
    var button = form.querySelector('button[type="submit"]');

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var whole = /^\d+$/;
      var spaceText = form.space.value.trim(), budgetText = form.budget.value.trim();
      if (!whole.test(spaceText) || !whole.test(budgetText) || +spaceText < 1 || +budgetText < 1) {
        status(note, 'error', 'Enter your space in square metres and your budget, both as whole numbers above 0.');
        return;
      }
      var people = form.people.value.trim() || '4';
      if (!whole.test(people) || +people < 1 || +people > 20) {
        status(note, 'error', 'People who eat from the garden: a whole number from 1 to 20.');
        return;
      }
      var params = new URLSearchParams({
        space: spaceText, budget: budgetText, people: people,
        season: form.querySelector('input[name="season"]:checked').value,
        water: form.querySelector('input[name="water"]:checked').value,
        objective: form.querySelector('input[name="objective"]:checked').value,
        variety: form.variety.value,
        companions: form.companions.checked ? '1' : '0'
      });
      status(note);
      busy(button, true, 'Planning...');
      getJSON(root.dataset.endpoint + '?' + params.toString()).then(function (data) {
        renderPlan(out, data); reveal(out);
      }).catch(function (err) {
        status(note, 'error', 'Something went wrong: ' + err.message);
      }).then(function () { busy(button, false); });
    });
  }

  function noteCard(title, lines, extra) {
    var card = el('article', 'result');
    card.appendChild(el('h3', null, title));
    if (lines.length === 1) card.appendChild(el('p', null, lines[0]));
    else {
      var ul = el('ul');
      lines.forEach(function (t) { ul.appendChild(el('li', null, t)); });
      card.appendChild(ul);
    }
    if (extra) card.appendChild(el('p', 'muted', extra));
    return card;
  }
  function pairText(p) { return p[0] + ' and ' + p[1]; }

  function renderPlan(out, data) {
    clear(out);
    if (!data || data.error) {
      out.appendChild(el('div', 'alert alert-error', (data && data.error) || 'No plan could be made.'));
      return;
    }
    if (!data.plan || !data.plan.length) {
      var box = el('div', 'results-empty');
      box.appendChild(el('h3', null, 'No mix fits yet'));
      box.appendChild(el('p', null, data.message || 'Try a little more space or a bigger budget.'));
      out.appendChild(box);
      return;
    }
    var inp = data.inputs, t = data.totals;
    out.appendChild(el('h2', null, data.season === 'Year-round' ? 'Your all-year plan' : 'Your ' + data.season.toLowerCase() + ' plan'));

    var proof = el('div', 'proof');
    var pt = el('div');
    if (data.proven) {
      pt.appendChild(el('b', null, 'This is the best possible mix'));
      pt.appendChild(el('span', null, 'No other mix of crops gives you more ' + (inp.objective === 'nutrition' ? 'fruit and vegetables' : 'food') + ' with this space and budget.'));
    } else {
      pt.appendChild(el('b', null, 'A very good mix'));
      pt.appendChild(el('span', null, 'There may be a slightly better one.'));
    }
    proof.appendChild(pt);
    out.appendChild(proof);

    var summary = el('div', 'summary');
    summary.appendChild(stat(t.harvest + ' kg', 'expected harvest'));
    summary.appendChild(stat(t.space + ' m²', 'of your ' + inp.space + ' m²'));
    summary.appendChild(stat('$' + t.cost, 'of your $' + inp.budget));
    out.appendChild(summary);

    var list = el('div', 'result-list');
    data.plan.forEach(function (c) {
      var card = el('article', 'result');
      var top = el('div', 'result-head');
      top.appendChild(el('h3', null, c.beds > 1 ? c.name + ' (' + c.beds + ' beds)' : c.name));
      top.appendChild(el('span', 'tag', c.harvest + ' kg'));
      card.appendChild(top);
      var meta = el('div', 'result-meta');
      meta.appendChild(el('span', null, c.space + ' m²'));
      meta.appendChild(el('span', null, '$' + c.cost));
      if (c.water) meta.appendChild(el('span', null, c.water + ' water'));
      card.appendChild(meta);
      list.appendChild(card);
    });
    out.appendChild(list);

    var notes = el('div', 'plan-notes');
    var n = data.nutrition;
    var diet = el('article', 'result');
    diet.appendChild(el('h3', null, 'Days of healthy eating'));
    diet.appendChild(el('div', 'big-number', n.days + ' days'));
    diet.appendChild(el('p', null, n.sentence));
    diet.appendChild(el('p', 'muted', n.note));
    notes.appendChild(diet);

    notes.appendChild(noteCard('What limits this plan', [data.limit].concat(data.what_if.map(function (w) { return w.sentence; }))));

    var cp = data.companions, lines = [];
    if (cp.good.length) lines.push('Grow well together: ' + cp.good.map(pairText).join('; ') + '.');
    if (cp.on && cp.kept_apart.length) lines.push('Kept apart: ' + cp.kept_apart.map(pairText).join('; ') + '.');
    if (!cp.on && cp.clashes.length) lines.push('Said to grow badly together, but both are in this plan: ' + cp.clashes.map(pairText).join('; ') + '. Plant them in separate pots or beds.');
    if (lines.length) notes.appendChild(noteCard('Neighbours', lines,
      'These pairings are traditional gardening advice. How much they help varies, so use them as a guide.'));
    out.appendChild(notes);
  }

  // ---------- pest guide ----------
  function severityInfo(v) {
    if (v >= 7) return { label: 'High', tag: 'tag tag-clay', color: 'var(--clay)' };
    if (v >= 4) return { label: 'Moderate', tag: 'tag tag-butter', color: 'var(--butter-2)' };
    return { label: 'Low', tag: 'tag', color: 'var(--leaf)' };
  }

  function initPest(root) {
    var form = document.getElementById('pest-form');
    var out = document.getElementById('pest-results');
    var note = document.getElementById('pest-status');
    var button = form.querySelector('button[type="submit"]');

    form.querySelectorAll('.chip').forEach(function (chip) {
      chip.addEventListener('click', function () {
        chip.setAttribute('aria-pressed', chip.getAttribute('aria-pressed') === 'true' ? 'false' : 'true');
      });
    });

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var picked = [];
      form.querySelectorAll('.chip[aria-pressed="true"]').forEach(function (c) { picked.push(c.dataset.value); });
      form.other.value.split(',').forEach(function (s) { s = s.trim(); if (s) picked.push(s); });
      var seen = {};
      picked = picked.filter(function (s) { var k = s.toLowerCase(); if (seen[k]) return false; seen[k] = 1; return true; });
      if (!picked.length) { status(note, 'error', 'Choose at least one symptom, or type one in.'); return; }
      status(note);
      busy(button, true, 'Checking...');
      getJSON(root.dataset.endpoint + '?symptom=' + encodeURIComponent(picked.join(','))).then(function (data) {
        renderPest(out, data); reveal(out);
      }).catch(function (err) {
        status(note, 'error', 'Something went wrong: ' + err.message);
      }).then(function () { busy(button, false); });
    });
  }

  function renderPest(out, data) {
    clear(out);
    if (!data || data.error || !data.symptoms || !data.symptoms.length) {
      var box = el('div', 'results-empty');
      box.appendChild(el('h3', null, 'No match found'));
      box.appendChild(el('p', null, 'Try a shorter word, such as "spots" or "leaves", or choose from the list.'));
      out.appendChild(box);
      return;
    }
    var seen = {}, items = [];
    data.symptoms.forEach(function (s) { if (!seen[s.symptom]) { seen[s.symptom] = 1; items.push(s); } });
    items.sort(function (a, b) { return b.severity - a.severity; });
    var avg = items.reduce(function (t, s) { return t + Number(s.severity); }, 0) / items.length;
    var overall = severityInfo(avg);

    out.appendChild(el('h2', null, items.length === 1 ? 'One likely problem' : items.length + ' likely problems'));
    var summary = el('div', 'summary');
    summary.appendChild(stat(avg.toFixed(1) + ' / 10', 'overall severity'));
    summary.appendChild(stat(overall.label, 'how urgent it is'));
    summary.appendChild(stat(items.length, items.length === 1 ? 'problem matched' : 'problems matched'));
    out.appendChild(summary);

    var list = el('div', 'result-list');
    items.forEach(function (s) {
      var info = severityInfo(Number(s.severity));
      var card = el('article', 'result');
      var top = el('div', 'result-head');
      top.appendChild(el('h3', null, s.symptom));
      top.appendChild(el('span', info.tag, info.label + ' · ' + s.severity + '/10'));
      card.appendChild(top);
      card.appendChild(el('p', null, s.solution));
      var meter = el('div', 'meter');
      meter.setAttribute('role', 'img');
      meter.setAttribute('aria-label', 'Severity ' + s.severity + ' out of 10');
      var bar = el('span');
      bar.style.width = Math.max(0, Math.min(10, Number(s.severity))) * 10 + '%';
      bar.style.background = info.color;
      meter.appendChild(bar);
      card.appendChild(meter);
      list.appendChild(card);
    });
    out.appendChild(list);
  }

  // ---------- companion planting ----------
  function initCompanion(root) {
    var form = document.getElementById('companion-form');
    var out = document.getElementById('companion-results');
    var note = document.getElementById('companion-status');
    var button = form.querySelector('button[type="submit"]');

    form.querySelectorAll('.chip').forEach(function (chip) {
      chip.addEventListener('click', function () {
        form.crop.value = chip.dataset.crop;
        form.requestSubmit ? form.requestSubmit() : form.dispatchEvent(new Event('submit', { cancelable: true }));
      });
    });

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var crop = form.crop.value.trim();
      if (!crop) { status(note, 'error', 'Type a crop name, or choose one below.'); return; }
      status(note);
      busy(button, true, 'Looking up...');
      getJSON(root.dataset.endpoint + '?crop_name=' + encodeURIComponent(crop)).then(function (data) {
        renderCompanion(out, data, crop); reveal(out);
      }).catch(function (err) {
        status(note, 'error', 'Something went wrong: ' + err.message);
      }).then(function () { busy(button, false); });
    });
  }

  function tagList(items, cls) {
    var ul = el('ul');
    items.forEach(function (name) { var li = el('li'); li.appendChild(el('span', cls, name)); ul.appendChild(li); });
    return ul;
  }

  function renderCompanion(out, data, typed) {
    clear(out);
    if (!data || data.error) {
      var box = el('div', 'results-empty');
      box.appendChild(el('h3', null, 'Not in the guide yet'));
      box.appendChild(el('p', null, 'We have no companion data for "' + typed + '". Pick a crop from the suggestions as you type.'));
      out.appendChild(box);
      return;
    }
    out.appendChild(el('h2', null, data.crop || typed));
    var lists = el('div', 'lists');

    var good = el('article', 'result');
    good.appendChild(el('h3', null, 'Grows well with'));
    good.appendChild(tagList(data.companion_plants || [], 'tag'));
    lists.appendChild(good);

    var bad = el('article', 'result');
    bad.appendChild(el('h3', null, 'Keep apart from'));
    if (data.incompatible_plants && data.incompatible_plants.length) bad.appendChild(tagList(data.incompatible_plants, 'tag tag-clay'));
    else bad.appendChild(el('p', 'muted', 'Nothing to avoid in our data.'));
    lists.appendChild(bad);

    out.appendChild(lists);
  }

  // ---------- start whichever tool is on this page ----------
  var root = document.querySelector('[data-tool]');
  if (!root) return;
  ({ planner: initPlanner, pest: initPest, companion: initCompanion })[root.dataset.tool](root);
})();
