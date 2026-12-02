"""Render every task of the local content snapshot on two servers and compare the results.

Used by qa-tester when a change touches how tasks are rendered (see CLAUDE.md, "Task rendering
changes"). It opens /task.html?t=/_content/<path> on the baseline (unchanged HEAD) and on the
changed working tree, waits for the task to load, and compares what the page shows:
  - #transcriptText HTML (the rendered task)
  - #practiceTips, #episode-nav and #task-header (HTML and visibility), document.title
  - page errors and console errors
Any difference is reported per task, with both HTML versions, a diff and two screenshots.

Setup (from the repo root):
  python3 -I .claude/scripts/fetch-content.py            # once, if _content/ is missing
  git worktree add --detach <scratch>/base HEAD
  ln -s "$PWD/_content" <scratch>/base/_content           # the snapshot is git-ignored
  python3 -m http.server 8101 &                           # changed
  (cd <scratch>/base && python3 -m http.server 8102 &)    # baseline
Run:
  python3 .claude/scripts/compare-task-renders.py \
      --changed http://localhost:8101 --baseline http://localhost:8102 --out <scratch>/renders

Options: --only <substring> limits the tasks; --allow-external lets YouTube, Google Translate
and other third-party requests through (blocked by default: faster and deterministic).
Exit code: 0 when every task renders the same, 1 when any task differs.
"""
import argparse, difflib, json, os, re, sys
from playwright.sync_api import sync_playwright

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
FIELDS = ['transcript', 'practiceTips', 'episodeNav', 'taskHeader', 'title']

# Voice lists fill in asynchronously and depend on the machine's TTS voices, not on the code.
VOLATILE = '[id*="voice-select"]'

SNAPSHOT_JS = """() => {
  const html = id => {
    const e = document.getElementById(id);
    if (!e) return null;
    const c = e.cloneNode(true);
    c.querySelectorAll('%s').forEach(x => x.remove());
    return c.innerHTML;
  };""" % VOLATILE + """
  const shown = id => { const e = document.getElementById(id); return e ? !e.hidden && e.offsetParent !== null : null; };
  return {
    transcript: html('transcriptText'),
    practiceTips: [shown('practiceTips'), html('practiceTips')],
    episodeNav: [shown('episode-nav'), html('episode-nav')],
    taskHeader: [shown('task-header'), html('task-title')],
    title: document.title,
  };
}"""

READY_JS = """() => {
  const e = document.getElementById('transcriptText');
  return e && e.innerHTML.trim() && !e.querySelector('.spinner');
}"""


def norm(v):
    s = json.dumps(v, ensure_ascii=False)
    return re.sub(r'\s+', ' ', s)


def split_html(s):
    return re.sub(r'>\s*<', '>\n<', s or '').splitlines()


def render(ctx_factory, base, rel, allow_external, shot):
    ctx = ctx_factory()
    page = ctx.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append('pageerror: ' + str(e).splitlines()[0]))
    page.on('console', lambda m: m.type == 'error' and not m.text.startswith('Failed to load resource')
            and errors.append('console: ' + m.text[:300]))
    if not allow_external:
        host = re.sub(r'^https?://', '', base).split('/')[0]
        page.route('**/*', lambda r: r.continue_() if re.match(r'^https?://' + re.escape(host) + '/', r.request.url)
                   else r.abort())
    snap = {'loadError': None}
    try:
        page.goto(base + '/task.html?t=/_content/' + rel, wait_until='load', timeout=20000)
        try:
            page.wait_for_function(READY_JS, timeout=15000)
        except Exception:
            snap['loadError'] = 'task did not finish loading in 15s'
        try:
            page.wait_for_load_state('networkidle', timeout=3000)
        except Exception:
            pass
        page.wait_for_timeout(300)
        snap.update(page.evaluate(SNAPSHOT_JS))
        if shot:
            page.screenshot(path=shot, full_page=True)
    except Exception as e:
        snap['loadError'] = str(e).splitlines()[0]
    snap['errors'] = sorted(set(errors))
    ctx.close()
    return snap


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--changed', required=True)
    ap.add_argument('--baseline', required=True)
    ap.add_argument('--content', default=os.path.join(REPO, '_content'))
    ap.add_argument('--out', required=True, help='scratch dir for diffs and screenshots (not in the repo)')
    ap.add_argument('--only', default='')
    ap.add_argument('--allow-external', action='store_true')
    a = ap.parse_args()

    if not os.path.isdir(a.content):
        sys.exit('No snapshot at %s. Run: python3 -I .claude/scripts/fetch-content.py' % a.content)
    tasks = sorted(
        os.path.relpath(os.path.join(r, f), a.content).replace(os.sep, '/')
        for r, _, fs in os.walk(a.content) for f in fs if f.endswith('.txt'))
    tasks = [t for t in tasks if a.only in t]
    os.makedirs(a.out, exist_ok=True)

    same, diffs = 0, []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        factory = lambda: browser.new_context(viewport={'width': 1280, 'height': 900})
        for i, rel in enumerate(tasks, 1):
            b = render(factory, a.baseline.rstrip('/'), rel, a.allow_external, None)
            c = render(factory, a.changed.rstrip('/'), rel, a.allow_external, None)
            changed_fields = [k for k in FIELDS + ['loadError'] if norm(b.get(k)) != norm(c.get(k))]
            new_errors = [e for e in c['errors'] if e not in b['errors']]
            if not changed_fields and not new_errors:
                same += 1
                print('[%d/%d] same     %s' % (i, len(tasks), rel))
                continue
            slug = re.sub(r'[^\w.-]+', '_', rel)
            d = os.path.join(a.out, slug)
            os.makedirs(d, exist_ok=True)
            for name, snap in (('baseline', b), ('changed', c)):
                with open(os.path.join(d, name + '.json'), 'w') as fh:
                    json.dump(snap, fh, ensure_ascii=False, indent=1)
            udiff = difflib.unified_diff(split_html(b.get('transcript')), split_html(c.get('transcript')),
                                         'baseline', 'changed', lineterm='')
            with open(os.path.join(d, 'transcript.diff'), 'w') as fh:
                fh.write('\n'.join(udiff))
            render(factory, a.baseline.rstrip('/'), rel, a.allow_external, os.path.join(d, 'baseline.png'))
            render(factory, a.changed.rstrip('/'), rel, a.allow_external, os.path.join(d, 'changed.png'))
            diffs.append({'task': rel, 'fields': changed_fields, 'newErrors': new_errors, 'evidence': d})
            print('[%d/%d] DIFFERS  %s  fields=%s new_errors=%d' % (i, len(tasks), rel, changed_fields, len(new_errors)))
        browser.close()

    with open(os.path.join(a.out, 'summary.json'), 'w') as fh:
        json.dump({'tasks': len(tasks), 'same': same, 'differs': diffs}, fh, ensure_ascii=False, indent=1)
    print('\n%d tasks: %d same, %d differ. Summary: %s' % (
        len(tasks), same, len(diffs), os.path.join(a.out, 'summary.json')))
    sys.exit(1 if diffs else 0)


if __name__ == '__main__':
    main()
