"""Task page (task.html) helper for qa-tester: the scripted pre-check of the `auto` cases of
docs/TASK_PAGE_TESTS.md, and the session helper qa-tester uses to walk the other cases by hand.

qa-tester uses the catalog after every change that can affect task.html (see CLAUDE.md,
"Task page changes: pre-check and affected areas"). This script is step 1: it runs the
`auto` cases on both servers in a few minutes. It is not the verdict. Each case has an ID
(TP-<AREA>-NN) that matches a heading in the catalog. Everything runs offline: fixture tasks and a
generated WAV are served under /__fx__/ through Playwright request routing, third-party requests
are blocked or stubbed, and Web Speech (speechSynthesis, SpeechRecognition) is replaced by a
recording stub. session() opens a context with the same fixtures and stubs for manual walking.

Setup (from the repo root):
  git worktree add --detach <scratch>/base HEAD
  ln -s "$PWD/_content" <scratch>/base/_content           # optional: the snapshot is git-ignored
  python3 -m http.server 8101 &                           # changed (working tree)
  (cd <scratch>/base && python3 -m http.server 8102 &)    # baseline (HEAD)
Run:
  python3 .claude/scripts/task-page-regression.py \
      --changed http://localhost:8101 --baseline http://localhost:8102 --out <scratch>/tp

Options:
  --only <prefix>       run only cases whose ID starts with the prefix (e.g. TP-CLOZE). For
                        iteration only: the final QA run is always the full suite.
  --list                print the case IDs and exit
  --inventory           print the inventory self-check (ids / onclick elements on the page that
                        are missing from the catalog's Inventory table) and exit
  --no-shots            skip the screenshots for the `visual` cases
  --headed              show the browser
  --skip-catalog-check  don't require the catalog and the script to list the same auto cases
                        (development only)

Output in --out: results.json, report.md, shots/<name>.png (the `visual` screenshot set, for
both servers when --baseline is given).

Classification with --baseline: a case that passes on the baseline and fails on the changed
version is a REGRESSION; failing on both is PRE-EXISTING; failing only on the baseline is
CHANGED/FIXED (allowed only when the change says so). A case that fails, then passes on its one
retry, is reported as FLAKY (counts as a pass, but listed).

Exit code: 0 no regression (and, without --baseline, no failure); 1 at least one regression or
failure; 2 setup error (server not reachable, catalog and script out of sync).
"""
import argparse, base64, io, json, math, os, re, struct, sys, time, traceback, wave
from urllib.parse import urlparse, quote
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CATALOG = os.path.join(REPO, 'docs', 'TASK_PAGE_TESTS.md')

# ---------------------------------------------------------------------------------------------
# Selector map. A redesign that renames or moves a control updates this map, not the cases.
# ---------------------------------------------------------------------------------------------
SEL = {
  'cover': '#screen-cover',
  'transcript': '#transcriptText',
  'tips': '#practiceTips',
  'taskHeader': '#task-header',
  'taskTitle': '#task-title',
  'taskIcons': '#task-icons',
  'newTask': '#new-task',
  'openTask': '#open-task',
  'editTask': '#edit-task',
  'printTask': '#print-task',
  'downloadTask': '#download-task',
  'shareTask': '#share-link',
  'readLines': '#tts-lines-btn',
  'leftCol': '#left-column',
  'colSplitter': '#col-splitter',
  'playerBox': '#player-box',
  'settingsTag': '#settings-sign',
  'settingsPanel': '#playerManualControls',
  'settingsHideTag': '#playerManualControlsTag',
  'settingsClose': '#playerManualControls > .close-x01',
  'advancedTitle': '#loop-advanced-title',
  'advancedChevron': '#loop-chevron',
  'advanced': '#loop-advanced',
  'from': '#ReplayFrom',
  'to': '#ReplayTo',
  'fromKnob': '#ReplayFrom + button',
  'toKnob': '#ReplayTo + button',
  'playStop': '#playstop-button',
  'copyStartStop': '[onclick="copyStartStop()"]',
  'shareFragment': '#share-fragment',
  'speedSet': '#speed-set',
  'maxCues': '#max-cues',
  'repNum': '#rep-num',
  'timeShift': '#time-shift',
  'hopBack': '#hop-back',
  'hopForward': '#hop-forward',
  'timeMark': '.time-mark-btn',
  'loopThreshold': '#thresholdForLooping',
  'longLoop': '#longLoopCheckbox',
  'minSilence': '#min-silence',
  'pauseSlider': '#setpause',
  'pauseLabel': '#current-pause',
  'pauseBox': '#pause-box',
  'postRec': '#post-rec-set',
  'muteSwitch': '#mute-checkbox',
  'mediaUrl': '#media-url-input',
  'mediaUrlGo': '#media-url-input-box input[type=submit]',
  'openMedia': '#open-media',
  'masterSpeed': '#setpbr',
  'langSelect': '#language-select',
  'voiceSelect': '#voice-select',
  'voiceTest': '#voice-test',
  'ttsClickSwitch': '#tts-click-switch',
  'dicSwitch': '#use-dic-switch',
  'recSwitch': '#rec-switch',
  'tlangSelect': '#tr-language-select',
  'textActionBox': '#text-action-box',
  'topMenuBtn': '#topMenuBtn',
  'topMenu': '#topMenu',
  'topMenuClose': '#menuCloseBtn',
  'topMenuSettings': '#top-menu-settings',
  'topMenuReadLines': '#top-menu-read-lines',
  'topControls': '#top-controls',
  'topControlsClose': '#top-controls > .close-x01',
  'topSettings': '#top-settings',
  'tooltip': '#chunk-tooltip-menu',
  'ttSpeak': '#speak-btn',
  'ttAskAi': '#ask-ai-btn',
  'ttSearch': '#search-btn',
  'ttTranslate': '#translate-btn',
  'ttVocab': '#add-to-vocab-btn',
  'infopage': '#infopage',
  'infopageContent': '#infopage-content',
  'infopageClose': '#infopage-close',
  'infopageSave': '#infopage-save-yes',
  'infopageDiscard': '#infopage-save-no',
  'ytEditorUrl': '#media-url-input2',
  'overlayCtrls': '#tts-overlay-controls',
  'overlayClose': '#tts-overlay-controls > .close-x01',
  'overlayMode': '#ttsPlayMode',
  'overlayPlay': '#tts-play-pause-btn',
  'overlayPrev': '#play-prev-sentence',
  'overlayNext': '#play-next-sentence',
  'overlayTranslate': '#tts-translate-btn',
  'dictationBox': '#dictation-box',
  'dictation': '#dictationDiv',
  'episodeNav': '#episode-nav',
  'xAudioBox': '#x-audio-box',
  'dropzone': '.dropzone',
  'overlay': '.overlay',
  'cue': '#transcriptText button.cue',
  'gap': '#transcriptText input.cloze',
  'dropdown': '#transcriptText select.dropdown',
  'gapsToggle': '#transcriptText label.switch[title="Toggle gaps"]',
  'ttsTaskBtn': '#transcriptText .tts-speak-task',
  'nightBtn': '#night-mode-switch',
  'bottomMenu': '#bottomMenu',
  'startText': '#story',
  'startMedia': '#media-url',
  'startGo': '#go-btn',
}

# ---------------------------------------------------------------------------------------------
# Fixtures (quoted in full in docs/TASK_PAGE_TESTS.md, section "Fixtures")
# ---------------------------------------------------------------------------------------------
def make_wav(seconds=8, rate=16000):
  """Mono 16-bit WAV: 1 s of 440 Hz tone, 1 s of silence, repeated. The silence lets the pause
  extender and the silence detector work."""
  buf = io.BytesIO()
  w = wave.open(buf, 'wb')
  w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
  frames = bytearray()
  for sec in range(seconds):
    for n in range(rate):
      v = int(8000 * math.sin(2 * math.pi * 440 * n / rate)) if sec % 2 == 0 else 0
      frames += struct.pack('<h', v)
  w.writeframes(bytes(frames)); w.close()
  return buf.getvalue()

WAV = make_wav()

FX = {
  # FX-MAIN: cues on the generated WAV, gaps, dropdown, a TTS line, Toggle gaps, a task title
  'main.txt': """<x-vars audio=/__fx__/tone.wav task-title="Fixture header">
### Fixture task
:lang:en
1. 0:00-0:01 The cat sat on the mat.
2. 0:02-0:03 Dogs like to <<run => r__>> fast.
3. 0:04-0:05 Birds can fly high.
4. <))The weather is nice today.
Pick: [[is|**are|am]] they here?
Colour: [[blue/azure]]
Name: <<Anna>>
{x-view-gaps}
""",
  # FX-PLAIN: no x-vars, no media; two TTS lines
  'plain.txt': """### Plain task
<))Good morning, how are you?
<))I am fine, thank you.
""",
  # FX-SECTIONS: two language sections
  'sections.txt': """:section: de
<))Guten Morgen. Wie geht es dir?

:section: en
<))Good morning. How are you?
""",
  # FX-XVARS: task options
  'xvars.txt': """<x-vars task-title="Options task" task-icons=off doc-title="Options doc" r=3 speed="1, 0.8, 0.6" lang=de>
<))Das ist ein Test.
""",
  # FX-EPISODE: a folder with dir.info, episodes ep01..ep03 and an index
  'ep/dir.info': """index-file: ep-index.txt
doc-title: Fixture series
first-episode: 1
last-episode: 3
x-vars: show-settings
txt1: Folder text one
""",
  'ep/ep01.txt': "### Episode one\n{txt1}\n<))First episode line.\n",
  'ep/ep02.txt': "### Episode two\n{txt1}\n<))Second episode line.\n",
  'ep/ep03.txt': "### Episode three\n{txt1}\n<))Third episode line.\n",
  'ep/ep-index.txt': "### Fixture series index\n[Episode one](/?t=/__fx__/ep/ep01.txt)\n",
  # FX-VOCAB: a task with a :vocab: section
  'vocab.txt': """:lang:en
<))The weather is nice today.
<))We walk in the park.

:vocab:
weather = pogoda
park
""",
  # FX-CLOZE-TEXT: text-to-cloze mode
  'textcloze.txt': """<x-vars text-cloze>
Fill in: <<apple>> and <<pear => p__>>.
{x-view-gaps}
""",
}

MYMEMORY_REPLY = {'responseData': {'translatedText': 'FX-TRANSLATION'}, 'responseStatus': 200,
                  'matches': [{'translation': 'FX-TRANSLATION', 'quality': '74'}, {'translation': 'FX-LOW', 'quality': '10'}]}

INIT_JS = r"""
(() => {
  // --- speechSynthesis stub: fixed voices, records utterances, async start/end events ---
  const VOICES = [
    ['Fake en-GB', 'en-GB'], ['Fake en-US', 'en-US'], ['Fake de-DE', 'de-DE'], ['Fake fr-FR', 'fr-FR'],
    ['Fake es-ES', 'es-ES'], ['Fake pl-PL', 'pl-PL'], ['Fake cs-CZ', 'cs-CZ'], ['Fake zh-CN', 'zh-CN'],
    ['Fake ru-RU', 'ru-RU'], ['Fake it-IT', 'it-IT'],
  ].map(([name, lang], i) => ({name, lang, voiceURI: name, localService: true, default: i === 0}));
  window.__tts = [];
  window.__ttsDur = 120;
  class FakeUtterance extends EventTarget {
    constructor(text) { super(); this.text = text || ''; this.lang = ''; this.rate = 1; this.pitch = 1; this.volume = 1; this.voice = null; }
  }
  const fire = (u, type) => { const h = u['on' + type]; if (typeof h === 'function') h({type, utterance: u, elapsedTime: 0}); u.dispatchEvent(new Event(type)); };
  let current = null;
  const synth = {
    speaking: false, pending: false, paused: false, onvoiceschanged: null,
    getVoices() { return VOICES; },
    speak(u) {
      window.__tts.push({text: u.text, lang: u.lang || (u.voice && u.voice.lang) || '', rate: u.rate, voice: u.voice && u.voice.name});
      current = u; this.speaking = true;
      setTimeout(() => {
        if (current !== u) return;
        fire(u, 'start');
        setTimeout(() => { if (current !== u) return; current = null; this.speaking = false; fire(u, 'end'); }, window.__ttsDur);
      }, 10);
    },
    cancel() { if (current) { const u = current; current = null; this.speaking = false; setTimeout(() => fire(u, 'end'), 0); } },
    pause() { this.paused = true; }, resume() { this.paused = false; },
    addEventListener() {}, removeEventListener() {},
  };
  Object.defineProperty(window, 'speechSynthesis', {value: synth, configurable: true});
  window.SpeechSynthesisUtterance = FakeUtterance;
  setTimeout(() => { if (typeof synth.onvoiceschanged === 'function') synth.onvoiceschanged({}); }, 50);

  // --- SpeechRecognition stub (on unless the case disables it) ---
  if (!window.__noSTT) {
    window.__stt = {started: 0, lang: ''};
    class FakeRecognition extends EventTarget {
      constructor() { super(); this.lang = ''; this.phrases = []; this.continuous = false; this.interimResults = false; this.isOn = false; }
      start() { window.__stt.started++; window.__stt.lang = this.lang; window.__stt.active = this;
        setTimeout(() => { this.dispatchEvent(new Event('start')); if (this.onstart) this.onstart({}); }, 0); }
      stop() { this._end(); }
      abort() { this._end(); }
      _end() { setTimeout(() => { this.dispatchEvent(new Event('end')); if (this.onend) this.onend({}); }, 0); }
    }
    window.SpeechRecognition = FakeRecognition;
    window.webkitSpeechRecognition = FakeRecognition;
    // Emit a recognised phrase, as the browser would
    window.__sttSay = text => { const r = window.__stt.active; if (!r) return false;
      const e = {results: [[{transcript: text, confidence: 0.9}]]}; if (r.onresult) r.onresult(e); return true; };
  } else {
    delete window.SpeechRecognition; delete window.webkitSpeechRecognition;
  }

  // --- window.print counter ---
  window.__printed = 0;
  window.print = () => { window.__printed++; };
})();
"""

NO_STT_JS = 'window.__noSTT = true;'

# Ctrl+click: on macOS Chromium turns Ctrl+click into a context-menu click, so use ⌘ (the page accepts both)
CLICK_MOD = 'Meta' if sys.platform == 'darwin' else 'Control'

# Stand-in for translate.google.com/translate_a/element.js: renders the language select only
GT_STUB_JS = """window.google = window.google || {};
google.translate = {TranslateElement: function (opts, id) {
  const el = document.getElementById(id);
  if (el) el.innerHTML = '<select class="goog-te-combo"><option>Select Language</option><option value="de">German</option></select>';
}};
google.translate.TranslateElement.InlineLayout = {SIMPLE: 0, VERTICAL: 1, HORIZONTAL: 2};
"""


# ---------------------------------------------------------------------------------------------
# Case registry and helpers
# ---------------------------------------------------------------------------------------------
CASES = []

def case(cid, priority='P1', mobile=False, stt=True, ls=None, timeout=45):
  def deco(fn):
    CASES.append({'id': cid, 'priority': priority, 'fn': fn, 'mobile': mobile, 'stt': stt, 'ls': ls or {},
                  'timeout': timeout, 'doc': (fn.__doc__ or '').strip()})
    return fn
  return deco


class Fail(AssertionError):
  pass


ALLOWED_CONSOLE = [
  r'Failed to load resource',            # blocked third-party requests, <folder>/dir.info 404
  r'net::ERR_FAILED', r'net::ERR_BLOCKED', r'ERR_ABORTED',
  r'translate\.google', r'google\.translate', r'youtube',
]


class T:
  """Per-case test context: one fresh browser context and page."""

  def __init__(self, browser, base, c):
    self.base = base.rstrip('/')
    self.case = c
    vp = {'width': 375, 'height': 812} if c['mobile'] else {'width': 1280, 'height': 900}
    opts = dict(viewport=vp, permissions=['clipboard-read', 'clipboard-write', 'microphone'], accept_downloads=True)
    if c['mobile']:
      opts.update(is_mobile=True, has_touch=True, device_scale_factor=2)
    self.ctx = browser.new_context(**opts)
    self.ctx.set_default_timeout(5000)
    if not c['stt']:
      self.ctx.add_init_script(NO_STT_JS)
    if c['ls']:
      js = 'if (!sessionStorage.__lsSeeded) { sessionStorage.__lsSeeded = 1; %s }' % ''.join(
        'localStorage.setItem(%s, %s);' % (json.dumps(k), json.dumps(v)) for k, v in c['ls'].items())
      self.ctx.add_init_script(js)
    self.ctx.add_init_script(INIT_JS)
    self.ctx.route(lambda u: True, self._route)
    self.errors = []
    self.external = []
    self.page = None
    self.new_page()

  # --- network ---
  def _route(self, route):
    req = route.request
    u = urlparse(req.url)
    host = urlparse(self.base).netloc
    if u.netloc == host:
      if u.path.startswith('/__fx__/'):
        name = u.path[len('/__fx__/'):]
        if name.endswith('.wav'):
          return route.fulfill(status=200, body=WAV, headers={'Content-Type': 'audio/wav', 'Accept-Ranges': 'bytes'})
        if name in FX:
          return route.fulfill(status=200, body=FX[name], headers={'Content-Type': 'text/plain; charset=utf-8'})
        return route.fulfill(status=404, body='not found')
      return route.continue_()
    if u.scheme in ('data', 'blob'):
      return route.continue_()
    self.external.append(req.url)
    if u.netloc == 'translate.google.com' and u.path.endswith('/element.js'):
      return route.fulfill(status=200, body=GT_STUB_JS, headers={'Content-Type': 'text/javascript'})
    if 'mymemory' in u.netloc:
      return route.fulfill(status=200, body=json.dumps(MYMEMORY_REPLY), headers={'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'})
    if u.netloc.endswith('wikipedia.org') or u.netloc.endswith('wiktionary.org'):
      return route.fulfill(status=404, body='{}', headers={'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'})
    if 'oxforddictionaries' in u.netloc or u.path.endswith('.mp3'):
      return route.fulfill(status=200, body=WAV, headers={'Content-Type': 'audio/wav', 'Access-Control-Allow-Origin': '*'})
    if req.resource_type == 'document':  # popups and new tabs: keep their URL checkable
      return route.fulfill(status=200, body='<!DOCTYPE html><title>stub</title>', headers={'Content-Type': 'text/html'})
    return route.abort()

  def new_page(self):
    self.page = self.ctx.new_page()
    self.page.on('pageerror', lambda e: self.errors.append('pageerror: ' + str(e).splitlines()[0][:300]))
    self.page.on('console', self._console)
    return self.page

  def _console(self, m):
    if m.type != 'error':
      return
    if any(re.search(p, m.text) for p in ALLOWED_CONSOLE):
      return
    self.errors.append('console: ' + m.text[:300])

  def close(self):
    try:
      self.ctx.close()
    except Exception:
      pass

  # --- navigation ---
  def go(self, path, ready=True, page=None):
    p = page or self.page
    p.goto(self.base + path, wait_until='load', timeout=20000)
    if ready:
      self.wait_ready(p)
    return p

  def wait_ready(self, p=None):
    p = p or self.page
    p.wait_for_function("""() => typeof gstore !== 'undefined' && typeof tts !== 'undefined'
      && typeof recognition !== 'undefined' && typeof wrstore !== 'undefined'
      && document.readyState === 'complete'
      && (() => { const c = document.getElementById('screen-cover'); return !c || c.classList.contains('hidden') || getComputedStyle(c).display === 'none'; })()
      && !document.querySelector('#transcriptText .spinner')""", timeout=15000)
    p.wait_for_timeout(400)  # let async scripts (tts/stt/word-ref) settle

  def task(self, name, extra=''):
    return self.go('/task.html?t=/__fx__/' + name + extra)

  def reload(self):
    self.page.reload(wait_until='load')
    self.wait_ready()

  # --- evaluation ---
  def js(self, expr, arg=None, page=None):
    p = page or self.page
    return p.evaluate(expr, arg) if arg is not None else p.evaluate(expr)

  def wait(self, expr, msg, timeout=5000, arg=None):
    try:
      if arg is None:
        self.page.wait_for_function(expr, timeout=timeout)
      else:
        self.page.wait_for_function(expr, arg=arg, timeout=timeout)
    except PWTimeout:
      raise Fail('timed out waiting: ' + msg)

  def sleep(self, ms):
    self.page.wait_for_timeout(ms)

  # --- interaction ---
  def sel(self, key):
    return SEL.get(key, key)

  def click(self, key, **kw):
    self.page.click(self.sel(key), **kw)

  def js_click(self, key):
    """Click through the DOM: for elements a fixed overlay covers or that are off-screen by design."""
    self.js('s => document.querySelector(s).click()', self.sel(key))

  def fill(self, key, value):
    self.page.fill(self.sel(key), value)

  def press(self, keys):
    self.page.keyboard.press(keys)

  def open_settings(self):
    if not self.shown('settingsPanel'):
      self.click('settingsTag'); self.sleep(250)

  def open_advanced(self):
    self.open_settings()
    if not self.shown('advanced'):
      self.click('advancedTitle'); self.sleep(250)

  def shown(self, key, page=None):
    return self.js("""s => { const e = document.querySelector(s); if (!e) return false;
      if (e.closest('[hidden]') || e.closest('.hidden')) return false;
      const st = getComputedStyle(e); if (st.display === 'none' || st.visibility === 'hidden') return false;
      const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; }""", self.sel(key), page=page)

  def value(self, key):
    return self.js('s => document.querySelector(s).value', self.sel(key))

  def text(self, key):
    return self.js("s => (document.querySelector(s) || {}).innerText || ''", self.sel(key))

  def classes(self, key):
    return self.js("s => [...document.querySelector(s).classList]", self.sel(key))

  def ls(self, k):
    return self.js('k => localStorage.getItem(k)', k)

  def tts(self):
    return self.js('() => window.__tts')

  def tts_clear(self):
    self.js('() => { window.__tts.length = 0; }')

  def clipboard(self):
    return self.js('() => navigator.clipboard.readText()')

  def set_clipboard(self, s):
    self.js('s => navigator.clipboard.writeText(s)', s)

  def message(self):
    """Text of the transient message (displayMessage / displayAlarmMessage)."""
    return self.js("""() => [...document.querySelectorAll('.message, #message, .alarm-message, .msg-box, [id*=message]')]
      .filter(e => e.offsetParent !== null || getComputedStyle(e).position === 'fixed').map(e => e.innerText).join(' | ')""")

  def overlay_text(self):
    return self.js("() => { const o = document.querySelector('.overlay'); return o && getComputedStyle(o).display !== 'none' ? o.innerText : ''; }")

  def popup(self, action, timeout=4000):
    """Run action (a callable) and return the URL of the popup/new tab it opens."""
    try:
      with self.ctx.expect_page(timeout=timeout) as pi:
        action()
      pg = pi.value
      try:
        pg.wait_for_load_state('domcontentloaded', timeout=3000)
      except PWTimeout:
        pass
      url = pg.url
      pg.close()
      return url
    except PWTimeout:
      raise Fail('no popup opened')

  def select_text(self, needle, root='#transcriptText', dbl=True):
    """Select the first occurrence of `needle` inside root by a mouse drag (as a user would)."""
    box = self.js("""([needle, root]) => {
      const w = document.createTreeWalker(document.querySelector(root), NodeFilter.SHOW_TEXT);
      let t; while ((t = w.nextNode())) { if (t.textContent.includes(needle)) break; }
      if (!t) return null;
      const i = t.textContent.indexOf(needle); const r = document.createRange();
      r.setStart(t, i); r.setEnd(t, i + needle.length); r.startContainer.parentElement.scrollIntoView({block: 'center'});
      const b = r.getBoundingClientRect(); return [b.left + 1, b.top + b.height / 2, b.right - 1];
    }""", [needle, root])
    if not box:
      raise Fail('text not found: ' + needle)
    x0, y, x1 = box
    self.page.mouse.move(x0, y)
    self.page.mouse.down()
    self.page.mouse.move(x1, y, steps=5)
    self.page.mouse.up()
    self.sleep(400)
    return box

  def word_point(self, needle, root='#transcriptText'):
    box = self.js("""([needle, root]) => {
      const w = document.createTreeWalker(document.querySelector(root), NodeFilter.SHOW_TEXT);
      let t; while ((t = w.nextNode())) { if (t.textContent.includes(needle)) break; }
      if (!t) return null;
      const i = t.textContent.indexOf(needle); const r = document.createRange();
      r.setStart(t, i); r.setEnd(t, i + needle.length); t.parentElement.scrollIntoView({block: 'center'});
      const b = r.getBoundingClientRect(); return [b.left + b.width / 2, b.top + b.height / 2];
    }""", [needle, root])
    if not box:
      raise Fail('text not found: ' + needle)
    return box

  def click_word(self, needle, modifiers=None, root='#transcriptText'):
    x, y = self.word_point(needle, root)
    if modifiers:
      for m in modifiers:
        self.page.keyboard.down(m)
    self.page.mouse.click(x, y)
    if modifiers:
      for m in modifiers:
        self.page.keyboard.up(m)
    self.sleep(500)

  def player(self):
    return self.js("""() => ({t: htmlPlayer.currentTime, paused: htmlPlayer.paused, rate: htmlPlayer.playbackRate,
      src: htmlPlayer.src, id: htmlPlayer.id, muted: htmlPlayer.muted, looper: !!players.looperInUse})""")

  def wait_player(self, cond, msg, timeout=6000):
    self.wait('() => { const p = htmlPlayer; return %s; }' % cond, msg, timeout)

  def tooltip_shown(self):
    return self.js("""() => { const t = document.querySelector('#chunk-tooltip-menu');
      return parseFloat(t.style.top) >= 0 && getComputedStyle(t).visibility !== 'hidden'; }""")

  def no_hscroll(self):
    return self.js('() => document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1')

  def shot(self, path, full=False):
    self.page.screenshot(path=path, full_page=full)


def eq(actual, expected, msg=''):
  if actual != expected:
    raise Fail('%s: expected %r, got %r' % (msg or 'value', expected, actual))

def ok(cond, msg):
  if not cond:
    raise Fail(msg)

def has(container, item, msg=''):
  if item not in container:
    raise Fail('%s: %r not in %r' % (msg or 'contains', item, container if len(str(container)) < 400 else str(container)[:400] + '…'))

def near(actual, expected, tol, msg=''):
  if actual is None or abs(actual - expected) > tol:
    raise Fail('%s: expected %s ±%s, got %r' % (msg or 'value', expected, tol, actual))

def match(pattern, s, msg=''):
  if not re.search(pattern, s or ''):
    raise Fail('%s: %r does not match /%s/' % (msg or 'text', (s or '')[:300], pattern))


# The cases are registered by the imports below (one module per area would break the single-file
# rule of .claude/scripts, so they follow in this file).
# =============================================================================================
# LOAD: loading tasks and task options
# =============================================================================================
@case('TP-LOAD-01', 'P0')
def tp_load_01(t):
  """FX-MAIN renders cues, gaps, dropdown, TTS line, title and HTML player"""
  t.task('main.txt')
  r = t.js("""() => ({h3: document.querySelector('#transcriptText h3')?.innerText,
    cues: document.querySelectorAll('#transcriptText button.cue').length,
    gaps: document.querySelectorAll('#transcriptText input.cloze').length,
    dd: document.querySelectorAll('#transcriptText select.dropdown').length,
    ttsBtns: document.querySelectorAll('#transcriptText .tts-speak-task').length,
    cueTimes: [...document.querySelectorAll('#transcriptText button.cue')].map(b => b.getAttribute('time'))})""")
  eq(r['h3'], 'Fixture task', 'heading')
  eq(r['cues'], 3, 'cue buttons'); eq(r['cueTimes'], ['0:00-0:01', '0:02-0:03', '0:04-0:05'], 'cue times')
  eq(r['gaps'], 3, 'gaps'); eq(r['dd'], 1, 'dropdowns'); eq(r['ttsBtns'], 1, 'TTS line buttons')
  ok(t.shown('taskHeader'), 'task header shown'); eq(t.text('taskTitle'), 'Fixture header', 'task title')
  ok(t.shown('leftCol'), 'left column (player) shown')
  p = t.player(); ok(p['src'].endswith('/__fx__/tone.wav'), 'player src ' + p['src']); ok(p['paused'], 'player not autoplaying')
  ok(not t.shown('cover'), 'loading cover hidden')


@case('TP-LOAD-02', 'P1')
def tp_load_02(t):
  """A task without x-vars: header with the default title, no player column"""
  t.task('plain.txt')
  ok(t.shown('taskHeader'), 'task header shown'); eq(t.text('taskTitle'), 'Click on words to hear', 'default task title')
  ok(not t.shown('leftCol'), 'left column hidden without media')
  eq(t.text('transcript').strip(), 'Plain task\nGood morning, how are you?\nI am fine, thank you.', 'text')
  eq(t.js("() => document.title"), 'Play video fragments to boost listening and pronunciation skills', 'document title')


@case('TP-LOAD-03', 'P1')
def tp_load_03(t):
  """x-vars task-title, task-icons=off, doc-title, r, speed, lang"""
  t.task('xvars.txt')
  eq(t.text('taskTitle'), 'Options task', 'task title'); ok(not t.shown('taskIcons'), 'task icons hidden')
  eq(t.js("() => document.title"), 'Options doc', 'document title')
  eq(t.value('repNum'), '3', 'rep-num'); eq(t.value('speedSet'), '1, 0.8, 0.6', 'speed factors')
  eq(t.value('langSelect'), 'de', 'speech language')


@case('TP-LOAD-04', 'P1')
def tp_load_04(t):
  """?l= loads a base64-encoded task"""
  l = base64.b64encode('### Encoded task\n<))Hello from base64.'.encode()).decode()
  t.go('/task.html?l=' + quote(l, safe=''))
  eq(t.text('transcript').strip(), 'Encoded task\nHello from base64.', 'decoded text')
  eq(t.js("() => document.querySelectorAll('#transcriptText .tts-speak-task').length"), 1, 'TTS button')


@case('TP-LOAD-05', 'P1')
def tp_load_05(t):
  """?txt= with a language prefix, - for space, -- for hyphen, ~~ for a new line"""
  t.go('/task.html?txt=de/Guten-Tag~~Wie-geht--es')
  eq(t.text('transcript').strip(), 'Guten Tag\nWie geht-es', 'text')
  eq(t.js("() => document.querySelectorAll('#transcriptText .tts-speak-task').length"), 2, 'one TTS button per line')
  eq(t.value('langSelect'), 'de', 'speech language'); eq(t.ls('langCode'), 'de', 'stored langCode')


@case('TP-LOAD-06', 'P0')
def tp_load_06(t):
  """?m= loads media only: player shown, empty task"""
  t.go('/task.html?m=/__fx__/tone.wav')
  p = t.player(); ok(p['src'].endswith('/__fx__/tone.wav'), 'player src'); ok(p['paused'], 'not autoplaying')
  ok(t.shown('playerBox') or t.shown('#html-audio') or t.shown('#html-video'), 'player visible')
  eq(t.text('transcript').strip(), '', 'no task text'); eq(t.text('taskTitle'), 'Click on words to hear', 'title')


@case('TP-LOAD-07', 'P2')
def tp_load_07(t):
  """A missing task (404): the cover goes away, the task area keeps its spinner, no message (known quirk Q1)"""
  t.go('/task.html?t=/__fx__/missing.txt', ready=False)
  t.sleep(2500)
  ok(not t.shown('cover'), 'loading cover hidden')
  ok(t.js("() => !!document.querySelector('#transcriptText .spinner')"), 'spinner still in the task area')


@case('TP-LOAD-08', 'P0')
def tp_load_08(t):
  """No parameters: the default start page (tasklist/default.txt) loads"""
  t.go('/task.html')
  eq(t.js("() => document.querySelector('#transcriptText h3')?.innerText"), 'Turn a text into language practice', 'heading')
  ok(t.shown('startText') and t.shown('startMedia') and t.shown('startGo'), 'text area, media field and Start button shown')
  ok(not t.shown('taskHeader'), 'task header hidden (x-vars without task-title)')


@case('TP-LOAD-09', 'P1')
def tp_load_09(t):
  """URL mapping: //x → drmedia.netlify.app/x, /2/x → raw.githubusercontent.com/xlcalc/blog/main/x"""
  t.go('/task.html?t=//en/none.txt', ready=False); t.sleep(2000)
  t.go('/task.html?t=/2/none.txt', ready=False); t.sleep(2000)
  t.errors.clear()  # the blocked fetches log "Dir.info fetch error"
  has(t.external, 'https://drmedia.netlify.app/en/none.txt', 'requested')
  has(t.external, 'https://drmedia.netlify.app/en/dir.info', 'dir.info probe')
  has(t.external, 'https://raw.githubusercontent.com/xlcalc/blog/main/none.txt', 'requested')


@case('TP-LOAD-10', 'P1')
def tp_load_10(t):
  """Practice tips block: shown under a normal task, collapsed; absent with no-practice-tips"""
  t.task('main.txt')
  ok(t.shown('tips'), 'practice tips shown'); has(t.text('tips'), 'Practice tips')
  t.go('/task.html?t=/tasklist/default.txt')
  ok(not t.shown('tips') or t.text('tips').strip() == '', 'no practice tips on the default page (no-practice-tips)')


@case('TP-LOAD-11', 'P1')
def tp_load_11(t):
  """A task from the local content snapshot loads (skipped without _content/)"""
  if not os.path.exists(os.path.join(REPO, '_content', 'en', 'a2', 'eaw', 'eaw01.txt')):
    return  # catalog: SKIP when the snapshot is missing; counts as pass
  t.go('/task.html?t=/_content/en/a2/eaw/eaw01.txt')
  has(t.text('transcript'), 'Episode 1: The interview')
  ok(t.js("() => document.querySelectorAll('#transcriptText button.cue').length") > 5, 'cue buttons')
  eq(t.js("() => document.title"), 'English at Work', 'doc-title from dir.info')


# =============================================================================================
# URL: playback and option parameters
# =============================================================================================
@case('TP-URL-01', 'P0')
def tp_url_01(t):
  """s, e fill From/To; c fills max cues"""
  t.task('main.txt', '&s=0:02&e=0:03&c=2')
  eq(t.value('from'), '0:02', 'From'); eq(t.value('to'), '0:03', 'To'); eq(t.value('maxCues'), '2', 'max cues')


@case('TP-URL-02', 'P1')
def tp_url_02(t):
  """r with speed: rep-num and speed factors as given"""
  t.task('main.txt', '&r=3&speed=1,0.5,0.8')
  eq(t.value('repNum'), '3', 'rep-num'); eq(t.value('speedSet'), '1,0.5,0.8', 'speed factors')


@case('TP-URL-03', 'P2')
def tp_url_03(t):
  """r without speed is overridden by the default speed factors: 2 repeats, "1, 0.7" (known quirk Q2)"""
  t.task('main.txt', '&r=3')
  eq(t.value('repNum'), '2', 'rep-num'); eq(t.value('speedSet'), '1, 0.7', 'speed factors')


@case('TP-URL-04', 'P1')
def tp_url_04(t):
  """r=0 sets an infinite loop"""
  t.task('main.txt', '&r=0')
  eq(t.value('repNum'), '0', 'rep-num'); ok(t.js('() => players.infiniteLoop'), 'players.infiniteLoop')


@case('TP-URL-05', 'P1')
def tp_url_05(t):
  """pause sets the pause factor slider and its label"""
  t.task('main.txt', '&pause=0.5')
  eq(t.value('pauseSlider'), '0.5', 'slider'); eq(t.text('pauseLabel'), '0.5x of the cue length', 'label')


@case('TP-URL-06', 'P1')
def tp_url_06(t):
  """lang and tlang set the speech and translation languages and store them"""
  t.task('plain.txt', '&lang=de&tlang=fr')
  eq(t.value('langSelect'), 'de', 'speech language'); eq(t.ls('langCode'), 'de', 'langCode')
  eq(t.value('tlangSelect'), 'fr', 'translate-to'); eq(t.ls('translLangCode'), 'fr', 'translLangCode')


@case('TP-URL-07', 'P1')
def tp_url_07(t):
  """record=1 turns the speech recording switch on; stt turns voice input on"""
  t.task('main.txt', '&record=1&stt')
  has(t.classes('recSwitch'), 'switch-on', 'recording switch'); ok(t.js('() => tstore.STT.switchIsOn'), 'STT switch')


@case('TP-URL-08', 'P1')
def tp_url_08(t):
  """nightmode=1 turns night mode on and stores it"""
  t.task('main.txt', '&nightmode=1')
  has(t.js('() => [...document.body.classList]'), 'night-mode', 'body class'); eq(t.ls('nightMode'), '1', 'nightMode')


@case('TP-URL-09', 'P1')
def tp_url_09(t):
  """video-size sets the player width and stores it"""
  t.task('main.txt', '&video-size=300')
  eq(t.js('() => players.videoWidth'), 300, 'players.videoWidth'); eq(t.ls('videoWidth'), '300', 'videoWidth')


@case('TP-URL-10', 'P2')
def tp_url_10(t):
  """from-words marks the task as opened from the Words page (vocab mode 4)"""
  t.task('plain.txt', '&from-words')
  ok(t.js('() => gstore.calledFromWords'), 'gstore.calledFromWords'); eq(t.js('() => gstore.vocabMode'), 4, 'vocab mode')


# =============================================================================================
# START: the default start page (tasklist/default.txt)
# =============================================================================================
def _btn(t, label):
  t.js("""l => [...document.querySelectorAll('#transcriptText a, #transcriptText button')]
    .find(b => b.innerText.includes(l)).click()""", label)
  t.sleep(300)


@case('TP-START-01', 'P0')
def tp_start_01(t):
  """Start practicing with an empty text area shows "Enter the text first" """
  t.go('/task.html')
  t.click('startGo'); t.sleep(300)
  eq(t.overlay_text().strip(), 'Enter the text first', 'message')


@case('TP-START-02', 'P0')
def tp_start_02(t):
  """Start practicing with text only builds a TTS task with a "< back" button; back restores the form"""
  t.go('/task.html')
  t.fill('startText', 'Hello world. This is a test.\nSecond line here.')
  t.click('startGo')
  t.wait("() => elid('transcriptText').innerText.includes('Second line here.')", 'task built')
  eq(t.text('transcript').strip(), '< back\nHello world. This is a test.\nSecond line here.', 'task text')
  eq(t.js("() => document.querySelectorAll('#transcriptText [data-sentence-index]').length"), 3, 'sentences')
  ok(not t.shown('leftCol'), 'no player without media')
  _btn(t, '< back')
  eq(t.value('startText'), 'Hello world. This is a test.\nSecond line here.', 'text restored')
  eq(t.js("() => document.querySelector('#transcriptText h3')?.innerText"), 'Turn a text into language practice', 'form back')


@case('TP-START-03', 'P0')
def tp_start_03(t):
  """Start practicing with timestamped text + media URL builds cues and loads the media"""
  t.go('/task.html')
  t.fill('startMedia', '/__fx__/tone.wav'); t.fill('startText', '0:00 First line.\n0:02 Second line.')
  t.click('startGo')
  t.wait("() => document.querySelectorAll('#transcriptText .cue').length === 2", 'two cues')
  eq(t.js("() => [...document.querySelectorAll('#transcriptText .cue')].map(c => c.getAttribute('time'))"), ['0:00-0:02', '0:02'], 'cue times')
  eq(t.text('transcript').strip(), '< back\nFirst line.\nSecond line.', 'task text')
  ok(t.player()['src'].endswith('/__fx__/tone.wav'), 'media loaded'); ok(t.shown('leftCol'), 'player column shown')


@case('TP-START-04', 'P1')
def tp_start_04(t):
  """The three sample buttons fill the form"""
  t.go('/task.html')
  t.js("() => document.querySelectorAll('#transcriptText .chevron-btn')[0].click()"); t.sleep(200)
  _btn(t, 'A short text in German')
  ok(t.value('startText').startswith('Shadowing ist eine effektive Methode'), 'German text'); eq(t.value('startMedia'), '', 'no media')
  _btn(t, 'A short text in two languages')
  ok(t.value('startText').startswith(':section: de\nShadowing ist'), 'two sections'); has(t.value('startText'), ':section: en')
  _btn(t, 'A video with a transcript')
  eq(t.value('startMedia'), 'https://www.youtube.com/watch?v=7CeNTtbhYLs', 'YouTube URL')
  ok(t.value('startText').startswith("0:00 Let's start with the shape of the mouth."), 'transcript')
  eq(len(t.value('startText').split('\n')), 18, 'transcript lines')


@case('TP-START-05', 'P1')
def tp_start_05(t):
  """The two collapsible blocks ("No text handy?", "How else can I use Audiodrill?") open and close independently"""
  t.go('/task.html')
  state = "() => [...document.querySelectorAll('#transcriptText .chevron-btn')].map(b => getComputedStyle((b.closest('.fold-row') || b).nextElementSibling.nextElementSibling).display !== 'none')"
  eq(t.js(state), [False, False], 'both collapsed')
  t.js("() => document.querySelectorAll('#transcriptText .chevron-btn')[0].click()"); t.sleep(200)
  eq(t.js(state), [True, False], 'first open')
  t.js("() => document.querySelectorAll('#transcriptText .chevron-btn')[1].click()"); t.sleep(200)
  eq(t.js(state), [True, True], 'both open')
  t.js("() => document.querySelectorAll('#transcriptText .chevron-btn')[0].click()"); t.sleep(200)
  eq(t.js(state), [False, True], 'first closed again')


@case('TP-START-06', 'P1')
def tp_start_06(t):
  """The inline "Enter URL here" field and the "open a local file" link load media"""
  t.go('/task.html')
  t.js("() => document.querySelectorAll('#transcriptText .chevron-btn')[1].click()"); t.sleep(200)
  t.page.fill('#transcriptText input[type=url]', '/__fx__/tone.wav')
  t.page.click('#transcriptText input[type=url] + input[type=submit]')
  t.wait("() => htmlPlayer.src.endsWith('/__fx__/tone.wav')", 'media from URL field')
  t.go('/task.html')
  t.page.set_input_files('#open-media2', files=[{'name': 'tone.wav', 'mimeType': 'audio/wav', 'buffer': WAV}])
  t.wait("() => htmlPlayer.src.startsWith('blob:')", 'media from local file')


@case('TP-START-07', 'P2')
def tp_start_07(t):
  """Links and pointers on the start page: hrefs and {{arrow:…}} targets exist"""
  t.go('/task.html')
  hrefs = t.js("() => [...document.querySelectorAll('#transcriptText a[href]')].map(a => a.getAttribute('href'))")
  for h in ['/?t=//en/a2/flatmates/bbc-flatmates-index.txt', '/?t=//en/a2/eaw/eaw-index.txt', '/?t=//en/voa.txt', '/irrverbs',
            '/?t=//en/grammar/articles1.txt', '/?t=//en/pronun/pronun-index.txt', '/?t=//zh/zh-index.txt', '/words',
            '/?t=/tasklist/live-tv.txt', '/?t=/tasklist/live-radio.txt', '/?game=new', '?t=/tasklist/shadowing.txt', '/tasks',
            '/info/?show=feedback']:
    has(hrefs, h, 'start page link')
  refs = t.js("() => [...document.querySelectorAll('#transcriptText span.task-tip[ref]')].map(e => [e.innerText, e.getAttribute('ref'), !!document.getElementById(e.getAttribute('ref'))])")
  eq([r[1] for r in refs], ['topMenuBtn', 'topMenuBtn', 'new-task', 'share-link', 'edit-task'], 'arrow targets')
  ok(all(r[2] for r in refs), 'every arrow target exists: %r' % refs)


# =============================================================================================
# HDR: task header icons, editor, file I/O
# =============================================================================================
@case('TP-HDR-01', 'P1')
def tp_hdr_01(t):
  """Header visibility: shown without x-vars or with task-title; hidden with x-vars and no title; icons hidden with task-icons=off"""
  t.task('plain.txt'); ok(t.shown('taskHeader'), 'shown without x-vars'); ok(t.shown('taskIcons'), 'icons shown')
  t.task('main.txt'); ok(t.shown('taskHeader'), 'shown with task-title')
  t.go('/task.html'); ok(not t.shown('taskHeader'), 'hidden: x-vars without task-title (default page)')
  t.task('xvars.txt'); ok(t.shown('taskHeader'), 'shown'); ok(not t.shown('taskIcons'), 'icons hidden by task-icons=off')


@case('TP-HDR-02', 'P0')
def tp_hdr_02(t):
  """Edit (Aa): editor shows the task source; a change + ✔ re-renders the task"""
  t.task('main.txt')
  t.click('editTask'); t.sleep(300)
  ok(t.shown('infopage'), 'editor open'); eq(t.js("() => elid('infopage-content').contentEditable"), 'true', 'editable')
  ok(t.shown('infopageSave') and t.shown('infopageDiscard'), '✔ and ✖ shown')
  eq(t.js("() => document.activeElement.id"), 'infopage-content', 'focus in editor')
  ok(t.text('infopageContent').startswith('<x-vars audio=/__fx__/tone.wav task-title="Fixture header">\n### Fixture task'), 'source text')
  t.js("() => { const c = elid('infopage-content'); c.innerText = c.innerText.replace('Fixture task', 'Edited title'); }")
  t.click('infopageSave'); t.sleep(800)
  ok(not t.shown('infopage'), 'editor closed')
  eq(t.js("() => document.querySelector('#transcriptText h3').innerText"), 'Edited title', 'task re-rendered')
  eq(t.js("() => document.querySelectorAll('#transcriptText button.cue').length"), 3, 'cues kept')


@case('TP-HDR-03', 'P1')
def tp_hdr_03(t):
  """Edit: ✖ discards changes; ✔ without a change does not re-render; the × close discards"""
  t.task('main.txt')
  t.click('editTask'); t.sleep(300)
  t.js("() => { const c = elid('infopage-content'); c.innerText = c.innerText.replace('Fixture task', 'Discarded'); }")
  t.click('infopageDiscard'); t.sleep(400)
  ok(not t.shown('infopage'), 'editor closed'); eq(t.js("() => document.querySelector('#transcriptText h3').innerText"), 'Fixture task', 'unchanged')
  t.js("() => { elid('transcriptText').dataset.mark = 'kept'; }")
  t.click('editTask'); t.sleep(300); t.click('infopageSave'); t.sleep(600)
  eq(t.js("() => elid('transcriptText').dataset.mark"), 'kept', 'no re-render without a change')
  t.click('editTask'); t.sleep(300)
  t.js("() => { const c = elid('infopage-content'); c.innerText = c.innerText.replace('Fixture task', 'Closed'); }")
  t.click('infopageClose'); t.sleep(400)
  ok(not t.shown('infopage'), 'closed'); eq(t.js("() => document.querySelector('#transcriptText h3').innerText"), 'Fixture task', 'unchanged')


@case('TP-HDR-04', 'P2')
def tp_hdr_04(t):
  """Edit: bold/italic made in the editor (<b>, <i>) are saved as *…* and ~…~ markup"""
  t.task('plain.txt')
  t.click('editTask'); t.sleep(300)
  t.js("() => { elid('infopage-content').innerHTML += '<br><b>Bold part</b> and <i>italic part</i>'; }")
  t.click('infopageSave'); t.sleep(800)
  ok(t.js("() => gstore.taskParts.sourceText.includes('*Bold part* and ~italic part~')"), 'markup in source')
  ok(t.js("() => [...document.querySelectorAll('#transcriptText b, #transcriptText strong')].some(e => e.innerText === 'Bold part')"), 'bold rendered')
  ok(t.js("() => [...document.querySelectorAll('#transcriptText i, #transcriptText em')].some(e => e.innerText === 'italic part')"), 'italic rendered')


@case('TP-HDR-05', 'P0')
def tp_hdr_05(t):
  """New task (🗋): URL field + transcript lines; ✔ builds a task with one cue per timestamp; ✖ discards"""
  t.task('main.txt')
  t.click('newTask'); t.sleep(300)
  ok(t.shown('infopage'), 'editor open'); eq(t.js("() => document.activeElement.id"), 'media-url-input2', 'focus in URL field')
  has(t.text('infopageContent'), 'Paste YouTube transcript lines below')
  t.click('infopageDiscard'); t.sleep(300)
  eq(t.js("() => document.querySelector('#transcriptText h3').innerText"), 'Fixture task', 'unchanged after ✖')
  t.click('newTask'); t.sleep(300)
  t.fill('ytEditorUrl', '/__fx__/tone2.wav')
  t.js("() => elid('infopage-content').insertAdjacentText('beforeend', '0:00 First line here.\\n0:02 Second line here.\\n')")
  t.click('infopageSave'); t.sleep(1200)
  eq(t.text('transcript').strip(), 'Source: /__fx__/tone2.wav\nPractice the following lines\nFirst line here.\nSecond line here.', 'task text')
  eq(t.js("() => [...document.querySelectorAll('#transcriptText .cue')].map(c => c.getAttribute('time'))"), ['0:00-0:02', '0:02'], 'cues')
  eq(t.js('() => tstore.startmedia'), '/__fx__/tone2.wav', 'media URL taken from the field (loading it: see TP-HDR-12)')


@case('TP-HDR-06', 'P1')
def tp_hdr_06(t):
  """Print calls window.print once"""
  t.task('main.txt')
  t.click('printTask'); t.sleep(300)
  eq(t.js('() => window.__printed'), 1, 'window.print calls')


@case('TP-HDR-07', 'P1')
def tp_hdr_07(t):
  """Download saves "audiodrill task YYYY-MM-DD__HH_MM_SS.txt": original-url line + task source"""
  t.task('main.txt')
  with t.page.expect_download() as d:
    t.click('downloadTask')
  match(r'^audiodrill task \d{4}-\d{2}-\d{2}__\d{2}_\d{2}_\d{2}\.txt$', d.value.suggested_filename, 'file name')
  body = open(d.value.path(), encoding='utf-8').read()
  eq(body, 'original-url=/__fx__/main.txt\n' + FX['main.txt'], 'file content')


@case('TP-HDR-08', 'P2')
def tp_hdr_08(t):
  """Download after New task still saves the previous task's source (known quirk Q3)"""
  t.task('plain.txt')
  t.click('newTask'); t.sleep(300)
  t.js("() => elid('infopage-content').insertAdjacentText('beforeend', '0:00 Brand new line.\\n')")
  t.click('infopageSave'); t.sleep(1000)
  has(t.text('transcript'), 'Brand new line.')
  with t.page.expect_download() as d:
    t.click('downloadTask')
  body = open(d.value.path(), encoding='utf-8').read()
  has(body, '### Plain task', 'previous source'); ok('Brand new line' not in body, 'new task not in the file')


@case('TP-HDR-09', 'P0')
def tp_hdr_09(t):
  """Share task copies https://audiodrill.com?l=<base64 of the task> and says "Link copied to clipboard" """
  t.task('plain.txt')
  t.click('shareTask'); t.sleep(300)
  clip = t.clipboard()
  ok(clip.startswith('https://audiodrill.com?l='), 'link: ' + clip[:60])
  decoded = base64.b64decode(clip.split('?l=', 1)[1]).decode('utf-8')
  eq(decoded, t.js('() => players.currentTask'), 'link encodes the current task')
  has(decoded, '<))I am fine, thank you.', 'task source in link')
  has(t.overlay_text(), 'Link copied to clipboard', 'message')


@case('TP-HDR-10', 'P1')
def tp_hdr_10(t):
  """Open task (📁): a .txt file replaces the task; with several files the first one is used; original-url= is kept"""
  t.task('plain.txt')
  t.page.set_input_files(SEL['openTask'], files=[{'name': 'a.txt', 'mimeType': 'text/plain', 'buffer': '### From file\n<))File line one.'.encode()}])
  t.wait("() => elid('transcriptText').innerText.includes('From file')", 'file loaded')
  eq(t.text('transcript').strip(), 'From file\nFile line one.', 'text')
  t.page.set_input_files(SEL['openTask'], files=[
    {'name': 'b.txt', 'mimeType': 'text/plain', 'buffer': 'original-url=/__fx__/plain.txt\n### Downloaded\n<))X.'.encode()},
    {'name': 'c.txt', 'mimeType': 'text/plain', 'buffer': b'### Second'}])
  t.wait("() => elid('transcriptText').innerText.includes('Downloaded')", 'first file loaded')
  eq(t.text('transcript').strip(), 'Downloaded\nX.', 'first line original-url= removed')
  eq(t.js('() => gstore.keptUrl'), '/__fx__/plain.txt', 'kept original url')


@case('TP-HDR-11', 'P1')
def tp_hdr_11(t):
  """Open task (📁) with an audio file loads it into the player"""
  t.task('plain.txt')
  t.page.set_input_files(SEL['openTask'], files=[{'name': 'tone.wav', 'mimeType': 'audio/wav', 'buffer': WAV}])
  t.wait("() => htmlPlayer.src.startsWith('blob:')", 'media loaded'); ok(t.shown('leftCol'), 'player column shown')


@case('TP-HDR-12', 'P2')
def tp_hdr_12(t):
  """New task does not load its media (no folder x-vars); a cue click says "Nothing to play!" (known quirk Q4)"""
  t.task('plain.txt')
  t.click('newTask'); t.sleep(300)
  t.fill('ytEditorUrl', '/__fx__/tone.wav')
  t.js("() => elid('infopage-content').insertAdjacentText('beforeend', '0:00 First line here.\\n')")
  t.click('infopageSave'); t.sleep(1000)
  eq(t.js("() => document.querySelectorAll('#transcriptText .cue').length"), 1, 'cue built')
  eq(t.player()['src'], '', 'no media loaded')
  t.click('cue'); t.sleep(800)
  has(t.overlay_text(), 'Nothing to play!', 'message')


# =============================================================================================
# DND: drag and drop
# =============================================================================================
def _drop(t, name, mime, content_js):
  dt = t.page.evaluate_handle("""([name, mime, content]) => { const d = new DataTransfer();
    d.items.add(new File([content], name, {type: mime})); return d; }""", [name, mime, content_js])
  return dt


@case('TP-DND-01', 'P1')
def tp_dnd_01(t):
  """Dragging over the page shows the drop zone; dropping a .txt hides it and loads the task"""
  t.task('plain.txt')
  eq(t.js("() => getComputedStyle(document.querySelector('.dropzone')).display"), 'none', 'drop zone hidden')
  dt = _drop(t, 'drop.txt', 'text/plain', '### Dropped task\n<))Dropped line.')
  t.page.dispatch_event('body', 'dragenter', {'dataTransfer': dt}); t.sleep(200)
  ok(t.shown('dropzone'), 'drop zone shown on dragenter')
  t.page.dispatch_event(SEL['dropzone'], 'dragover', {'dataTransfer': dt})
  t.page.dispatch_event(SEL['dropzone'], 'drop', {'dataTransfer': dt})
  t.wait("() => elid('transcriptText').innerText.includes('Dropped task')", 'task loaded from the dropped file')
  ok(not t.shown('dropzone'), 'drop zone hidden after drop')
  eq(t.text('transcript').strip(), 'Dropped task\nDropped line.', 'text')


@case('TP-DND-02', 'P1')
def tp_dnd_02(t):
  """Dropping an audio file loads it into the player; dragleave hides the drop zone"""
  t.task('plain.txt')
  dt = t.page.evaluate_handle("""() => { const d = new DataTransfer();
    d.items.add(new File([new Uint8Array(1000)], 'clip.wav', {type: 'audio/wav'})); return d; }""")
  t.page.dispatch_event('body', 'dragenter', {'dataTransfer': dt}); t.sleep(150)
  t.page.dispatch_event(SEL['dropzone'], 'dragleave', {'dataTransfer': dt}); t.sleep(150)
  ok(not t.shown('dropzone'), 'hidden on dragleave')
  t.page.dispatch_event('body', 'dragenter', {'dataTransfer': dt}); t.sleep(150)
  t.page.dispatch_event(SEL['dropzone'], 'drop', {'dataTransfer': dt})
  t.wait("() => htmlPlayer.src.startsWith('blob:')", 'media loaded from the dropped file')
  eq(t.js('() => players.mediaType'), 'audio', 'media type')


# =============================================================================================
# MEDIA: HTML player, cues and the replay loop (FX-MAIN on the generated WAV)
# =============================================================================================
TIMELINE_JS = """() => { window.__tl = []; const t0 = performance.now(); clearInterval(window.__tli);
  window.__tli = setInterval(() => window.__tl.push({ms: Math.round(performance.now() - t0), t: +htmlPlayer.currentTime.toFixed(2),
    paused: htmlPlayer.paused, rate: htmlPlayer.playbackRate,
    overlay: (document.querySelector('.overlay')?.innerText || '').replace(/\\n?×$/, '').trim(),
    cues: [...document.querySelectorAll('#transcriptText button.cue')].map(c => c.classList.contains('play-triangle') ? 'p' : '-').join(''),
    btn: elid('playstop-button').classList.contains('play-triangle-solid') ? 'play' : 'stop',
    range: elid('ReplayFrom').value + '-' + elid('ReplayTo').value}), 100); }"""


def _tl(t):
  return t.js('() => window.__tl')


def _cue(t, i):
  t.page.click('#transcriptText button.cue >> nth=%d' % i)


def _wait_idle(t, timeout=12000):
  t.wait("() => !players.looperInUse && htmlPlayer.paused", 'loop finished', timeout)


def _overlays(rows):
  seen = []
  for r in rows:
    if r['overlay'] and (not seen or seen[-1] != r['overlay']):
      seen.append(r['overlay'])
  return seen


@case('TP-MEDIA-01', 'P0')
def tp_media_01(t):
  """Cue click: plays from the cue start, fills From/To, shows the playing state, pauses at the cue end"""
  t.task('main.txt')
  t.js(TIMELINE_JS)
  _cue(t, 1)
  t.wait("() => !htmlPlayer.paused", 'playback started', 3000)
  p = t.player(); ok(2.0 <= p['t'] <= 2.6, 'starts at the cue start (0:02), t=%s' % p['t'])
  eq(t.value('from'), '0:02', 'From'); eq(t.value('to'), '0:03', 'To')
  ok(not t.js("() => document.querySelectorAll('#transcriptText button.cue')[1].classList.contains('play-triangle')"), 'cue shows playing state')
  ok('play-triangle-solid' not in t.classes('playStop'), 'play/stop button shows Stop')
  t.wait("() => htmlPlayer.paused && htmlPlayer.currentTime > 2.5", 'paused at the cue end', 3000)
  near(t.player()['t'], 3.0, 0.2, 'pause position')


@case('TP-MEDIA-02', 'P0')
def tp_media_02(t):
  """Default loop (rep-num 2, speed factors "1, 0.7"): Playing 1 of 2 → Repeat what you heard → Playing 2 of 2 at 0.7 → done"""
  t.task('main.txt', '&pause=0.5')
  t.js(TIMELINE_JS)
  _cue(t, 1)
  t.sleep(800); _wait_idle(t)
  rows = _tl(t)
  eq(_overlays(rows)[:4], ['Playing 1 of 2', 'Repeat what you heard', 'Playing 2 of 2', 'Repeat what you heard'], 'overlay sequence')
  rates = {r['rate'] for r in rows if not r['paused'] and r['overlay'] == 'Playing 2 of 2'}
  eq(rates, {0.7}, 'second play rate')
  ok(all(1.95 <= r['t'] <= 3.1 for r in rows if not r['paused']), 'stays inside the cue')
  t.sleep(300); last = _tl(t)[-1]
  eq(last['cues'], 'ppp', 'all cues back to ▷'); eq(last['btn'], 'play', 'button back to Play'); eq(t.player()['rate'], 1, 'rate restored')


@case('TP-MEDIA-03', 'P1')
def tp_media_03(t):
  """rep-num 1 (speed factors "1"): one play, "Playing 1 of 1", then the pause, then done"""
  t.task('main.txt', '&pause=0.5')
  t.open_advanced(); t.fill('repNum', '1')
  eq(t.value('speedSet'), '1', 'speed factors follow rep-num'); eq(t.ls('speedFactors'), '1', 'stored speedFactors')
  t.js(TIMELINE_JS); _cue(t, 1); t.sleep(800); _wait_idle(t)
  eq(_overlays(_tl(t)), ['Playing 1 of 1', 'Repeat what you heard'], 'overlay sequence')


@case('TP-MEDIA-04', 'P0')
def tp_media_04(t):
  """r=0: "Looping continuously..." and the cue replays until Escape"""
  t.task('main.txt', '&r=0')
  t.js(TIMELINE_JS); _cue(t, 1); t.sleep(4500)
  rows = _tl(t)
  has(_overlays(rows), 'Looping continuously...', 'overlay')
  starts = sum(1 for a, b in zip(rows, rows[1:]) if b['t'] < a['t'] - 0.5)
  ok(starts >= 1, 'replayed at least once (jumps back to the start): %d' % starts)
  t.press('Escape'); t.sleep(800)
  ok(t.player()['paused'], 'Escape stops'); eq(t.overlay_text().strip(), '', 'overlay cleared')


@case('TP-MEDIA-05', 'P1')
def tp_media_05(t):
  """max cues 2: after cue 2 the next cue (0:04-0:05) plays"""
  t.task('main.txt', '&pause=0.3&c=2')
  t.open_advanced(); t.fill('repNum', '1')
  t.js(TIMELINE_JS); _cue(t, 1); t.sleep(800); t.wait("() => elid('ReplayFrom').value === '0:04'", 'moved to the next cue', 6000)
  _wait_idle(t)
  ranges = []
  for r in _tl(t):
    if not r['paused'] and r['range'] not in ranges:
      ranges.append(r['range'])
  eq(ranges, ['0:02-0:03', '0:04-0:05'], 'played ranges')


@case('TP-MEDIA-06', 'P0')
def tp_media_06(t):
  """Clicking the playing cue pauses it; clicking it again resumes from the same position"""
  t.task('main.txt', '&pause=0.3')
  _cue(t, 1); t.sleep(700)
  _cue(t, 1); t.sleep(700)
  p = t.player(); ok(p['paused'], 'paused'); pos = p['t']; ok(2.0 < pos < 3.05, 'paused inside the cue: %s' % pos)
  eq(t.js("() => document.querySelectorAll('#transcriptText button.cue')[1].classList.contains('play-triangle')"), True, 'cue shows ▷')
  t.js(TIMELINE_JS); _cue(t, 1); t.wait("() => !htmlPlayer.paused", 'resumed', 3000); t.sleep(300)
  first = [r for r in _tl(t) if not r['paused']]
  near(first[0]['t'] if first else None, pos, 0.25, 'resumes from the pause position')


@case('TP-MEDIA-07', 'P0')
def tp_media_07(t):
  """Clicking another cue while one plays switches to it"""
  t.task('main.txt')
  _cue(t, 0); t.sleep(600)
  _cue(t, 2); t.wait("() => elid('ReplayFrom').value === '0:04' && !htmlPlayer.paused", 'switched to cue 3', 4000)
  ok(4.0 <= t.player()['t'] <= 5.1, 'plays cue 3')


@case('TP-MEDIA-08', 'P0')
def tp_media_08(t):
  """Escape stops playback and the loop"""
  t.task('main.txt')
  _cue(t, 1); t.wait("() => !htmlPlayer.paused", 'playing', 3000)
  t.press('Escape'); t.sleep(700)
  ok(t.player()['paused'], 'paused'); ok(not t.js('() => players.looperInUse'), 'loop stopped')
  ok('play-triangle-solid' in t.classes('playStop'), 'button back to Play')


@case('TP-MEDIA-09', 'P1')
def tp_media_09(t):
  """Holding left Ctrl halves the playback rate; releasing restores it. Right Ctrl hops back by the hop time"""
  t.task('main.txt', '&r=0')
  _cue(t, 2); t.wait("() => !htmlPlayer.paused && htmlPlayer.currentTime > 4.2", 'playing', 3000)
  t.page.keyboard.down('ControlLeft'); t.sleep(250)
  eq(t.player()['rate'], 0.5, 'rate while left Ctrl is held')
  t.page.keyboard.up('ControlLeft'); t.sleep(250)
  eq(t.player()['rate'], 1, 'rate after release')
  before = t.player()['t']
  t.press('ControlRight'); t.sleep(100)
  after = t.player()['t']
  ok(after < before - 0.6, 'hopped back about 1 s: %s → %s' % (before, after))


@case('TP-MEDIA-10', 'P1')
def tp_media_10(t):
  """The play/stop button plays the From/To range and stops it"""
  t.task('main.txt', '&s=0:04&e=0:05&pause=0.3')
  t.open_advanced()
  t.click('playStop'); t.wait("() => !htmlPlayer.paused", 'playing', 3000)
  ok(4.0 <= t.player()['t'] <= 5.1, 'plays From/To'); ok('play-triangle-solid' not in t.classes('playStop'), 'shows Stop')
  t.click('playStop'); t.sleep(700)
  ok(t.player()['paused'], 'stopped'); ok('play-triangle-solid' in t.classes('playStop'), 'shows Play')


@case('TP-MEDIA-11', 'P1')
def tp_media_11(t):
  """A cue without media says "Nothing to play!" """
  t.task('main.txt')
  t.js("() => { htmlPlayer.removeAttribute('src'); players.mediaState = 'none'; }")
  _cue(t, 1); t.sleep(800)
  has(t.overlay_text(), 'Nothing to play!', 'message')


# =============================================================================================
# ADV: Advanced settings (#loop-advanced)
# =============================================================================================
@case('TP-ADV-01', 'P1')
def tp_adv_01(t):
  """Advanced settings expand from the title and from the chevron, and collapse again"""
  t.task('main.txt')
  t.open_settings()
  ok(not t.shown('advanced'), 'collapsed by default')
  t.click('advancedTitle'); t.sleep(200); ok(t.shown('advanced'), 'expanded by the title')
  t.click('advancedTitle'); t.sleep(200); ok(not t.shown('advanced'), 'collapsed by the title')
  t.click('advancedChevron'); t.sleep(200); ok(t.shown('advanced'), 'expanded by the chevron')


@case('TP-ADV-02', 'P1')
def tp_adv_02(t):
  """The |||| knobs copy the current player time into From / To (format m:ss.s)"""
  t.task('main.txt'); t.open_advanced()
  t.js('() => { htmlPlayer.currentTime = 1.5; }'); t.sleep(200)
  t.click('fromKnob'); eq(t.value('from'), '0:01.5', 'From')
  t.js('() => { htmlPlayer.currentTime = 4; }'); t.sleep(200)
  t.click('toKnob'); eq(t.value('to'), '0:04', 'To')


@case('TP-ADV-03', 'P1')
def tp_adv_03(t):
  """Copy start/stop: copies "From-To " to the clipboard; Shift+click copies To into From"""
  t.task('main.txt', '&s=0:02&e=0:03'); t.open_advanced()
  t.click('copyStartStop'); t.sleep(200)
  eq(t.clipboard(), '0:02-0:03 ', 'clipboard')
  t.page.keyboard.down('Shift'); t.click('copyStartStop'); t.page.keyboard.up('Shift'); t.sleep(200)
  eq(t.value('from'), '0:03', 'From after Shift+click'); eq(t.value('to'), '0:03', 'To')


@case('TP-ADV-04', 'P1')
def tp_adv_04(t):
  """Copy start/stop while the task editor is open also appends "From-To " to the editor"""
  t.task('main.txt', '&s=0:02&e=0:03'); t.open_advanced()
  t.click('newTask'); t.sleep(300)
  t.js_click('copyStartStop'); t.sleep(200)
  ok(t.text('infopageContent').rstrip().endswith('0:02-0:03'), 'appended to the editor: %r' % t.text('infopageContent')[-40:])


@case('TP-ADV-05', 'P1')
def tp_adv_05(t):
  """Share fragment: copies https://audiodrill.com?m=<media>&s=<From>&e=<To>&speed=<factors>; without media: "No video/audio to share" """
  t.task('main.txt', '&s=0:02&e=0:03'); t.open_advanced()
  t.click('shareFragment'); t.sleep(200)
  eq(t.clipboard(), 'https://audiodrill.com?m=/__fx__/tone.wav&s=0:02&e=0:03&speed=1,0.7', 'clipboard')
  has(t.overlay_text(), 'Link copied to clipboard', 'message')
  t.task('plain.txt')  # no media: the player column, and the settings in it, are hidden
  t.js_click('shareFragment'); t.sleep(300)
  has(t.overlay_text(), 'No video/audio to share', 'message without media')


@case('TP-ADV-06', 'P0')
def tp_adv_06(t):
  """Hop back / forward move the player by the hop time (default 1 s); Alt+click hops 7×"""
  t.task('main.txt'); t.open_advanced()
  eq(t.value('timeShift'), '1', 'default hop')
  t.js('() => { htmlPlayer.currentTime = 4; }'); t.sleep(100)
  t.click('hopBack'); near(t.player()['t'], 3, 0.05, 'after hop back')
  t.click('hopForward'); near(t.player()['t'], 4, 0.05, 'after hop forward')
  t.fill('timeShift', '0.5'); t.click('hopForward'); near(t.player()['t'], 4.5, 0.05, 'hop 0.5')
  t.page.keyboard.down('Alt'); t.click('hopBack'); t.page.keyboard.up('Alt')
  near(t.player()['t'], 1.0, 0.05, 'Alt hop back = 7 × 0.5')


@case('TP-ADV-07', 'P1')
def tp_adv_07(t):
  """Time mark 🕑 copies the current time ("2.3\\n") and says "2.3 copied to clipboard" """
  t.task('main.txt'); t.open_advanced()
  t.js('() => { htmlPlayer.currentTime = 2.34; }'); t.sleep(100)
  t.click('timeMark'); t.sleep(200)
  eq(t.clipboard(), '2.3\n', 'clipboard'); has(t.overlay_text(), '2.3 copied to clipboard', 'message')


@case('TP-ADV-08', 'P0')
def tp_adv_08(t):
  """Pause factor slider: label text for 0, 1.5, 4; it drives players.pauseFactor"""
  t.task('main.txt'); t.open_advanced()
  eq(t.value('pauseSlider'), '1.5', 'default'); eq(t.text('pauseLabel'), '1.5x of the cue length', 'default label')
  for v, label in (('0', '0 (no pause)'), ('4', '4x of the cue length'), ('0.8', '0.8x of the cue length')):
    t.page.locator(SEL['pauseSlider']).evaluate("(e, v) => { e.value = v; e.dispatchEvent(new Event('input')); }", v)
    eq(t.text('pauseLabel'), label, 'label for ' + v); eq(t.js('() => players.pauseFactor'), float(v), 'pauseFactor')


@case('TP-ADV-09', 'P1')
def tp_adv_09(t):
  """Fragments longer than the threshold play once; the "loop long fragments" switch makes them loop"""
  t.task('main.txt', '&pause=0.3'); t.open_advanced()
  eq(t.value('loopThreshold'), '20', 'default threshold'); ok(not t.js("() => elid('longLoopCheckbox').checked"), 'switch off')
  t.fill('loopThreshold', '0.5')
  t.js(TIMELINE_JS); _cue(t, 1); t.sleep(700); _wait_idle(t)
  ov = _overlays(_tl(t)); ok('Repeat what you heard' not in ov and 'Playing 2 of 2' not in ov, 'no loop: %r' % ov)
  t.page.click('label.switch:has(#longLoopCheckbox)'); ok(t.js("() => elid('longLoopCheckbox').checked"), 'switch on')
  t.js(TIMELINE_JS); _cue(t, 1); t.sleep(700); _wait_idle(t)
  has(_overlays(_tl(t)), 'Playing 2 of 2', 'loops with the switch on')


@case('TP-ADV-10', 'P2')
def tp_adv_10(t):
  """Minimum silence (ms) is passed to the pause extender in seconds (default 700 → 0.7)"""
  t.task('main.txt'); t.open_advanced()
  eq(t.value('minSilence'), '700', 'default')
  eq(t.js('() => tstore.pausesAV.audioExtender.options.minSilence'), 0.7, 'extender default')
  t.fill('minSilence', '500'); t.page.locator(SEL['minSilence']).dispatch_event('change')
  eq(t.js('() => tstore.pausesAV.audioExtender.options.minSilence'), 0.5, 'audio extender')
  eq(t.js('() => tstore.pausesAV.videoExtender.options.minSilence'), 0.5, 'video extender')


@case('TP-ADV-11', 'P1')
def tp_adv_11(t):
  """Post-recording actions: default "0.7U, 0.7O, U, O"; typing updates players.postRecActions"""
  t.task('main.txt'); t.open_advanced()
  eq(t.value('postRec'), '0.7U, 0.7O, U, O', 'default field'); eq(t.js('() => players.postRecActions'), ['0.7u', '0.7o', 'u', 'o'], 'actions')
  t.fill('postRec', 'U,O'); eq(t.js('() => players.postRecActions'), ['u', 'o'], 'after typing')


@case('TP-ADV-12', 'P1')
def tp_adv_12(t):
  """"Play muted fragment instead of pausing": sets the pause type to playmute and hides the pause box, the switch included (known quirk Q5)"""
  t.task('main.txt'); t.open_advanced()
  ok(t.shown('pauseBox'), 'pause box shown'); eq(t.js('() => players.pauseType'), 'pause', 'pause type')
  t.js("() => elid('mute-checkbox').closest('label').click()"); t.sleep(150)
  ok(t.js("() => elid('mute-checkbox').checked"), 'switch on')
  ok(not t.shown('pauseBox'), 'pause box hidden'); eq(t.js('() => players.pauseType'), 'playmute', 'pause type')
  ok(not t.shown("label.switch:has(#mute-checkbox)"), 'the switch itself is hidden too (inside #pause-box)')
  t.js("() => elid('mute-checkbox').closest('label').click()"); t.sleep(150)
  ok(t.shown('pauseBox'), 'shown again (via the DOM)'); eq(t.js('() => players.pauseType'), 'pause', 'pause type back')


@case('TP-ADV-13', 'P1')
def tp_adv_13(t):
  """Media URL field + 🔍 and the "a local file" link load media into the player"""
  t.task('main.txt'); t.open_advanced()
  t.fill('mediaUrl', '/__fx__/other.wav'); t.click('mediaUrlGo')
  t.wait("() => htmlPlayer.src.endsWith('/__fx__/other.wav')", 'media from URL')
  t.page.set_input_files(SEL['openMedia'], files=[{'name': 'tone.wav', 'mimeType': 'audio/wav', 'buffer': WAV}])
  t.wait("() => htmlPlayer.src.startsWith('blob:')", 'media from local file')


@case('TP-ADV-14', 'P1')
def tp_adv_14(t):
  """Replay speed factors field: typing sets the repeat count and the stored speedFactors"""
  t.task('main.txt'); t.open_advanced()
  t.fill('speedSet', '1, 0.8, 0.6')
  eq(t.value('repNum'), '3', 'rep-num follows the factors'); eq(t.ls('speedFactors'), '1, 0.8, 0.6', 'stored')
  t.fill('repNum', '4'); eq(t.value('speedSet'), '1, 0.7, 1, 0.7', 'factors follow rep-num')


# =============================================================================================
# STREAM: live radio and TV lists (smoke, network blocked)
# =============================================================================================
@case('TP-STREAM-01', 'P1')
def tp_stream_01(t):
  """live-radio.txt loads a station list; clicking a station sets the player to the stream and shows its name"""
  t.go('/task.html?t=/tasklist/live-radio.txt')
  eq(t.js('() => document.title'), 'Radio stations', 'document title')
  n = t.js("() => document.querySelectorAll('#transcriptText a.cue[url]').length"); ok(n >= 40, 'stations listed: %d' % n)
  first = t.js("() => { const a = document.querySelector('#transcriptText a.cue[url]'); return [a.innerText, a.getAttribute('url')]; }")
  t.js("() => document.querySelector('#transcriptText a.cue[url]').click()"); t.sleep(1500)
  t.errors.clear()  # the stream itself is blocked offline
  eq(t.player()['src'], first[1], 'player src'); ok(t.js('() => players.stream'), 'stream mode')
  eq(t.text('#player-title').strip(), first[0], 'player title')


@case('TP-STREAM-02', 'P1')
def tp_stream_02(t):
  """live-tv.txt loads a channel list of YouTube links with web pages"""
  t.go('/task.html?t=/tasklist/live-tv.txt')
  eq(t.js('() => document.title'), 'TV news channels', 'document title')
  links = t.js("() => [...document.querySelectorAll('#transcriptText a.cue[url]')].map(a => a.getAttribute('url'))")
  ok(len(links) >= 30, 'channels listed: %d' % len(links))
  ok(sum(1 for u in links if 'youtu' in u) >= 20, 'mostly YouTube channels')


# =============================================================================================
# WORD: click to hear, selection tooltip
# =============================================================================================
@case('TP-WORD-01', 'P0')
def tp_word_01(t):
  """Clicking a word speaks that word in the task language; no tooltip"""
  t.task('main.txt'); t.tts_clear()
  t.click_word('weather')
  eq([(x['text'], x['lang'][:2]) for x in t.tts()], [('weather', 'en')], 'TTS calls')
  ok(not t.tooltip_shown(), 'tooltip not shown on a click')


@case('TP-WORD-02', 'P1')
def tp_word_02(t):
  """Ctrl+click (⌘+click) on a word opens the line reader on that sentence and speaks the whole sentence"""
  t.task('main.txt'); t.tts_clear()
  t.click_word('weather', modifiers=[CLICK_MOD])
  t.sleep(300)
  texts = [x['text'] for x in t.tts()]
  ok(any('The weather is nice today.' in s for s in texts), 'sentence spoken: %r' % texts)
  ok(t.shown('overlayCtrls'), 'line reader shown')


@case('TP-WORD-03', 'P0')
def tp_word_03(t):
  """The <)) line button speaks its line"""
  t.task('main.txt'); t.tts_clear()
  t.click('ttsTaskBtn'); t.sleep(500)
  texts = [x['text'] for x in t.tts()]
  ok(texts and texts[0].strip() == 'The weather is nice today.', 'spoken: %r' % texts)


@case('TP-WORD-04', 'P0')
def tp_word_04(t):
  """Selecting text shows the tooltip above the selection, inside the task box, with 5 buttons"""
  t.task('main.txt')
  x0, y, x1 = t.select_text('weather')
  ok(t.tooltip_shown(), 'tooltip shown')
  r = t.js("""() => { const t = elid('chunk-tooltip-menu').getBoundingClientRect(), b = elid('transcriptText').getBoundingClientRect();
    return {top: t.top, bottom: t.bottom, left: t.left, right: t.right, bl: b.left, br: b.right}; }""")
  ok(r['bottom'] <= y + 2, 'tooltip above the selection')
  ok(r['left'] >= r['bl'] - 1 and r['right'] <= r['br'] + 1, 'tooltip inside the task box: %r' % r)
  eq(t.js("() => [...elid('chunk-tooltip-menu').querySelectorAll('button')].map(b => b.id)"),
     ['speak-btn', 'ask-ai-btn', 'search-btn', 'translate-btn', 'add-to-vocab-btn'], 'buttons')
  eq(t.tts(), [], 'selection alone does not speak')


@case('TP-WORD-05', 'P0')
def tp_word_05(t):
  """Tooltip 🔉 speaks the selected text"""
  t.task('main.txt'); t.select_text('nice today'); t.tts_clear()
  t.click('ttSpeak'); t.sleep(300)
  eq([x['text'] for x in t.tts()], ['nice today'], 'TTS calls')


@case('TP-WORD-06', 'P1')
def tp_word_06(t):
  """Tooltip ✦ Ask AI opens the text action URL (default: chatgpt.com/?q=<prompt with the text>)"""
  t.task('main.txt'); t.select_text('weather')
  url = t.popup(lambda: t.click('ttAskAi'))
  prompt = 'Briefly explain "weather", write popular collocations and 4 sentence examples. If needed, add transcription and translation.'
  eq(url, 'https://chatgpt.com/?q=' + quote(prompt, safe="~()*!.'-_"), 'URL')


@case('TP-WORD-07', 'P1')
def tp_word_07(t):
  """Tooltip 🔎 opens a Google search for "definition <text>" """
  t.task('main.txt'); t.select_text('weather')
  eq(t.popup(lambda: t.click('ttSearch')), 'https://www.google.com/search?q=definition+weather', 'URL')


@case('TP-WORD-08', 'P1')
def tp_word_08(t):
  """Tooltip 文A click opens Google Translate (auto → en) for the text"""
  t.task('main.txt'); t.select_text('nice today')
  eq(t.popup(lambda: t.click('ttTranslate')), 'https://translate.google.com/?sl=auto&tl=en&text=nice%20today&op=translate', 'URL')


@case('TP-WORD-09', 'P0')
def tp_word_09(t):
  """Escape and a click outside hide the tooltip"""
  t.task('main.txt'); t.select_text('weather'); t.sleep(700)
  t.press('Escape'); t.sleep(200); ok(not t.tooltip_shown(), 'hidden by Escape')
  t.select_text('weather'); t.sleep(900)
  t.page.mouse.click(1250, 880); t.sleep(300); ok(not t.tooltip_shown(), 'hidden by an outside click')


@case('TP-WORD-10', 'P1')
def tp_word_10(t):
  """No tooltip for a selection outside the task text (header, settings)"""
  t.task('main.txt')
  t.select_text('Fixture header', root='#task-header')
  ok(not t.tooltip_shown(), 'no tooltip for the header')


@case('TP-WORD-11', 'P1')
def tp_word_11(t):
  """With "TTS on selection/click" off, clicking a word does not speak"""
  t.task('main.txt'); t.open_settings()
  t.js("() => elid('tts-click-switch').parentElement.click()"); t.sleep(200)
  t.tts_clear(); t.click_word('weather')
  eq(t.tts(), [], 'no TTS')


@case('TP-WORD-12', 'P2')
def tp_word_12(t):
  """Clicking a word inside a :section: de task speaks it with the German voice"""
  t.task('sections.txt'); t.tts_clear()
  t.click_word('Morgen')
  eq([(x['text'], x['lang'][:2]) for x in t.tts()], [('Morgen', 'de')], 'TTS calls')


# =============================================================================================
# TRANS: translation
# =============================================================================================
def _hover_translate(t, word):
  t.select_text(word)
  t.page.hover(SEL['ttTranslate'])
  t.wait("() => elid('tr-result') && elid('tr-spinner') && elid('tr-spinner').hidden", 'translation shown', 4000)


@case('TP-TRANS-01', 'P0')
def tp_trans_01(t):
  """Hovering 文A shows the MyMemory translation, the target language select and Google/Bing/DeepL links"""
  t.task('main.txt')
  _hover_translate(t, 'today')
  eq(t.text('#tr-result').strip(), 'FX-TRANSLATION', 'best-quality match shown')
  eq(t.js("() => [...document.querySelectorAll('#tr-links a')].map(a => a.href)"), [
    'https://translate.google.com/?sl=auto&tl=es&text=today&op=translate', 'https://bing.com/translator?to=es&text=today',
    'https://deepl.com/translator#en/es/today'], 'links')
  has(t.external, 'https://api.mymemory.translated.net/get?q=today&mt=1&langpair=en|es', 'MyMemory request')
  eq(t.js("() => document.querySelector('.tooltip-link select').value"), 'es', 'target select (default es)')


@case('TP-TRANS-02', 'P1')
def tp_trans_02(t):
  """Changing the language in the translate tip re-translates, updates the links and stores translLangCode"""
  t.task('main.txt')
  _hover_translate(t, 'today')
  t.page.select_option('.tooltip-link select', 'de'); t.sleep(800)
  has(t.external, 'https://api.mymemory.translated.net/get?q=today&mt=1&langpair=en|de', 'new request')
  eq(t.ls('translLangCode'), 'de', 'stored'); eq(t.value('tlangSelect'), 'de', 'settings select follows')
  ok(t.js("() => document.querySelector('#tr-links a').href.includes('tl=de')"), 'links use de')
  t.page.select_option('.tooltip-link select', 'en'); t.sleep(600)
  has(t.text('#tr-result'), 'Same source and target language!', 'same language message')


@case('TP-TRANS-03', 'P1')
def tp_trans_03(t):
  """Translation source order: a meaning from the task :vocab: wins over MyMemory; same language says so"""
  t.task('vocab.txt')
  _hover_translate(t, 'weather')
  eq(t.text('#tr-result').strip(), 'pogoda', 'vocab meaning'); ok(not any('mymemory' in u for u in t.external), 'no MyMemory request')


@case('TP-TRANS-04', 'P1')
def tp_trans_04(t):
  """Translate to (settings): default es for an English task, stored on change; it cannot equal the speech language"""
  t.task('main.txt'); t.open_settings()
  eq(t.value('tlangSelect'), 'es', 'default'); eq(t.ls('translLangCode'), 'es', 'stored default')
  t.page.select_option(SEL['tlangSelect'], 'pl'); eq(t.ls('translLangCode'), 'pl', 'stored after change')
  t.task('main.txt', '&tlang=en'); eq(t.value('tlangSelect'), 'es', 'tlang equal to the task language falls back to es')


@case('TP-TRANS-05', 'P1')
def tp_trans_05(t):
  """:section: task: original/translation selects and ⇄ switch the shown section; the target is stored as sectionTLang"""
  t.task('sections.txt')
  ok(t.text('transcript').strip().endswith('Guten Morgen. Wie geht es dir?'), 'first section (de) shown')
  eq(t.value('#orig-lang-ctrl'), 'de', 'original'); eq(t.value('#target-lang-ctrl'), 'en', 'translation: the other section')
  eq(t.js("() => [...elid('target-lang-ctrl').options].map(o => o.value + (o.hidden ? '(hidden)' : ''))"), ['off', 'de(hidden)', 'en'], 'target options')
  t.page.select_option('#target-lang-ctrl', 'en'); t.sleep(600); eq(t.ls('sectionTLang'), 'en', 'stored')
  t.click('#transl-swap-btn'); t.sleep(800)
  ok(t.text('transcript').strip().endswith('Good morning. How are you?'), 'en shown after swap')
  eq(t.value('#orig-lang-ctrl'), 'en', 'original after swap'); eq(t.value('#target-lang-ctrl'), 'de', 'target after swap')
  eq(t.value('langSelect'), 'en', 'speech language follows')
  t.page.select_option('#orig-lang-ctrl', 'de'); t.sleep(800)
  ok(t.text('transcript').strip().endswith('Guten Morgen. Wie geht es dir?'), 'de shown again')
  t.page.select_option('#target-lang-ctrl', 'off'); t.sleep(400); eq(t.ls('sectionTLang'), '', 'off stored as empty')


@case('TP-TRANS-06', 'P1')
def tp_trans_06(t):
  """?section=1 opens the second section"""
  t.task('sections.txt', '&section=1')
  ok(t.text('transcript').strip().endswith('Good morning. How are you?'), 'second section'); eq(t.value('langSelect'), 'en', 'language')


@case('TP-TRANS-07', 'P2')
def tp_trans_07(t):
  """The line reader's 文A button throws "Cannot read properties of null (reading 'appendChild')" and shows nothing (known quirk Q6)"""
  t.task('plain.txt')
  t.click('readLines'); t.sleep(600)
  t.page.hover(SEL['overlayTranslate']); t.click('overlayTranslate'); t.sleep(800)
  errs = [e for e in t.errors if "reading 'appendChild'" in e]
  ok(errs, 'the known page error: %r' % t.errors)
  t.errors[:] = [e for e in t.errors if e not in errs]
  ok(not any('mymemory' in u for u in t.external), 'no translation request')


# =============================================================================================
# VOCAB: vocabulary
# =============================================================================================
@case('TP-VOCAB-01', 'P1')
def tp_vocab_01(t):
  """A :vocab: section marks its entries in the text and is not shown as text; vocab settings appear in top settings"""
  t.task('vocab.txt')
  eq(t.js('() => gstore.vocabArr'), ['weather = pogoda', 'park'], 'entries')
  marks = t.js("() => [...document.querySelectorAll('#transcriptText mark')].map(m => m.innerText)")
  has(marks, 'weather', 'marked'); has(marks, 'park', 'marked')
  ok(':vocab:' not in t.text('transcript'), 'no :vocab: text')
  t.js('() => showTopSettings()'); t.sleep(900)
  ok(t.shown('#vocab-settings-box'), 'vocab settings shown'); eq(t.value('#vocab-mode'), '1', 'default mode 1')
  has(t.text('#vocab-settings-box'), 'hover meanings', 'mode name')


@case('TP-VOCAB-02', 'P1')
def tp_vocab_02(t):
  """Ctrl+. cycles the vocab mode (hover meanings → show meanings → hover originals …)"""
  t.task('vocab.txt')
  names = []
  for _ in range(7):
    t.press('Control+Period'); t.sleep(250)
    names.append(t.js('() => gstore.vocab.modes[gstore.vocabMode]'))
  eq(names, ['show meanings', 'hover originals', 'hide originals', 'plain hover', 'off', 'highlight', 'hover meanings'], 'mode cycle')


@case('TP-VOCAB-03', 'P1')
def tp_vocab_03(t):
  """Tooltip 📖 opens "Look up <text>" with references and a meaning field; Enter adds "<text> = <meaning>" with an example"""
  t.task('vocab.txt')
  t.select_text('walk'); t.click('ttVocab')
  t.wait("() => elid('vocab-meaning-input') && elid('vocab-meaning-input').offsetParent", 'look-up page', 4000)
  ok(t.text('infopageContent').startswith('Look up walk'), 'title')
  for s in ('Dictionaries', 'Thesauri', 'Collocations', 'Translate with Google, Bing, Deepl'):
    has(t.text('infopageContent'), s, 'look-up page')
  t.page.fill('#vocab-meaning-input', 'spacerowac'); t.press('Enter'); t.sleep(800)
  eq(t.js('() => gstore.vocabArr'), ['weather = pogoda', 'park', 'walk = spacerowac', ' We *walk* in the park.'], 'entries')
  ok(t.js("() => gstore.taskParts.sourceText.endsWith(':vocab:\\nweather = pogoda\\npark\\nwalk = spacerowac\\n We *walk* in the park.\\n')"), 'task source')
  ok(not t.shown('infopage'), 'look-up page closed')
  has(t.js("() => [...document.querySelectorAll('#transcriptText mark')].map(m => m.innerText)"), 'walk', 'new entry marked')


@case('TP-VOCAB-04', 'P2')
def tp_vocab_04(t):
  """Added vocabulary is part of the task only: it is lost on reload (save it with Download or Share)"""
  t.task('vocab.txt')
  t.select_text('walk'); t.click('ttVocab')
  t.wait("() => elid('vocab-meaning-input') && elid('vocab-meaning-input').offsetParent", 'look-up page', 4000)
  t.page.fill('#vocab-meaning-input', 'x'); t.press('Enter'); t.sleep(600)
  t.reload()
  eq(t.js('() => gstore.vocabArr'), ['weather = pogoda', 'park'], 'entries after reload')


# =============================================================================================
# CLOZE: gaps and dropdowns (FX-MAIN: gap 0 "run => r__", gap 1 "blue/azure", gap 2 "Anna", dropdown is|**are|am)
# =============================================================================================
GAP_JS = "i => { const e = document.querySelectorAll('#transcriptText input.cloze')[i]; return [e.value, [...e.classList].filter(c => c !== 'cloze').join(' ')]; }"
DD_JS = "() => { const e = document.querySelector('#transcriptText select.dropdown'); return [e.value, [...e.classList].filter(c => !['dropdown', 'padding-03em'].includes(c)).join(' ')]; }"


def _gap(t, i):
  return t.js(GAP_JS, i)


def _type_gap(t, i, v, key='Enter'):
  loc = 'input.cloze >> nth=%d' % i
  t.page.click(loc); t.page.fill(loc, v); t.press(key); t.sleep(100)
  return _gap(t, i)


@case('TP-CLOZE-01', 'P0')
def tp_cloze_01(t):
  """A gap with a hint shows the hint; focusing strips the underscores and keeps the hint letters"""
  t.task('main.txt')
  eq(_gap(t, 0), ['r__', ''], 'initial'); eq(_gap(t, 1), ['', ''], 'no-hint gap empty')
  t.page.click('input.cloze >> nth=0'); eq(_gap(t, 0), ['r', ''], 'on focus')
  t.press('Tab'); eq(_gap(t, 0), ['r__', ''], 'blur without a change restores the hint, no colour')


@case('TP-CLOZE-02', 'P0')
def tp_cloze_02(t):
  """Checking rules: case and surrounding spaces ignored, punctuation not; a phrase containing the answer counts"""
  t.task('main.txt')
  for v, exp in (('run', ['run', 'green']), ('Run', ['run', 'green']), (' run ', ['run', 'green']), ('they run', ['run', 'green']),
                 ('RUN.', ['RUN.', 'red']), ('run!', ['run!', 'red']), ('rn', ['rn', 'red'])):
    eq(_type_gap(t, 0, v), exp, 'gap after %r' % v)


@case('TP-CLOZE-03', 'P0')
def tp_cloze_03(t):
  """Alternatives a/b: each one is accepted; Enter and Tab (blur) both check"""
  t.task('main.txt')
  eq(_type_gap(t, 1, 'azure', 'Tab'), ['azure', 'green'], 'azure')
  eq(_type_gap(t, 1, 'Blue', 'Enter'), ['blue', 'green'], 'Blue')
  eq(_type_gap(t, 1, 'green', 'Tab'), ['green', 'red'], 'wrong')
  eq(_type_gap(t, 2, '', 'Tab'), ['', ''], 'empty gap: no colour')


@case('TP-CLOZE-04', 'P1')
def tp_cloze_04(t):
  """Re-focusing a checked gap removes its colour; blurring re-checks it"""
  t.task('main.txt')
  _type_gap(t, 0, 'run')
  t.page.click('input.cloze >> nth=0'); eq(_gap(t, 0), ['run', ''], 'colour removed on focus')
  t.press('Tab'); eq(_gap(t, 0), ['run', 'green'], 'checked again on blur')


@case('TP-CLOZE-05', 'P0')
def tp_cloze_05(t):
  """Dropdown: options without the ** marker; wrong → red, right → green; opening it again clears the choice"""
  t.task('main.txt')
  eq(t.js("() => [...document.querySelector('#transcriptText select.dropdown').options].map(o => o.text)"), ['', 'is', 'are', 'am'], 'options')
  t.page.select_option(SEL['dropdown'], 'is'); eq(t.js(DD_JS), ['is', 'no-border red'], 'wrong')
  t.page.dispatch_event(SEL['dropdown'], 'mousedown'); eq(t.js(DD_JS), ['', 'no-border'], 'cleared on mousedown')
  t.page.select_option(SEL['dropdown'], '**are'); eq(t.js(DD_JS), ['**are', 'no-border green'], 'right')


@case('TP-CLOZE-06', 'P0')
def tp_cloze_06(t):
  """Toggle gaps (desktop): shows all answers with the hover-to-see style and a message; off restores the learner's input"""
  t.task('main.txt')
  _type_gap(t, 1, 'grey', 'Tab')
  t.click('gapsToggle'); t.sleep(500)
  eq([_gap(t, i) for i in range(3)], [['run', 'view-cloze-answers'], ['blue/azure', 'view-cloze-answers'], ['Anna', 'view-cloze-answers']], 'answers')
  eq(t.js(DD_JS), ['**are', 'view-cloze-answers'], 'dropdown answer')
  has(t.overlay_text(), 'Hover the mouse to see the answer', 'message')
  t.click('gapsToggle'); t.sleep(500)
  eq([_gap(t, i) for i in range(3)], [['r__', ''], ['grey', 'red'], ['', '']], 'input restored, hints back')
  eq(t.js(DD_JS), ['', ''], 'dropdown back to empty')


@case('TP-CLOZE-07', 'P1', mobile=True)
def tp_cloze_07(t):
  """Toggle gaps (touch screen): answers are shown in green; off restores the input"""
  t.task('main.txt')
  t.page.tap('input.cloze >> nth=1'); t.page.fill('input.cloze >> nth=1', 'grey'); t.press('Tab'); t.sleep(200)
  t.page.tap(SEL['gapsToggle']); t.sleep(500)
  eq([_gap(t, i) for i in range(3)], [['run', 'green'], ['blue/azure', 'green'], ['Anna', 'green']], 'answers')
  t.page.tap(SEL['gapsToggle']); t.sleep(500)
  eq([_gap(t, i) for i in range(3)], [['r__', ''], ['grey', 'red'], ['', '']], 'restored')


@case('TP-CLOZE-08', 'P1')
def tp_cloze_08(t):
  """text-cloze mode: gaps start as plain words; Toggle gaps turns them into empty inputs (hint as placeholder) and back"""
  t.task('textcloze.txt')
  eq(t.js("() => [...document.querySelectorAll('#transcriptText span[data-cloze]')].map(s => s.textContent)"), ['apple', 'pear'], 'words shown')
  eq(t.js("() => document.querySelectorAll('#transcriptText input.cloze').length"), 0, 'no inputs yet')
  t.click('gapsToggle'); t.sleep(400)
  eq(t.js("() => [...document.querySelectorAll('#transcriptText input.cloze')].map(i => [i.value, i.placeholder])"), [['', ''], ['', 'p__']], 'inputs')
  eq(_type_gap(t, 0, 'apple', 'Tab'), ['apple', 'green'], 'checked like a gap')
  t.click('gapsToggle'); t.sleep(400)
  eq(t.js("() => [...document.querySelectorAll('#transcriptText span[data-cloze]')].map(s => s.textContent)"), ['apple', 'pear'], 'words back')


# =============================================================================================
# SET: settings (left panel and top settings)
# =============================================================================================
@case('TP-SET-01', 'P0')
def tp_set_01(t):
  """Left Settings tag opens the panel and stores showSettings=1; the header row closes it and stores showSettings=0"""
  t.task('main.txt')
  ok(t.shown('settingsTag') and not t.shown('settingsPanel'), 'closed by default')
  t.click('settingsTag'); t.sleep(200)
  ok(t.shown('settingsPanel') and not t.shown('settingsTag'), 'open'); eq(t.ls('showSettings'), '1', 'stored')
  t.click('settingsHideTag'); t.sleep(200)
  ok(not t.shown('settingsPanel') and t.shown('settingsTag'), 'closed by the tag'); eq(t.ls('showSettings'), '0', 'closed stored')
  t.click('settingsTag'); t.sleep(200); t.click('settingsHideTag'); t.sleep(200)
  ok(not t.shown('settingsPanel') and not t.shown('settingsClose'), 'closed again, no ×'); eq(t.ls('showSettings'), '0', 'closed stored')


@case('TP-SET-02', 'P0')
def tp_set_02(t):
  """The settings panel lists its controls in order"""
  t.task('main.txt'); t.open_settings()
  txt = t.text('#basic-controls')
  pos = [txt.find(s) for s in ('Speech recording allowed', 'Master speed rate', 'Speech Language:', 'Voice:',
                               'TTS on selection/click', 'Dictionary audio on click', 'Translate to', 'Text action')]
  ok(all(p >= 0 for p in pos) and pos == sorted(pos), 'labels in order: %r' % pos)
  ok(t.shown('advancedTitle'), '"Advanced settings" shown')


@case('TP-SET-03', 'P0')
def tp_set_03(t):
  """Master speed slider sets the player rate, its label and masterPBR"""
  t.task('main.txt'); t.open_settings()
  eq(t.value('masterSpeed'), '1', 'default')
  t.page.locator(SEL['masterSpeed']).evaluate("e => { e.value = '0.75'; e.dispatchEvent(new Event('input')); }")
  eq(t.player()['rate'], 0.75, 'player rate'); eq(t.ls('masterPBR'), '0.75', 'stored'); eq(t.text('#current-pbr').strip(), '0.75', 'label')


@case('TP-SET-04', 'P1')
def tp_set_04(t):
  """Speech language select lists the voice languages; choosing one picks its voice and stores langCode"""
  t.task('main.txt'); t.open_settings()
  eq(t.js("() => [...elid('language-select').options].map(o => o.value)"), ['cs', 'de', 'en', 'es', 'fr', 'it', 'pl', 'ru', 'zh'], 'languages (stub voices)')
  eq(t.js("() => [...elid('voice-select').options].map(o => o.text)"), ['GB (1)', 'US (2)'], 'English voices')
  t.page.select_option(SEL['langSelect'], 'de'); t.sleep(300)
  eq(t.js('() => tts.spVoice.name'), 'Fake de-DE', 'voice'); eq(t.ls('langCode'), 'de', 'stored')
  eq(t.js("() => [...elid('voice-select').options].map(o => o.text)"), ['DE'], 'German voices')


@case('TP-SET-05', 'P1')
def tp_set_05(t):
  """Voice select picks a voice (stored in pickedVoices); the 🔉 test speaks a sample at the master rate"""
  t.task('main.txt'); t.open_settings()
  t.page.select_option(SEL['voiceSelect'], 'Fake en-US'); t.sleep(300)
  eq(t.js('() => tts.spVoice.name'), 'Fake en-US', 'voice'); eq(t.ls('pickedVoices'), '{"en":"Fake en-US"}', 'stored')
  t.tts_clear(); t.click('voiceTest'); t.sleep(300)
  eq(t.tts(), [{'text': 'Hi, this voice is Fake en-US. To change the speech rate, use the master speed control.',
                'lang': 'en-US', 'rate': 1, 'voice': 'Fake en-US'}], 'sample')


@case('TP-SET-06', 'P1')
def tp_set_06(t):
  """Dictionary audio on click: on → a clicked English word plays Oxford dictionary audio instead of TTS"""
  t.task('main.txt'); t.open_settings()
  eq(t.ls('useDictionaryAudio'), '0', 'off by default')
  t.js("() => elid('use-dic-switch').parentElement.click()"); t.sleep(200)
  eq(t.ls('useDictionaryAudio'), '1', 'stored'); has(t.classes('dicSwitch'), 'switch-on', 'switch')
  t.tts_clear(); t.click_word('weather'); t.sleep(600)
  has(t.external, 'https://audio.oxforddictionaries.com/en/mp3/weather_gb_1.mp3', 'dictionary audio requested')
  eq(t.tts(), [], 'no TTS')


@case('TP-SET-07', 'P1')
def tp_set_07(t):
  """TTS on selection/click off: stores TTSOnClick=0 and also turns dictionary audio off"""
  t.task('main.txt'); t.open_settings()
  eq(t.ls('TTSOnClick'), '1', 'on by default')
  t.js("() => elid('use-dic-switch').parentElement.click()"); t.sleep(150)
  t.js("() => elid('tts-click-switch').parentElement.click()"); t.sleep(150)
  eq(t.ls('TTSOnClick'), '0', 'stored'); eq(t.ls('useDictionaryAudio'), '0', 'dictionary audio off too')
  ok('switch-on' not in t.classes('dicSwitch') and 'switch-on' not in t.classes('ttsClickSwitch'), 'both switches off')


@case('TP-SET-08', 'P1')
def tp_set_08(t):
  """Speech recording switch: on → recording allowed, pause type becomes pause+record"""
  t.task('main.txt'); t.open_settings()
  ok('switch-on' not in t.classes('recSwitch'), 'off by default')
  t.js("() => elid('rec-switch').parentElement.click()"); t.sleep(1200)
  has(t.classes('recSwitch'), 'switch-on', 'on'); eq(t.js('() => players.pauseType'), 'pause+record', 'pause type')


@case('TP-SET-09', 'P1')
def tp_set_09(t):
  """Text action: Prompt and URL edits are stored on blur and used by ✦ Ask AI"""
  t.task('main.txt'); t.open_settings()
  t.click('#text-action-box .chevron-btn'); t.sleep(200)
  ok(t.shown('#ai-prompt-div') and t.shown('#ai-url-div'), 'fields shown')
  eq(t.text('#ai-url-div').strip(), 'https://chatgpt.com/?q={{prompt}}', 'default URL')
  t.page.click('#ai-prompt-div'); t.js("() => { elid('ai-prompt-div').textContent = 'Define {{text}}'; }")
  t.page.click('#ai-url-div'); t.js("() => { elid('ai-url-div').textContent = 'https://example.com/?q={{prompt}}'; }")
  t.js('() => document.activeElement.blur()')
  eq(t.ls('textActionPrompt'), 'Define {{text}}', 'stored prompt'); eq(t.ls('textActionUrl'), 'https://example.com/?q={{prompt}}', 'stored URL')
  t.select_text('weather')
  eq(t.popup(lambda: t.click('ttAskAi')), 'https://example.com/?q=Define%20weather', 'Ask AI URL')


@case('TP-SET-10', 'P0')
def tp_set_10(t):
  """Top settings: ⋮ → Settings and Ctrl+, open them (label "Settings"); ×, Escape and an outside click close them"""
  t.task('main.txt')
  t.click('topMenuBtn'); t.click('topMenuSettings'); t.sleep(900)
  ok(t.shown('topControls'), 'opened from the menu'); eq(t.text('#top-controls-label').strip(), 'Settings', 'label')
  ok(t.shown('#font-size-box'), 'font size shown')
  t.click('topControlsClose'); t.sleep(200); ok(not t.shown('topControls'), 'closed by ×')
  t.press('Control+Comma'); t.sleep(900); ok(t.shown('topControls'), 'opened by Ctrl+,')
  t.press('Escape'); t.sleep(200); ok(not t.shown('topControls'), 'closed by Escape')
  t.press('Control+Comma'); t.sleep(900)
  t.page.mouse.click(1250, 880); t.sleep(200); ok(not t.shown('topControls'), 'closed by an outside click')


@case('TP-SET-11', 'P1')
def tp_set_11(t):
  """Top settings for a task without media also hold the player and speech controls"""
  t.task('plain.txt')
  t.press('Control+Comma'); t.sleep(900)
  for i in ('rec-switch', 'setpbr', 'speed-set', 'language-select', 'voice-select', 'tts-click-switch', 'use-dic-switch',
            'tr-language-select', 'input-fsize-set'):
    ok(t.js("i => !!elid('top-settings').querySelector('#' + i)", i), '#%s in top settings' % i)


@case('TP-SET-12', 'P1')
def tp_set_12(t):
  """Font size slider (top settings) sets the task font size in pt and stores fontSize"""
  t.task('main.txt')
  t.press('Control+Comma'); t.sleep(900)
  eq(t.value('#input-fsize-set'), '16', 'default')
  t.page.locator('#input-fsize-set').evaluate("e => { e.value = '20'; e.dispatchEvent(new Event('input')); }")
  eq(t.js("() => elid('transcriptText').style.fontSize"), '20pt', 'task font size'); eq(t.ls('fontSize'), '20', 'stored')
  eq(t.text('#show-fsize-set').strip(), '20', 'label')


@case('TP-SET-13', 'P1')
def tp_set_13(t):
  """Column divider: dragging resizes the player within its limits and stores splitWidth"""
  t.task('main.txt')
  eq(t.js('() => players.videoWidth'), 400, 'default width')
  ok(t.shown('colSplitter'), 'divider shown')

  def drag(to_x=None, by=0):
    b = t.page.locator(t.sel('colSplitter')).bounding_box()
    x = b['x'] + b['width'] / 2
    t.page.mouse.move(x, 300); t.page.mouse.down()
    t.page.mouse.move(x + by if to_x is None else to_x, 300, steps=5)
    t.page.mouse.up(); t.sleep(150)

  drag(by=200)
  eq(t.js('() => players.videoWidth'), 600, 'dragged 200 px right'); eq(t.ls('splitWidth'), '600', 'stored')
  drag(to_x=1)
  eq(t.js('() => players.videoWidth'), 240, 'narrowest player')
  drag(to_x=t.js('() => innerWidth - 2'))  # main.txt is audio: it stops at the limit and does not wrap
  eq(t.js("() => elid('rightColumn').offsetWidth"), 360, 'narrowest task column')
  ok(not t.js("() => elid('page-row').classList.contains('video-full')"), 'audio does not wrap')
  width = t.js('() => players.videoWidth')
  drag(by=0)
  eq(t.js('() => players.videoWidth'), width, 'a click changes nothing')
  size = t.page.viewport_size
  t.page.set_viewport_size({'width': 700, 'height': size['height']}); t.sleep(200)
  ok(not t.shown('colSplitter'), 'no divider at 700px')
  t.page.set_viewport_size(size)
  t.task('plain.txt')
  ok(not t.shown('colSplitter'), 'no divider without a player')


# =============================================================================================
# TTS: line reader (FX-PLAIN sentences: 0 "Plain task", 1 "Good morning, how are you?", 2 "I am fine, thank you.")
# =============================================================================================
def _said(t):
  return [(x['text'], x['rate']) for x in t.tts()]


def _reader(t, mode=None):
  t.task('plain.txt')
  t.click('readLines'); t.sleep(500)
  if mode:
    t.page.select_option(SEL['overlayMode'], mode)
  t.tts_clear()


@case('TP-TTS-01', 'P0')
def tp_tts_01(t):
  """"Read lines" opens the line reader on the first line, speaks it and marks it; ◀ disabled, ▶ enabled"""
  t.task('plain.txt'); t.tts_clear()
  t.click('readLines'); t.sleep(500)
  ok(t.shown('overlayCtrls'), 'reader shown'); eq(t.value('overlayMode'), 'sentence', 'mode "Play a line"')
  eq(_said(t), [('Plain task', 1)], 'spoken')
  eq(t.js("() => [elid('play-prev-sentence').disabled, elid('play-next-sentence').disabled]"), [True, False], 'prev/next disabled state')
  eq(t.js("() => [...document.querySelectorAll('#transcriptText .marked')].map(e => e.innerText)"), ['Plain task'], 'marked line')


@case('TP-TTS-02', 'P0')
def tp_tts_02(t):
  """▶ next, ◀ previous, Shift+→ / Shift+← move between lines; replaying the same line uses the next speed factor"""
  _reader(t)
  t.click('overlayNext'); t.sleep(400); eq(_said(t), [('Good morning, how are you?', 1)], 'next')
  eq(t.js("() => document.querySelector('#transcriptText .marked').innerText"), 'Good morning, how are you?', 'marked')
  t.tts_clear(); t.click('overlayPlay'); t.sleep(400); eq(_said(t), [('Good morning, how are you?', 0.7)], 'replay at 0.7')
  t.tts_clear(); t.press('Shift+ArrowRight'); t.sleep(400); eq(_said(t), [('I am fine, thank you.', 1)], 'Shift+→')
  eq(t.js("() => elid('play-next-sentence').disabled"), True, '▶ disabled on the last line')
  t.tts_clear(); t.press('Shift+ArrowLeft'); t.sleep(400); eq(_said(t), [('Good morning, how are you?', 1)], 'Shift+←')
  t.tts_clear(); t.click('overlayPrev'); t.sleep(400); eq(_said(t), [('Plain task', 1)], 'prev')


@case('TP-TTS-03', 'P1')
def tp_tts_03(t):
  """Play/pause: pausing cancels speech and shows ▶; the button then replays"""
  _reader(t)
  t.js('() => { window.__ttsDur = 3000; }')
  t.click('overlayNext'); t.sleep(300)
  ok(t.shown('#tts-pause-btn'), 'pause icon while speaking')
  t.click('overlayPlay'); t.sleep(300)
  ok(t.shown('#tts-play-btn') and not t.shown('#tts-pause-btn'), 'play icon after pause')
  eq(t.js('() => speechSynthesis.speaking'), False, 'speech cancelled')


@case('TP-TTS-04', 'P0')
def tp_tts_04(t):
  """Mode "Play all text": plays every following line once at rate 1"""
  _reader(t, 'ALL')
  t.click('overlayNext'); t.sleep(2500)
  eq(_said(t), [('Good morning, how are you?', 1), ('I am fine, thank you.', 1)], 'spoken')


@case('TP-TTS-05', 'P1')
def tp_tts_05(t):
  """Mode "Play all (reps)": each line at every speed factor (1, 0.7), then the next line"""
  _reader(t, 'ALL_WITH_REPS')
  t.click('overlayNext'); t.sleep(6000)
  eq(_said(t), [('Good morning, how are you?', 1), ('Good morning, how are you?', 0.7),
                ('I am fine, thank you.', 1), ('I am fine, thank you.', 0.7)], 'spoken')


@case('TP-TTS-06', 'P0', stt=True)
def tp_tts_06(t):
  """Mode "Shadow a line": after the line, "Speak here..." and the mic; a matching answer shows the line, an emoji, and replays it"""
  _reader(t, 'SHADOW_LINE')
  t.click('overlayNext'); t.sleep(700)
  eq(t.text('dictation').strip(), 'Speak here...', 'prompt'); ok(t.shown('dictationBox'), 'dictation box')
  eq(t.js('() => [recognition.isOn, tstore.STT.source]'), [True, 'TTS_LINES'], 'STT on for the reader')
  t.js("() => window.__sttSay('good morning how are you')"); t.sleep(1000)
  eq(t.js("() => elid('dictationDiv').firstChild.textContent"), 'Good morning, how are you?', 'line shown')
  ok(t.js("() => elid('stt-feedback')?.textContent.trim().length > 0"), 'feedback emoji shown')
  eq(_said(t), [('Good morning, how are you?', 1), ('Good morning, how are you?', 0.7)], 'line replayed after the match')
  eq(t.js('() => tstore.ttsOverlay.currentNum'), 1, 'stays on the line')


@case('TP-TTS-07', 'P1', stt=True)
def tp_tts_07(t):
  """Shadowing: a wrong answer keeps the recognised words with ___ for the missing ones and does not replay"""
  _reader(t, 'SHADOW_LINE')
  t.click('overlayNext'); t.sleep(700); t.tts_clear()
  t.js("() => window.__sttSay('good morning')"); t.sleep(800)
  has(t.text('dictation'), 'Good morning', 'matched words kept')
  ok('how are you' not in t.text('dictation').lower(), 'missing words not filled in: %r' % t.text('dictation'))
  eq(t.tts(), [], 'no replay')


@case('TP-TTS-08', 'P1', stt=True)
def tp_tts_08(t):
  """Mode "Shadow all text": after a match the reader goes on to the next line"""
  _reader(t, 'SHADOW_ALL')
  t.js('() => tstore.ttsOverlay.init(0)'); t.sleep(700)
  t.js("() => window.__sttSay('plain task')"); t.sleep(3500)
  eq(_said(t)[-1], ('Good morning, how are you?', 1), 'next line spoken')
  eq(t.js('() => tstore.ttsOverlay.currentNum'), 1, 'moved on')


@case('TP-TTS-09', 'P1', stt=True)
def tp_tts_09(t):
  """Mode "Shadow & hide": the line is hidden (view-cloze-answers) and "Listen..." is shown while it plays"""
  _reader(t, 'SHADOW_AND_HIDE')
  t.js('() => { window.__ttsDur = 2500; }')
  t.click('overlayNext'); t.sleep(800)
  eq(t.text('dictation').strip(), 'Listen...', 'prompt while playing')
  hidden = t.js("() => [...document.querySelectorAll('#transcriptText .view-cloze-answers')].map(e => e.innerText)")
  has(hidden, 'Good morning, how are you?', 'current line hidden')
  t.click('overlayNext'); t.sleep(800)
  eq(t.js("() => [...document.querySelectorAll('#transcriptText .view-cloze-answers')].map(e => e.innerText)"),
     ['I am fine, thank you.'], 'only the current line hidden')


@case('TP-TTS-10', 'P1', stt=False)
def tp_tts_10(t):
  """Without speech recognition the three shadow modes are hidden in the mode list"""
  t.task('plain.txt'); t.click('readLines'); t.sleep(400)
  eq(t.js("() => [...elid('ttsPlayMode').options].filter(o => !o.hidden).map(o => o.value)"),
     ['sentence', 'ALL', 'ALL_WITH_REPS'], 'visible modes')


@case('TP-TTS-11', 'P0')
def tp_tts_11(t):
  """× closes the reader, cancels speech and unmarks the line; Escape does the same"""
  _reader(t)
  t.click('overlayClose'); t.sleep(300)
  ok(not t.shown('overlayCtrls'), 'closed'); eq(t.js("() => document.querySelectorAll('#transcriptText .marked').length"), 0, 'unmarked')
  t.click('readLines'); t.sleep(400); t.press('Escape'); t.sleep(300)
  ok(not t.shown('overlayCtrls'), 'closed by Escape')


@case('TP-TTS-12', 'P1')
def tp_tts_12(t):
  """While the reader is open, a plain click on a line moves the reader there and speaks the line"""
  _reader(t)
  t.click_word('fine'); t.sleep(400)
  eq(_said(t), [('I am fine, thank you.', 1)], 'line spoken'); eq(t.js('() => tstore.ttsOverlay.currentNum'), 2, 'reader moved')


@case('TP-TTS-13', 'P2')
def tp_tts_13(t):
  """A language without voices: the reader says "<LANG> language is not supported" """
  t.go('/task.html?txt=ja/Konnichiwa'); t.click('readLines'); t.sleep(400)
  has(t.overlay_text(), 'JA language is not supported', 'message')


# @@CASES@@


# ---------------------------------------------------------------------------------------------
# Visual screenshot set (the `visual` cases in the catalog say what a human checks in each)
# ---------------------------------------------------------------------------------------------
SHOT_STATES = [
  ('default', '/task.html?t=/tasklist/default.txt', None),
  ('main', '/task.html?t=/__fx__/main.txt', None),
  ('settings', '/task.html?t=/__fx__/main.txt', 'settings'),
  ('advanced', '/task.html?t=/__fx__/main.txt', 'advanced'),
  ('top-settings', '/task.html?t=/__fx__/main.txt', 'top'),
  ('tooltip', '/task.html?t=/__fx__/main.txt', 'tooltip'),
  ('overlay', '/task.html?t=/__fx__/main.txt', 'overlay'),
  ('editor', '/task.html?t=/__fx__/main.txt', 'editor'),
  ('gaps', '/task.html?t=/__fx__/main.txt', 'gaps'),
  ('episode', '/task.html?t=/__fx__/ep/ep02.txt', None),
]


def take_shots(browser, base, outdir, label):
  os.makedirs(outdir, exist_ok=True)
  for mobile in (False, True):
    for night in (False, True):
      for name, url, state in SHOT_STATES:
        c = {'id': 'shot', 'mobile': mobile, 'stt': True, 'ls': {}, 'timeout': 30}
        t = T(browser, base, c)
        try:
          t.go(url + ('&nightmode=1' if night else ''))
          if state == 'settings':
            t.js_click('settingsTag')
          elif state == 'advanced':
            t.js_click('settingsTag'); t.sleep(200); t.js_click('advancedTitle')
          elif state == 'top':
            t.js('() => showTopSettings()')
          elif state == 'tooltip':
            t.select_text('weather')
          elif state == 'overlay':
            t.js_click('readLines')
          elif state == 'editor':
            t.js_click('editTask')
          elif state == 'gaps':
            t.js_click('gapsToggle')
          t.sleep(600)
          fn = '%s-%s-%s-%s.png' % (label, name, 'mobile' if mobile else 'desktop', 'night' if night else 'day')
          t.shot(os.path.join(outdir, fn))
        except Exception as e:
          print('  shot failed:', name, mobile, night, str(e).splitlines()[0][:200])
        finally:
          t.close()


# ---------------------------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------------------------
def run_case(browser, base, c):
  t = T(browser, base, c)
  start = time.time()
  try:
    c['fn'](t)
    if t.errors:
      raise Fail('page/console errors: ' + ' || '.join(dict.fromkeys(t.errors)))
    return {'status': 'pass', 'message': '', 'secs': round(time.time() - start, 1)}
  except (Fail, AssertionError) as e:
    return {'status': 'fail', 'message': str(e)[:800], 'secs': round(time.time() - start, 1)}
  except PWTimeout as e:
    lines = [l.strip() for l in str(e).splitlines() if l.strip()]
    info = [lines[0]] + [l for l in lines if l.startswith('- waiting for locator')][:1] + [l for l in lines if l.startswith('- element') or 'intercepts' in l][-1:]
    return {'status': 'fail', 'message': 'timeout: ' + ' / '.join(info)[:600], 'secs': round(time.time() - start, 1)}
  except Exception as e:
    return {'status': 'error', 'message': '%s: %s' % (type(e).__name__, str(e).splitlines()[0][:600] if str(e) else ''),
            'trace': traceback.format_exc()[-1500:], 'secs': round(time.time() - start, 1)}
  finally:
    t.close()


def run_all(browser, base, cases, label):
  results = {}
  for c in cases:
    r = run_case(browser, base, c)
    if r['status'] != 'pass':
      r2 = run_case(browser, base, c)
      if r2['status'] == 'pass':
        r = dict(r2, status='flaky', first=r['message'])
    results[c['id']] = r
    mark = {'pass': '.', 'flaky': 'f', 'fail': 'F', 'error': 'E'}[r['status']]
    print('[%s] %-16s %s %s' % (label, c['id'], mark, r['message'][:160] if r['status'] != 'pass' else ''), flush=True)
  return results


def catalog_cases():
  if not os.path.exists(CATALOG):
    return None
  heads = re.findall(r'^### (TP-[A-Z]+-\d+)\b.*\[(P\d) · (auto|agent|device|visual)\]', open(CATALOG, encoding='utf-8').read(), re.M)
  return {cid: (prio, kind) for cid, prio, kind in heads}


def check_catalog():
  cat = catalog_cases()
  if cat is None:
    return ['catalog not found: ' + CATALOG]
  problems = []
  script_ids = {c['id']: c for c in CASES}
  dup = [c['id'] for c in CASES if [x['id'] for x in CASES].count(c['id']) > 1]
  if dup:
    problems.append('duplicate case ids in script: ' + ', '.join(sorted(set(dup))))
  for cid, (prio, kind) in cat.items():
    if kind == 'auto' and cid not in script_ids:
      problems.append('catalog auto case has no implementation: ' + cid)
    if cid in script_ids and kind != 'auto':
      problems.append('script implements a %s case: %s' % (kind, cid))
    if cid in script_ids and script_ids[cid]['priority'] != prio:
      problems.append('priority differs for %s: catalog %s, script %s' % (cid, prio, script_ids[cid]['priority']))
  for cid in script_ids:
    if cid not in cat:
      problems.append('script case missing from catalog: ' + cid)
  return problems


INVENTORY_JS = """() => {
  const ids = [...document.querySelectorAll('body [id]')].map(e => e.id).filter(Boolean);
  const onclick = [...document.querySelectorAll('[onclick]')].filter(e => !e.id).map(e => e.tagName.toLowerCase() + '[onclick="' + e.getAttribute('onclick').slice(0, 60) + '"]');
  return {ids: [...new Set(ids)], onclick: [...new Set(onclick)]};
}"""


def inventory_check(browser, base):
  """Ids and onclick elements present on the page but not named in the catalog's Inventory."""
  text = open(CATALOG, encoding='utf-8').read() if os.path.exists(CATALOG) else ''
  inv = re.split(r'^## (?:\d+\. )?Inventory', text, maxsplit=1, flags=re.M)[-1].split('\n## ', 1)[0]
  named = set(re.findall(r'#([\w-]+)', inv))
  missing = {}
  for path in ['/task.html?t=/__fx__/main.txt', '/task.html?t=/tasklist/default.txt']:
    c = {'id': 'inventory', 'mobile': False, 'stt': True, 'ls': {}, 'timeout': 30}
    t = T(browser, base, c)
    try:
      t.go(path)
      t.js('() => { showTopSettings(); tstore.ttsOverlay.init("NO_PLAYING"); }')
      t.sleep(800)
      found = t.js(INVENTORY_JS)
      for i in found['ids']:
        if i not in named and not re.match(r'^(goog|\:|google_translate|tip-|.*-tip$)', i):
          missing.setdefault('#' + i, []).append(path)
      for o in found['onclick']:
        key = re.search(r'onclick="([^"(]*)', o).group(1)
        if key and key not in inv:
          missing.setdefault(o, []).append(path)
    finally:
      t.close()
  return missing


def session(browser, base, mobile=False, stt=True, ls=None):
  """Open a fresh test context for manual exploration (used by qa-tester when it walks the catalog).

  Gives the same fixtures (/__fx__/…), stubs (window.__tts, window.__sttSay) and request routing as
  the auto cases. Example, from a Playwright script in the scratchpad:
    spec = importlib.util.spec_from_file_location('tp', '.claude/scripts/task-page-regression.py')
    tp = importlib.util.module_from_spec(spec); spec.loader.exec_module(tp)
    with sync_playwright() as pw:
      b = pw.chromium.launch(args=tp.CHROMIUM_ARGS)
      t = tp.session(b, 'http://localhost:8101')
      t.task('main.txt'); t.click('cue'); print(t.player(), t.tts(), t.errors)
  """
  return T(browser, base, {'id': 'session', 'mobile': mobile, 'stt': stt, 'ls': ls or {}, 'timeout': 600})


CHROMIUM_ARGS = ['--autoplay-policy=no-user-gesture-required', '--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream']


def main():
  ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  ap.add_argument('--changed', help='URL of the server with the changed working tree')
  ap.add_argument('--baseline', help='URL of the server with the unchanged HEAD')
  ap.add_argument('--only', help='run only case IDs starting with this prefix')
  ap.add_argument('--out', default='task-page-regression-out')
  ap.add_argument('--list', action='store_true')
  ap.add_argument('--inventory', action='store_true')
  ap.add_argument('--no-shots', action='store_true')
  ap.add_argument('--headed', action='store_true')
  ap.add_argument('--skip-catalog-check', action='store_true')
  a = ap.parse_args()

  if a.list:
    for c in CASES:
      print(c['id'], c['priority'], c['doc'].splitlines()[0] if c['doc'] else '')
    return 0

  if not a.skip_catalog_check:
    problems = check_catalog()
    if problems:
      print('Catalog and script are out of sync (exit 2):')
      for p in problems:
        print('  -', p)
      return 2

  if not a.changed:
    ap.error('--changed is required')

  cases = [c for c in CASES if not a.only or c['id'].startswith(a.only)]
  os.makedirs(a.out, exist_ok=True)
  with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=not a.headed, args=[
      '--autoplay-policy=no-user-gesture-required', '--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream'])
    for label, base in (('changed', a.changed), ('baseline', a.baseline)):
      if not base:
        continue
      try:
        pg = browser.new_page(); r = pg.goto(base.rstrip('/') + '/task.html', timeout=10000); pg.close()
        if not r or r.status != 200:
          raise RuntimeError('status %s' % (r and r.status))
      except Exception as e:
        print('Server not reachable: %s (%s)' % (base, e))
        return 2

    if a.inventory:
      missing = inventory_check(browser, a.changed)
      print('Not in the catalog Inventory (%d):' % len(missing))
      for k, v in sorted(missing.items()):
        print('  ', k, ' ← ', ', '.join(sorted(set(v))))
      return 0

    t0 = time.time()
    changed = run_all(browser, a.changed, cases, 'changed')
    base_res = run_all(browser, a.baseline, cases, 'baseline') if a.baseline else {}
    if not a.no_shots and not a.only:
      take_shots(browser, a.changed, os.path.join(a.out, 'shots'), 'changed')
      if a.baseline:
        take_shots(browser, a.baseline, os.path.join(a.out, 'shots'), 'baseline')
    browser.close()

  okset = ('pass', 'flaky')
  rows, regressions, pre, fixed, failures, flaky = [], [], [], [], [], []
  for c in cases:
    cid = c['id']; r = changed[cid]; b = base_res.get(cid)
    cls = ''
    if r['status'] == 'flaky':
      flaky.append(cid)
    if b:
      if b['status'] in okset and r['status'] not in okset: cls = 'REGRESSION'; regressions.append(cid)
      elif b['status'] not in okset and r['status'] not in okset: cls = 'PRE-EXISTING'; pre.append(cid)
      elif b['status'] not in okset and r['status'] in okset: cls = 'CHANGED/FIXED'; fixed.append(cid)
    elif r['status'] not in okset:
      cls = 'FAIL'; failures.append(cid)
    rows.append({'id': cid, 'priority': c['priority'], 'title': c['doc'].splitlines()[0] if c['doc'] else '',
                 'status': r['status'], 'baseline': b['status'] if b else None, 'class': cls,
                 'message': r['message'], 'baseline_message': b['message'] if b else None, 'secs': r['secs']})

  json.dump({'changed': a.changed, 'baseline': a.baseline, 'cases': rows, 'secs': round(time.time() - t0)},
            open(os.path.join(a.out, 'results.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
  npass = sum(1 for r in rows if r['status'] in okset)
  lines = ['# Task page regression report', '',
           'Changed: %s  ' % a.changed, 'Baseline: %s  ' % (a.baseline or '—'),
           'Cases: %d auto, %d pass (%d flaky), %d regressions, %d pre-existing, %d changed/fixed, %d failures without baseline. Time %ds.'
           % (len(rows), npass, len(flaky), len(regressions), len(pre), len(fixed), len(failures), time.time() - t0), '']
  for title, ids in (('Regressions', regressions), ('Failures (no baseline)', failures), ('Pre-existing', pre),
                     ('Changed / fixed (fails on baseline only)', fixed), ('Flaky (passed on retry)', flaky)):
    if not ids:
      continue
    lines += ['## ' + title, '', '| Case | P | Title | Changed | Baseline |', '|---|---|---|---|---|']
    for r in rows:
      if r['id'] in ids:
        lines.append('| %s | %s | %s | %s: %s | %s |' % (r['id'], r['priority'], r['title'].replace('|', '/'), r['status'],
                     (r['message'] or '').replace('|', '/').replace('\n', ' ')[:300],
                     ('%s: %s' % (r['baseline'], (r['baseline_message'] or '').replace('|', '/')[:200])) if r['baseline'] else '—'))
    lines.append('')
  open(os.path.join(a.out, 'report.md'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
  print('\n'.join(lines[:6]))
  print('Report:', os.path.join(a.out, 'report.md'))
  return 1 if (regressions or failures) else 0


if __name__ == '__main__':
  sys.exit(main())
