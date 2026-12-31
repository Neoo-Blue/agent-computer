'use strict'
// The page on the phone of the person: it shows what pc asks on their computer, and sends the answer back, signed with a key that never leaves this phone. The other half is pc_phone.py, which says how it works.
const OURS = new URL('box', location.href.split(/[?#]/)[0]).href, TEST = /^(localhost|127\.0\.0\.1)$/.test(location.hostname), STAYS = 1800, SLOW = TEST ? 700 : 7000, HOLD = 600, U = navigator.userAgent // OURS: the letter box that lies beside this page
const ZH = /^zh/i.test(navigator.language || ''), say = (en, zh) => ZH ? zh : en
const APPLE = /iPhone|iPad|iPod/.test(U) || /Mac/.test(navigator.platform) && navigator.maxTouchPoints > 1
const PHONE = APPLE || /Android|Mobile|HarmonyOS/i.test(U) || navigator.maxTouchPoints > 1 && !/Win/.test(navigator.platform)
const ON_HOME_SCREEN = navigator.standalone === true || matchMedia('(display-mode: standalone)').matches
const IN_AN_APP = /MicroMessenger|FBA[NV]|Instagram|Line\//.test(U) // these open a page inside of themselves, where nothing can ring

const el = (tag, cls, ...what) => { const e = document.createElement(tag); if (cls) e.className = cls; e.append(...what); return e } // words only ever go in as words: nothing in a question becomes a part of the page
const button = (cls, text, f) => { const b = el('button', cls, text); b.type = 'button'; b.onclick = () => f(b); return b }
const main = document.getElementById('main'), foot = document.getElementById('foot')
const page = (...what) => { main.replaceChildren(...what); foot.replaceChildren(); shown = null }
let skew = 0 // by how much the clock of the letter box is ahead of the one of this phone, which may be wrong by hours
const now = () => Date.now() / 1000 + skew, clock = t => new Date((t - skew) * 1000).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })

// ---- the sealing, the same as in pc_phone.py
const S = crypto.subtle, bytes = s => new TextEncoder().encode(s), join = (...a) => { const r = new Uint8Array(a.reduce((n, b) => n + b.length, 0)); let i = 0; for (const b of a) { r.set(b, i); i += b.length } return r }
const b64 = b => btoa(String.fromCharCode(...new Uint8Array(b))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=/g, '')
const raw = s => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0))
const sha = async b => new Uint8Array(await S.digest('SHA-256', b))
const sealer = k => S.importKey('raw', k, 'AES-GCM', false, ['encrypt', 'decrypt'])
async function closed(key, what, kind) { const iv = crypto.getRandomValues(new Uint8Array(12)); return b64(join(iv, new Uint8Array(await S.encrypt({ name: 'AES-GCM', iv, additionalData: bytes(kind) }, key, bytes(JSON.stringify(what)))))) }
async function opened(key, text, kind) { try { const b = raw(text); return JSON.parse(new TextDecoder().decode(await S.decrypt({ name: 'AES-GCM', iv: b.slice(0, 12), additionalData: bytes(kind) }, key, b.slice(12)))) } catch { return null } } // null: not for us
async function byCode(code) {
  const k = await S.importKey('raw', bytes(code.toUpperCase().replace(/[^A-Z0-9]/g, '')), 'PBKDF2', false, ['deriveBits']), b = new Uint8Array(await S.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: bytes('pc phone 1'), iterations: 300000 }, k, 512))
  return ['pc' + [...b.slice(0, 16)].map(x => x.toString(16).padStart(2, '0')).join(''), await sealer(b.slice(32))]
}
const half = async pair => new Uint8Array(await S.exportKey('raw', pair.publicKey)) // the open one
async function agreed(own, mine, theirs) { // the key that only this phone and that computer can make: each has kept one half of its own to itself
  const x = await S.deriveBits({ name: 'ECDH', public: await S.importKey('raw', theirs, { name: 'ECDH', namedCurve: 'P-256' }, false, []) }, own.privateKey, 256)
  return S.deriveKey({ name: 'HKDF', hash: 'SHA-256', salt: new Uint8Array(), info: join(bytes('pc phone 1'), mine, theirs) }, await S.importKey('raw', x, 'HKDF', false, ['deriveKey']), { name: 'AES-GCM', length: 256 }, false, ['encrypt', 'decrypt'])
}
async function number(sign, key) { const n = String(new DataView((await sha(join(sign, key))).buffer).getUint32(0) % 1000000).padStart(6, '0'); return n.slice(0, 3) + ' ' + n.slice(3) }

// ---- what stays on this phone
const db = new Promise((ok, no) => { const r = indexedDB.open('pc', 1); r.onupgradeneeded = () => r.result.createObjectStore('kept'); r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error) })
async function kept(name, what) {
  const t = (await db).transaction('kept', what === undefined ? 'readonly' : 'readwrite'), s = t.objectStore('kept'), r = what === undefined ? s.get(name) : s.put(what, name)
  return new Promise((ok, no) => { t.oncomplete = () => ok(r.result); t.onerror = t.onabort = () => no(t.error) })
}
let hand_, computers = []
const hand = () => hand_ ||= (async () => { // the key that signs. Its secret half cannot be read out, not even by this page
  let k = await kept('hand'); if (!k) { k = await S.generateKey({ name: 'ECDSA', namedCurve: 'P-256' }, false, ['sign', 'verify']); await kept('hand', k) } return k
})()
const within = (ms, p) => Promise.race([p, new Promise((_, no) => setTimeout(no, ms, Error('too slow')))]) // where the service for notifications cannot be reached, nothing says so
let bells = Promise.resolve(); const bell = fresh => bells = bells.then(() => bell_(fresh)) // one after the other: two at once would get two addresses, and only one of them is good
async function bell_(fresh) { // where notifications for this phone go, one address for all its computers. null: nowhere
  try {
    if (Notification.permission != 'granted') return null
    const reg = await within(SLOW, navigator.serviceWorker.ready); let j = await kept('bell'), s = await reg.pushManager.getSubscription()
    if (fresh || !j) { j = await S.exportKey('jwk', (await S.generateKey({ name: 'ECDSA', namedCurve: 'P-256' }, true, ['sign', 'verify'])).privateKey); await kept('bell', { x: j.x, y: j.y, d: j.d }) }
    const pub = join(Uint8Array.of(4), raw(j.x), raw(j.y)), old = s && s.options && s.options.applicationServerKey
    if (s && (!old || b64(old) != b64(pub))) { await s.unsubscribe(); s = null }
    s = (s || await within(3 * SLOW, reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: pub }))).toJSON(); return { endpoint: s.endpoint, p256dh: s.keys.p256dh, auth: s.keys.auth, d: j.d }
  } catch { return null }
}
const its = async push => push ? b64(await sha(bytes(push.endpoint))).slice(0, 12) : ''

// ---- the letter box
async function post(box, topic, text) { const r = await fetch(`${box}/${topic}`, { method: 'POST', body: text, signal: AbortSignal.timeout(15000) }); if (!r.ok) throw Error(r.status) }
function line(box, topic, since, f) { // what lies there and what comes in. F gets each of it, and nothing when the connection is gone: it is taken up again by itself, from the beginning, until it is closed
  let s, beat, again, heard, answers = false, wait = 3000; const l = { lost: false, close() { s.onclose = s.onmessage = null; s.close(); clearInterval(beat); clearTimeout(again) } }
  const go = () => {
    s = new WebSocket(`${box.replace(/^http/, 'ws')}/${topic}/ws?since=${since}`); heard = true
    const gone = () => { l.close(); l.lost = true; again = setTimeout(go, wait); wait = Math.min(wait * 2, 20000); f() }; s.onclose = gone
    s.onmessage = e => { heard = true; if (e.data == 'pong') { answers = true; return } const m = JSON.parse(e.data); if (m.event == 'open') { l.lost = false; wait = 3000; skew = m.time - Date.now() / 1000 } f(m) }
    beat = setInterval(() => { if (answers && !heard) return gone(); heard = false; if (s.readyState == 1) s.send('ping') }, 20000) // a phone that changes its network does not always notice that the old connection is dead
  }
  go(); return l
}
async function tell(c, what) { // a letter to the computer. It believes only what is signed
  const d = JSON.stringify(what), s = b64(await S.sign({ name: 'ECDSA', hash: 'SHA-256' }, (await hand()).privateKey, bytes('pc answer 1\n' + d))); await post(c.box, c.topic + 'a', await closed(c.key, { d, s }, 'answer'))
}
async function tellBell(cs, push) { const e = await its(push); for (const c of cs) if (push && c.told != e) try { await tell(c, { push }); c.told = e } catch { } await kept('computers', computers) }

// ---- the first meeting
function ofLink(h = location.hash.slice(1)) { // CODE, or CODE&https://BOX with a letter box of their own
  try { h = decodeURIComponent(h) } catch { }
  const [, code, box] = /^\s*([A-Z0-9]{5}[^A-Z0-9]*[A-Z0-9]{5})(?:[&\s]+(\S+))?\s*$/i.exec(h) || []
  return code ? [code.toUpperCase().replace(/^(.{5}).*(.{5})$/, '$1-$2'), box && (/^https:\/\/[\w.-]+(:\d+)?(\/[\w./-]*)?$/.test(box) || TEST && /^http:\/\/(localhost|127\.0\.0\.1):\d+(\/[\w./-]*)?$/.test(box)) ? box.replace(/\/$/, '') : OURS] : []
}
const whole = (code, box) => code + (box == OURS ? '' : '&' + box)
const START = ofLink()[0] // the code with which this window was opened. The Home Screen keeps it for good
async function gone(code, ...used) { // whether a code is of no use any more: it was used, or has been known here for longer than any computer waits
  const all = await kept('codes') || {}; for (const c of used) all[c] = 0
  if (code) all[code] ??= Date.now(); await kept('codes', Object.fromEntries(Object.entries(all).slice(-50))); return code && Date.now() - all[code] > 9e5
}
const back = () => button('link', computers.length ? say('Back', '返回') : say('Type another code', '输入别的代码'), () => { history.replaceState(null, '', location.pathname); home() })
const h1 = t => el('h1', '', t), p = (t, cls) => el('p', cls || '', t)
function byHand() { // no code in the address
  const i = el('input'); i.id = 'code'; i.maxLength = 200; i.autocomplete = 'off'; i.autocapitalize = 'characters'; i.spellcheck = false; i.placeholder = 'XXXXX-XXXXX'
  const l = el('label', '', say('Or type the code that stands beside it', '或者输入二维码旁边的代码')), wrong = p('', 'bad'); l.htmlFor = 'code'
  const go = async () => {
    const [code, box] = ofLink(i.value); if (!code) return wrong.textContent = say('The code has ten letters and numbers', '代码一共十个字母和数字')
    if (await gone(code)) return wrong.textContent = say('This code has been used, or is too old. "pc phone new" on the computer shows a new one', '这个代码已经用过，或者过期了。在电脑上运行 pc phone new 会显示新的')
    history.replaceState(null, '', '#' + whole(code, box)); show()
  }
  i.onkeydown = e => e.key == 'Enter' && go()
  page(h1(say('Answer pc from this phone', '用这部手机回答 pc 的问题')), p(say('On your computer, run "pc phone" or ask your agent for it. A square comes up on the screen there: point the camera of this phone at it.', '在电脑上运行 pc phone，或者让 agent 来运行。电脑屏幕上会出现一个二维码：用这部手机的相机对准它。')), l, i, wrong, button('main wide', say('Go on', '继续'), go), computers.length ? button('link', say('Back', '返回'), home) : '')
}
function welcome(code, box, without, problem) {
  if (!PHONE) return page(h1(say('This page is for your phone', '这个页面要在手机上打开')), p(say('Point the camera of your phone at the square on this screen. On the computer itself an agent could press the buttons, so it does not answer here.', '请用手机相机对准屏幕上的二维码。如果就在电脑上回答，agent 自己也能按这些按钮，所以这里不能用。')))
  if (IN_AN_APP) return page(h1(say('Open this page in your browser', '请在浏览器里打开')), p(say('This app shows the page inside of itself, and cannot notify you. Open its menu (⋯) and choose "Open in browser".', '这个应用自带的页面收不到通知。请点右上角的“⋯”，选择“在浏览器打开”。')))
  if (APPLE && !ON_HOME_SCREEN && !without) {
    const code_ = el('span', 'code', whole(code, box))
    return page(h1(say('First put it on your Home Screen', '先把它添加到主屏幕')), p(say('Only from there an iPhone or iPad lets a page notify you.', 'iPhone 和 iPad 只允许主屏幕上的网页发通知。')),
      el('ol', '', el('li', '', say('Tap the Share button (the square with the arrow). If you do not see it, tap ⋯ first.', '点“分享”按钮（方框加箭头）。看不到的话，先点“⋯”。')), el('li', '', say('Choose "Add to Home Screen", then "Add".', '选择“添加到主屏幕”，再点“添加”。')), el('li', '', say('Open "pc asks" from the Home Screen. If it asks for the code: ', '从主屏幕打开“pc asks”。如果要填代码：'), code_)),
      p(say('Is it there already, for another computer? Open it, tap "Connect another computer" and type the code.', '主屏幕上已经有了，连的是另一台电脑？打开它，点“连接另一台电脑”，输入代码。'), 'soft'),
      button('link', say('Go on without notifications', '不要通知，直接继续'), () => welcome(code, box, true)), el('br'), back())
  }
  const wrong = p(problem || '', 'bad')
  page(h1(say('Answer pc from this phone', '用这部手机回答 pc 的问题')), p(say('When an agent on your computer has to ask you something, the question comes here too, with a notification. The first answer counts, here or there.', '电脑上的 agent 需要你点头时，问题也会发到这里，并弹出通知。在哪边回答都行，先答的算数。')),
    p(say('Everything is sealed on its way. Only this phone can sign your answers.', '内容全程加密，只有这部手机能签署你的回答。'), 'soft'), button('main wide', say('Connect this phone', '连接这部手机'), b => connect(code, box, b, wrong)), wrong, back())
}
async function called() { // how the question at the computer names this phone
  const m = await navigator.userAgentData?.getHighEntropyValues?.(['model']).catch(() => null); return m?.model || (/iPhone/.test(U) ? 'iPhone' : APPLE ? 'iPad' : /Android/.test(U) ? 'Android phone' : 'phone')
}
const pairs = {} // CODE: the key of this phone for that meeting. Whoever presses again after a letter that seemed to be lost shows the same number
async function connect(code, box, b, wrong) {
  b.disabled = true; b.textContent = say('Connecting …', '正在连接…'); wrong.textContent = ''
  try {
    await within(3 * SLOW, window.Notification?.requestPermission?.()).catch(() => { }); navigator.storage?.persist?.(); bell() // nobody waits for that one. It may take long the first time, and the computer hears of it afterwards
    const [topic, key] = await byCode(code), own = pairs[code] ||= await S.generateKey({ name: 'ECDH', namedCurve: 'P-256' }, false, ['deriveBits']), mine = await half(own), sign = await half(await hand())
    const answer = heard(box, topic, key); await post(box, topic, await closed(key, { name: await called(), sign: b64(sign), key: b64(mine) }, 'meet'))
    page(h1(say('Compare the numbers', '核对数字')), p(say('Your computer asks now whether this phone is yours. It has to show this number:', '电脑上现在会问这是不是你的手机。那里显示的必须是这个数字：')), el('div', 'number', await number(sign, mine)), p(say('If it does, choose "Yes, it is mine" there. If it shows another one, choose "No".', '一致就在电脑上点“Yes, it is mine”，不一致就点“No”。')))
    const m = await answer; await gone('', code, ...m?.ok && START ? [START] : []); history.replaceState(null, '', location.pathname)
    if (!m || !m.ok) return page(h1(say('This phone was not connected', '这部手机没有连上')), p(m ? say('The question at the computer was answered with No, or not at all.', '电脑上选了“No”，或者没有人回答。') : say('The computer has not answered within ten minutes.', '电脑十分钟内没有回应。')), p(say('To try again, run "pc phone" there once more: it shows a new code.', '要再试一次，请在电脑上重新运行 pc phone，会有新的代码。')), button('link', say('Go on', '继续'), show))
    const ours = await agreed(own, mine, raw(m.key)), it = await opened(ours, m.more, 'met'); if (!it) throw Error('sealed for somebody else')
    drop(it.topic); computers.push({ topic: it.topic, key: ours, box, n: String(it.n), since: Date.now(), told: '' }); await kept('computers', computers); fresh = it.topic; home()
  } catch (e) { welcome(code, box, true, say('That did not work. Is this phone online?', '没有成功。手机联网了吗？') + ` (${e && e.message || e})`) }
}
function heard(box, topic, key) { // what the computer says to it
  return new Promise(ok => { const l = line(box, topic, '10m', async e => { const m = await opened(key, e?.message || '', 'met'); if (m) end(m) }), end = m => { l.close(); ok(m) }; setTimeout(end, 600000, null) })
}

function drop(topic) { // a computer that is not known any more, or known anew: nothing of it stays, neither the line nor what it has asked
  computers = computers.filter(c => c.topic != topic); lines.get(topic)?.close(); lines.delete(topic); for (const [id, q] of asks) if (q.c.topic == topic) asks.delete(id)
}

// ---- the questions
const asks = new Map(), seen = new Set(), lines = new Map(); let shown = null, ready = false, fresh = '', saidBefore = {} // SHOWN: the parts of the page with the questions, while that one is to be seen
const WORDS = { No: '不允许', Yes: '是', 'Just once': '只这一次', 'Always here': '在这里总是允许', Always: '总是允许', Allow: '允许', 'Just this': '只分享这一次', 'Yes, always': '好，以后都分享', 'End and restart': '结束并重新启动', 'No more questions': '以后不再问', 'Take away': '去掉', 'Turn on': '打开' }
const word = a => ZH && Object.hasOwn(WORDS, a) ? WORDS[a] : a
function put(q) { // the question, and what else is said about it
  const [what, ...more] = q.split('\n\n'), m = ZH && /^The AI wants to press "([^]+)" in ([^\n]+)\.$/.exec(what); return [m ? `AI 想在 ${m[2]} 里按下“${m[1]}”` : what, more.join('\n\n')]
}
let moved = -HOLD, still, held = false, early = false // what has just moved is not pressed: whoever aimed at "No" would hit what lies there now
const calm = () => performance.now() - moved > HOLD
function slipped() { moved = performance.now(); early = held; document.body.classList.add('moving'); clearTimeout(still); still = setTimeout(() => document.body.classList.remove('moving'), HOLD + 20) }
addEventListener('pointerdown', () => { held = true; early = !calm() }, true)
for (const t of ['pointerup', 'pointercancel']) addEventListener(t, () => { held = false; if (early) slipped() }, true) // the finger came down too early, or something has moved below it: this press does not count
const places = () => new Map([...asks.values()].filter(q => q.bar?.isConnected).map(q => [q, q.bar.getBoundingClientRect().top]))
async function answer(q, a) {
  const was = [q.said, q.sent]; q.said = a; q.wrong = ''; q.sent = 0; draw()
  try {
    await tell(q.c, { id: q.id, h: b64(await sha(bytes([q.q, ...q.a].join('\n')))), a }) // it signs the very words that stood here
    q.sent = Date.now(); saidBefore[q.id] = [a, q.sent]; for (const k in saidBefore) if (saidBefore[k][1] < Date.now() - 9e6) delete saidBefore[k]
    await kept('said', saidBefore); setTimeout(draw, 5100)
  } catch { [q.said, q.sent] = was; q.wrong = say('Not sent: there is no connection. Try again', '没有发出去：网络不通。请再试一次') }
  draw()
}
function card(q) {
  const min = Math.floor((now() - q.at) / 60), age = min < 1 ? say('just now', '刚刚') : say(`${min} min ago`, `${min} 分钟前`), over = q.over !== undefined, late = q.sent && Date.now() - q.sent > 5000, how = [over, q.over, q.said, !!q.sent, q.wrong, late].join('|')
  if (q.el && q.how == how) { if (q.age.textContent != age) q.age.textContent = age; return q.el }
  const [what, more] = put(q.q); q.how = how; q.age = el('span', '', age); q.bar = null
  const top = el('div', 'top', el('span', '', q.c.n), q.age), e = el('section', over ? 'card over' : 'card', top, p(what, 'what'))
  if (over) e.append(p((q.here ? say('Answered at the computer: ', '已在电脑上回答：') : say('Done: ', '已生效：')) + word(q.over), 'how ' + (q.over == 'No' ? 'bad' : 'good')))
  else {
    if (more) e.append(p(more, 'more'))
    if (q.said) {
      e.append(p(word(q.said) + (q.sent ? '' : ' …'), 'what ' + (q.said == 'No' ? 'bad' : 'good')))
      if (late) e.append(p(say(`Sent. The computer is not waiting at the moment: this counts once, as soon as the agent comes back to it, until ${clock(q.until)}.`, `已发送。电脑现在没有在等：agent 再次回到这一步时生效一次，${clock(q.until)} 之前有效。`), 'more'), ...q.said == 'No' ? [] : [button('link', say('Take it back', '收回'), () => answer(q, 'No'))])
    } else e.append(q.bar = el('div', 'answers', ...['No', ...q.a].map((a, i) => button(i == 1 ? 'main' : '', word(a), () => calm() && answer(q, a)))))
    if (q.wrong) e.append(p(q.wrong, 'bad'))
  }
  if (q.el) { e.style.animation = 'none'; q.el.replaceWith(e) } return q.el = e
}
function draw() {
  if (!shown) return
  const were = places(), all = [...asks.values()].filter(q => q.q && q.at > now() - STAYS).sort((a, b) => a.at - b.at), open = all.filter(q => q.over === undefined), over = all.filter(q => q.over !== undefined).reverse()
  const lay = (box, es) => { for (const x of [...box.children]) if (!es.includes(x)) x.remove(); es.forEach((e, i) => box.children[i] == e || box.insertBefore(e, box.children[i] || null)) } // what stays is not touched
  lay(shown.open, open.map(card)); lay(shown.over, over.map(card))
  shown.empty.hidden = open.length > 0; shown.lost.hidden = ![...lines.values()].some(s => s.lost)
  shown.title.textContent = !ready ? say('Looking …', '正在查看…') : fresh ? say('Connected', '已连接') : say('Nothing to decide', '现在没有要你决定的事')
  shown.text.textContent = say('What pc asks on your computer comes here, and stays for half an hour.', '电脑上 pc 问的问题会出现在这里，保留半小时。')
  for (const [q, y] of places()) if (!(Math.abs(were.get(q) - y) < 2)) return slipped() // or it is new
}
async function hear(c, m) {
  if (seen.has(m.id)) return; seen.add(m.id)
  const d = await opened(c.key, m.message || '', 'question'); if (!d || !computers.includes(c)) return
  if (d.gone) return forget(c)
  const q = asks.get(d.id) || { id: d.id, c }; asks.set(d.id, q)
  if (d.over !== undefined) { q.over = String(d.over); q.here = !!d.here; draw(); (await navigator.serviceWorker?.getRegistration())?.getNotifications?.({ tag: d.id }).then(ns => ns.forEach(n => n.close())) }
  else if (typeof d.q == 'string' && Array.isArray(d.a)) {
    Object.assign(q, { q: d.q, a: d.a.map(String), at: m.time, until: m.time + STAYS }); fresh = ''; const s = saidBefore[d.id]; if (s && !q.said) { q.said = s[0]; q.sent = s[1] } draw()
    if (m.time > now() - STAYS) { const push = await bell(); if (push && d.e != await its(push)) { c.told = ''; tellBell([c], push) } } // it rang somewhere else
  }
}
function listen() {
  for (const c of computers) if (!lines.has(c.topic)) {
    lines.set(c.topic, line(c.box, c.topic, '12h', m => { if (m?.event == 'message') hear(c, m); else if (m?.event == 'open') { draw(); setTimeout(() => { ready = true; draw() }, 500) } else if (!m) draw() }))
  }
}
function silent() { for (const s of lines.values()) s.close(); lines.clear() }
async function home() {
  if (!computers.length) return byHand()
  const open = el('div'), over = el('div'), title = h1(''), text = p('', 'soft'), empty = el('div', 'empty', title, text), lost = p(say('No connection. It tries again by itself.', '网络不通，会自动重试。'), 'lost')
  lost.hidden = true; page(lost, open, empty, over); shown = { open, over, empty, title, text, lost }; draw(); listen(); rings()
}
let ringing = 0
async function rings() { // whether this phone rings, and where, may be different now
  if (!shown) return; below(); if (ringing++) return // it goes round once more then
  try { do { ringing = 1; const push = await bell(); await tellBell(computers, push) } while (ringing > 1) } finally { ringing = 0 }
}
function below() { // the computers, and whether this phone rings
  const N = window.Notification, may = N ? N.permission : '', rows = computers.map(c => {
    const row = el('div', 'row'), plain = () => row.replaceChildren(el('span', '', c.n), el('div', '', button('link', say('Forget', '删除'), sure))), sure = () => row.replaceChildren(el('span', '', say(`Forget ${c.n}?`, `删除 ${c.n}？`)), el('div', '', button('link', say('Yes', '删除'), () => forget(c, true)), button('link', say('No', '不删'), plain)))
    plain(); return row
  })
  const note = may == 'granted' ? '' : may == 'default' ? el('div', 'row', el('span', '', say('Notifications are off', '通知没有打开')), button('link', say('Turn on', '打开'), async () => { await N.requestPermission(); rings() }))
    : p(may ? say('Notifications are blocked for this page. Allow them in the settings of this phone, or questions are only to be seen here.', '这个页面的通知被禁止了。请在手机设置里允许，否则只有打开这里才能看到问题。') : say('This browser shows no notifications: questions are only to be seen here.', '这个浏览器不能发通知：只有打开这里才能看到问题。'), 'soft')
  foot.replaceChildren(note, ...rows, button('link', say('Connect another computer', '连接另一台电脑'), byHand))
}
async function forget(c, mine) { // MINE: said here, and not by the computer
  drop(c.topic); await kept('computers', computers); home()
  if (mine) { try { await tell(c, { gone: true }) } catch { } const push = await bell(true); tellBell(computers, push) } // and it cannot ring here any more
}

async function show() {
  const [code, box] = ofLink(); if (code && !await gone(code)) return welcome(code, box)
  home()
}
async function begin() {
  if (top !== self) return // not inside of another page
  if (location.protocol === 'http:' && !isSecureContext) return location.replace(location.href.replace('http:', 'https:')) // the address typed in without https: there a browser gives a page no key, no bell and no Home Screen
  document.documentElement.lang = ZH ? 'zh' : 'en'; navigator.serviceWorker?.register('sw.js').catch(() => { }); navigator.permissions?.query({ name: 'notifications' }).then(s => s.onchange = rings).catch(() => { })
  try { computers = await kept('computers') || []; saidBefore = await kept('said') || {}; await hand() }
  catch { return page(h1(say('Nothing can be kept here', '这里什么都存不下来')), p(say('This browser forgets everything about this page, so it cannot know your computer again. Is this a private window? Open the page in an ordinary one.', '这个浏览器不保存这个网页的任何内容，所以记不住你的电脑。是不是无痕窗口？请在普通窗口里打开。'))) }
  addEventListener('hashchange', show); setInterval(draw, 15000); addEventListener('online', () => { if (shown) { silent(); listen() } })
  document.addEventListener('visibilitychange', () => { if (document.hidden) silent(); else if (shown) { draw(); listen(); rings() } }) // they may have been in the settings of the phone
  show()
}
begin()
