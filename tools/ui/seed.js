/* For screenshots of member pages: a fresh agent with a training case under way, a class with work set, and a case of
   their own. A new address every run, so two runs at once don't meet. Resolves to window.SEED (full page addresses). */
(async function () {
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  async function until(fn, what, ms) {
    const end = Date.now() + (ms || 40000);
    while (Date.now() < end) { try { const v = fn(); if (v) return v; } catch (e) {} await sleep(150); }
    throw new Error('timed out waiting for: ' + what);
  }
  const $ = (s) => document.querySelector(s), $$ = (s) => Array.from(document.querySelectorAll(s));
  const seen = (e) => e && e.offsetParent !== null;
  function type(input, value) {
    input.focus(); input.value = value;
    input.dispatchEvent(new Event('input', { bubbles: true })); input.dispatchEvent(new Event('change', { bubbles: true }));
  }
  const button = (re, root) => $$((root || '.ui-main') + ' button').find((b) => re.test(b.textContent) && seen(b));
  async function open(hash) {
    if (location.hash !== hash) { window.UI_READY = false; location.hash = hash; }
    await until(() => window.UI_READY && location.hash === hash, hash);
    await sleep(500);
  }
  async function search(source, words) {
    (await until(() => button(new RegExp('^\\s*' + source, 'i'), '.cd-srcs'), source)).click();
    type($('.cd-search input'), words);
    button(/^\s*Run/).click();
    await until(() => $('.cd-log').textContent.includes(words) && $$('.anvil-role-cd-results button').length, 'the answer to ' + words);
    await sleep(900);
  }
  try {
    if (location.hash !== '#auth/signup') window.UI_READY = false;
    location.hash = '#auth/signup';
    await until(() => window.UI_READY && $$('.au-card input').length >= 3, 'sign-up');
    const inputs = $$('.au-card input[type=text], .au-card input[type=email], .au-card input[type=password]');
    type(inputs[0], 'Sam Rivera'); type(inputs[1], 'shots' + Date.now() + Math.floor(Math.random() * 1e6) + '@example.com');
    type(inputs[2], 'Hb-' + Math.random().toString(36).slice(2) + '-Kq7');
    const tick = $('.au-card input[type=checkbox]'); if (tick && !tick.checked) tick.click();
    $$('.anvil-role-btn-block button').find((b) => /Create account/.test(b.textContent)).click();
    await until(() => location.hash.length > 1 && !/^#auth/.test(location.hash) && window.UI_READY, 'the first page after sign-up', 60000);
    const seed = { home: '#home' };

    await open('#class');
    type(await until(() => $$('.ui-main input').find((i) => /Journalism/.test(i.placeholder)), 'class name'), 'Journalism 101');
    button(/Make the class/).click();
    await until(() => /^#class\/.+/.test(location.hash) && window.UI_READY && button(/Set it/), 'the console');
    seed.console = location.hash;

    await open('#studio');
    button(/bakery example/).click();
    await until(() => /^#studio\/.+/.test(location.hash) && window.UI_READY && button(/Save and check/), 'the editor');
    seed.studio = location.hash;

    await open('#casebook');
    button(/Add the training file/).click();
    await until(() => /^#casebook\/.+/.test(location.hash) && window.UI_READY && $('.cb-pin'), 'the training file');
    seed.sample = location.hash;
    seed.sampleReport = location.hash + '/report';

    await open('#cases/c3');
    await search('WHOIS', 'lumenhaus-deals.example');
    await search('Archive|TimeVault', 'lumenhaus-deals.example');
    for (let i = 0; i < 2; i++) {
      const pin = button(/Pin/, '.cd'); if (pin) { pin.click(); await sleep(1200); }
    }
    $$('.osn-weigh').forEach((row) => row.querySelectorAll('select').forEach((s, k) => { s.selectedIndex = k ? 2 : 1; s.dispatchEvent(new Event('change', { bubbles: true })); }));
    await sleep(900);
    for (const b of $$('.osn-weigh .osn-chip')) if (b.textContent === 'Q1') { b.click(); await sleep(700); }
    seed.desk = '#cases/c3';
    window.SEED = seed;
    return seed;
  } catch (e) {
    return { error: String(e && e.message || e) + ' at ' + location.hash };
  }
})();
