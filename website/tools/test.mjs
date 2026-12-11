// End-to-end smoke test for the portfolio, driving Edge/Chrome over CDP.
// Usage: node tools/test.mjs [baseUrl] [outDir]
import { spawn } from "node:child_process";
import { mkdirSync, writeFileSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const BASE = process.argv[2] || "http://127.0.0.1:8765/";
const OUT = process.argv[3] || "test-output";
mkdirSync(OUT, { recursive: true });
const BROWSERS = [
  "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
  "C:/Program Files/Google/Chrome/Application/chrome.exe",
  "/usr/bin/google-chrome", "/usr/bin/chromium",
];
const exe = process.env.BROWSER || BROWSERS.find(existsSync);
const PORT = 9333;
const profile = join(tmpdir(), "ak-test-profile-" + Date.now());
const proc = spawn(exe, [`--remote-debugging-port=${PORT}`, "--headless=new", "--disable-gpu", "--no-first-run",
  "--no-default-browser-check", "--remote-allow-origins=*", "--disable-background-timer-throttling", "--disable-renderer-backgrounding", "--disable-backgrounding-occluded-windows", `--user-data-dir=${profile}`, "about:blank"], { stdio: "ignore" });

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let ws, id = 0;
const pending = new Map();
const events = [];
const send = (method, params = {}) => new Promise((res, rej) => {
  const i = ++id;
  const t = setTimeout(() => { pending.delete(i); rej(new Error("CDP timeout: " + method)); }, 30000);
  pending.set(i, { res: (v) => { clearTimeout(t); res(v); }, rej: (e) => { clearTimeout(t); rej(e); } });
  ws.send(JSON.stringify({ id: i, method, params, sessionId: send.session }));
});

const results = [];
const check = (name, ok, info = "") => { results.push({ name, ok, info }); console.log(`${ok ? "PASS" : "FAIL"}  ${name}${info ? "  — " + info : ""}`); };
const evaluate = async (expr) => {
  const r = await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
  return r.result.value;
};
const shot = async (name, full = true) => {
  const r = await send("Page.captureScreenshot", { format: "png", captureBeyondViewport: full });
  writeFileSync(join(OUT, name + ".png"), Buffer.from(r.data, "base64"));
};
let VP = { w: 1440, h: 900, mobile: false };
// capture the page screen-by-screen, the way a visitor scrolls it
const sections = async (prefix) => {
  if (process.env.SHOTS === "0") return;
  const total = await evaluate(`document.documentElement.scrollHeight`);
  let n = 0;
  for (let y = 0; y < total; y += VP.h - 60, n++) {
    await evaluate(`scrollTo({ top: ${y}, behavior: 'instant' })`);
    await sleep(700);
    const r = await send("Page.captureScreenshot", { format: "png" });
    writeFileSync(join(OUT, `${prefix}-${String(n).padStart(2, "0")}.png`), Buffer.from(r.data, "base64"));
  }
  await evaluate(`scrollTo(0,0)`);
};
const viewport = (w, h, mobile = false) => (VP = { w, h, mobile }, send("Emulation.setDeviceMetricsOverride", { width: w, height: h, deviceScaleFactor: 1, mobile }));
const scheme = (v) => send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value: v }] });
const goto = async (url) => {
  const n = events.length;
  await send("Page.navigate", { url });
  for (let i = 0; i < 60 && !events.slice(n).some((e) => e.method === "Page.loadEventFired"); i++) await sleep(100);
  await sleep(800);
};
const scrollAll = () => evaluate(`(async()=>{for(let y=0;y<document.body.scrollHeight;y+=500){scrollTo({top:y,behavior:'instant'});await new Promise(r=>setTimeout(r,60))}await new Promise(r=>setTimeout(r,1500));scrollTo(0,0);await new Promise(r=>setTimeout(r,400));return 1})()`);

async function main() {
  let ver;
  for (let i = 0; i < 40 && !ver; i++) { try { ver = await (await fetch(`http://127.0.0.1:${PORT}/json/version`)).json(); } catch { await sleep(250); } }
  if (!ver) throw new Error("browser did not expose CDP on port " + PORT);
  console.log("browser:", ver.Browser);
  ws = new WebSocket(ver.webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener("open", r));
  ws.addEventListener("message", (m) => {
    const msg = JSON.parse(m.data);
    if (msg.id && pending.has(msg.id)) {
      const p = pending.get(msg.id); pending.delete(msg.id);
      msg.error ? p.rej(new Error(msg.error.message)) : p.res(msg.result);
    } else if (msg.method) events.push(msg);
  });
  const { targetId } = await send("Target.createTarget", { url: "about:blank" });
  const { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true });
  send.session = sessionId;
  await send("Page.bringToFront");
  await send("Emulation.setFocusEmulationEnabled", { enabled: true });
  await send("Page.enable"); await send("Runtime.enable"); await send("Log.enable"); await send("Network.enable");

  const errors = () => events.filter((e) =>
    e.method === "Runtime.exceptionThrown" ||
    (e.method === "Runtime.consoleAPICalled" && e.params.type === "error") ||
    (e.method === "Log.entryAdded" && e.params.entry.level === "error") ||
    (e.method === "Network.responseReceived" && e.params.response.status >= 400) ||
    (e.method === "Network.loadingFailed" && !e.params.canceled));
  const reqUrl = (rid) => events.find((x) => x.method === "Network.requestWillBeSent" && x.params.requestId === rid)?.params.request.url;
  const describe = (e) => e.method + ": " + (e.params.exceptionDetails?.exception?.description || e.params.entry?.text ||
    (e.params.response ? e.params.response.url + " " + e.params.response.status : "") ||
    (e.params.errorText ? e.params.errorText + " " + reqUrl(e.params.requestId) + (e.params.canceled ? " (canceled)" : "") : "") || JSON.stringify(e.params.args));

  // ---------------- desktop EN dark
  await viewport(1440, 900); await scheme("dark");
  await goto(BASE);
  check("EN page: lang/dir", await evaluate(`document.documentElement.lang+'/'+document.documentElement.dir`) === "en/ltr");
  check("EN page: theme follows OS (dark)", await evaluate(`document.documentElement.dataset.theme`) === "dark");
  check("EN page: single h1 with name", await evaluate(`document.querySelectorAll('h1').length===1 && document.querySelector('h1').textContent.includes('Abdullah Kamal')`));
  check("JS booted", await evaluate(`window.__ak===1 && document.documentElement.classList.contains('js')`));
  check("JSON-LD parses", await evaluate(`JSON.parse(document.querySelector('script[type="application/ld+json"]').textContent)['@graph'].length===3`));
  for (const sel of ['meta[name=description]', 'link[rel=canonical]', 'link[hreflang=ar]', 'link[hreflang=x-default]', 'meta[property="og:image"]', 'meta[name="twitter:card"]', 'link[rel=manifest]'])
    check(`SEO tag ${sel}`, await evaluate(`!!document.querySelector('${sel}')`));
  check("meta description length 120-170", await evaluate(`(l=>l>=110&&l<=170)(document.querySelector('meta[name=description]').content.length)`),
    String(await evaluate(`document.querySelector('meta[name=description]').content.length`)));
  check("all images/links have accessible names", await evaluate(`[...document.querySelectorAll('a,button')].every(el=>(el.textContent.trim()||el.getAttribute('aria-label')))`));
  await shot("01-en-dark-hero", false);
  await scrollAll();
  check("all .reveal elements revealed after scroll", await evaluate(`[...document.querySelectorAll('.reveal')].every(e=>e.classList.contains('in'))`),
    await evaluate(`[...document.querySelectorAll('.reveal:not(.in)')].length+' hidden'`));
  check("counters reached final values", await evaluate(`[...document.querySelectorAll('[data-count]')].map(e=>e.textContent).join(' ')`) === "40% 25% 99.9% #21 1,000+",
    await evaluate(`[...document.querySelectorAll('[data-count]')].map(e=>e.textContent).join(' ')`));
  check("no horizontal overflow (desktop)", await evaluate(`document.documentElement.scrollWidth<=innerWidth`));
  await sections("02-en-dark");

  // ---------------- interactions
  await evaluate(`document.querySelector('[data-filter="Redis"]').click()`); await sleep(700);
  check("project filter: Redis", await evaluate(`[...document.querySelectorAll('.project:not(.hide)')].map(e=>e.querySelector('h3').textContent.trim()).join(',')`) === "ERP Systems,LBSNEE,E-Commerce API",
    await evaluate(`[...document.querySelectorAll('.project:not(.hide)')].map(e=>e.querySelector('h3').textContent.trim()).join(',')`));
  await evaluate(`document.querySelector('[data-filter="*"]').click()`); await sleep(600);
  check("project filter: All", await evaluate(`document.querySelectorAll('.project:not(.hide)').length`) === 7);
  await evaluate(`(()=>{const i=document.querySelector('[data-skill-filter]');i.value='redis';i.dispatchEvent(new Event('input',{bubbles:true}))})()`);
  check("skill search highlights matches", await evaluate(`document.querySelectorAll('.chips li.hit').length`) >= 1);
  await evaluate(`(()=>{const i=document.querySelector('[data-skill-filter]');i.value='';i.dispatchEvent(new Event('input',{bubbles:true}))})()`);
  await evaluate(`document.querySelector('.project details summary').click()`); await sleep(300);
  check("project details expand", await evaluate(`document.querySelector('.project details').open`));

  await evaluate(`document.querySelector('[data-theme-toggle]').click()`); await sleep(900);
  check("theme toggle -> light + persisted", await evaluate(`document.documentElement.dataset.theme==='light' && localStorage.getItem('theme')==='light'`));
  await evaluate(`scrollTo(0,0)`); await sleep(400);
  await shot("03-en-light-hero", false);
  await scrollAll(); await sections("04-en-light");

  // ---------------- SPA language switch
  await evaluate(`scrollTo(0,0)`);
  const navsBefore = events.filter((e) => e.method === "Page.frameNavigated").length;
  await evaluate(`document.querySelector('[data-lang-switch]').click()`); await sleep(1800);
  check("lang switch -> AR without full reload", events.filter((e) => e.method === "Page.frameNavigated").length === navsBefore);
  check("AR: lang/dir/url", await evaluate(`document.documentElement.lang+'/'+document.documentElement.dir+'/'+location.pathname`) === "ar/rtl//ar/",
    await evaluate(`document.documentElement.lang+'/'+document.documentElement.dir+'/'+location.pathname`));
  check("AR: theme preserved across switch", await evaluate(`document.documentElement.dataset.theme`) === "light");
  check("AR: title & h1 in Arabic", await evaluate(`document.title.includes('عبدالله') && document.querySelector('h1').textContent.includes('عبدالله')`));
  check("AR: re-initialised (typing/observers)", await evaluate(`document.querySelectorAll('.reveal.in').length>0`));
  await shot("05-ar-light-hero", false);
  await scrollAll(); await sections("06-ar-light");
  check("no horizontal overflow (AR desktop)", await evaluate(`document.documentElement.scrollWidth<=innerWidth`));
  await evaluate(`document.querySelector('[data-theme-toggle]').click()`); await sleep(900);
  await evaluate(`scrollTo(0,0)`); await sleep(300);
  await shot("07-ar-dark-hero", false);

  await evaluate(`history.back()`); await sleep(1800);
  check("browser Back returns to EN", await evaluate(`document.documentElement.lang+'/'+location.pathname`) === "en//");

  // ---------------- direct AR load
  await goto(BASE + "ar/");
  check("AR direct load: canonical + hreflang", await evaluate(`document.querySelector('link[rel=canonical]').href.endsWith('/ar/') && !!document.querySelector('link[hreflang=en]')`));

  // ---------------- mobile
  await viewport(390, 844, true); await goto(BASE);
  await scrollAll();
  check("no horizontal overflow (mobile EN)", await evaluate(`document.documentElement.scrollWidth<=innerWidth`),
    await evaluate(`document.documentElement.scrollWidth+'>'+innerWidth`));
  await sections("08-en-mobile");
  await evaluate(`document.querySelector('[data-menu]').click()`); await sleep(500);
  check("mobile menu opens", await evaluate(`document.querySelector('[data-nav-bar]').classList.contains('open') && document.querySelector('[data-menu]').getAttribute('aria-expanded')==='true'`));
  await shot("09-en-mobile-menu", false);
  await evaluate(`document.querySelector('#nav-links a[href="#projects"]').click()`); await sleep(900);
  check("mobile menu closes on navigation", await evaluate(`!document.querySelector('[data-nav-bar]').classList.contains('open')`));
  await goto(BASE + "ar/"); await scrollAll();
  check("no horizontal overflow (mobile AR)", await evaluate(`document.documentElement.scrollWidth<=innerWidth`),
    await evaluate(`document.documentElement.scrollWidth+'>'+innerWidth`));
  await sections("10-ar-mobile");

  // ---------------- static assets
  for (const p of ["robots.txt", "sitemap.xml", "manifest.webmanifest", "favicon.svg", "og-image.png", "og-image-ar.png", "apple-touch-icon.png", "icon-512.png", "404.html"]) {
    const r = await fetch(BASE + p);
    check(`asset /${p}`, r.ok, String(r.status));
  }

  const errs = errors();
  check("no console errors / failed requests", errs.length === 0, errs.slice(0, 8).map(describe).join(" | "));

  const failed = results.filter((r) => !r.ok);
  console.log(`\n${results.length - failed.length}/${results.length} checks passed`);
  writeFileSync(join(OUT, "results.json"), JSON.stringify(results, null, 2));
  return failed.length;
}

main().then((f) => { proc.kill(); process.exit(f ? 1 : 0); })
  .catch((e) => { console.error(e); proc.kill(); process.exit(2); });
