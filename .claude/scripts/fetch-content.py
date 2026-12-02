"""Download a local snapshot of external Audiodrill task content into _content/.

Most tasks live outside this repo (drmedia.netlify.app, raw.githubusercontent.com/xlcalc/blog).
This crawler starts from every content link found in the repo (_redirects, tasklist/, info/,
game/, pages) plus the course index files, then follows links inside the tasks themselves.
It fetches only .txt files and dir.info, stores them under _content/ mirroring the remote paths
(drmedia at the root, xlcalc/blog under _content/_s2/), and writes _content/_manifest.json.

Not covered: files nobody links to, Firebase directory keys (?u=) and Google Docs (gdoc:).

Usage (from anywhere):
  python3 -I .claude/scripts/fetch-content.py [--out DIR]

The snapshot is rebuilt from scratch on every run. _content/ is in .gitignore.
Open a snapshot task locally: http://localhost:8000/task.html?t=/_content/en/a2/eaw/eaw01.txt
"""
import argparse, json, os, re, shutil, subprocess, sys, time, urllib.parse
from collections import deque

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DRM = 'https://drmedia.netlify.app/'
S2 = 'https://raw.githubusercontent.com/xlcalc/blog/main/'
MAX_FILES = 5000
INDEX_SEEDS = ['en/a2/eaw/eaw-index.txt', 'en/a2/flatmates/bbc-flatmates-index.txt',
               'en/voa1/voa1-index.txt', 'en/voa2/voa2-index.txt', 'en/voa.txt']

LINK_RES = [
    re.compile(r'\]\(([^)\s]+)'),                                   # [text](url ...)
    re.compile(r'(?:href|url)\s*=\s*["\']?([^"\'\s>]+)'),
    re.compile(r'[?&](?:t|tasklist|url)=(//[^&#\s)"\'<>]+)'),
    re.compile(r'(?<![:\w])(//[a-z0-9][\w\-./]*\.txt)'),
]
SKIP_PREFIXES = ('#', 'mailto:', 'javascript:', 'btn:', 'say:', 'color:', 'lang:', 'stream:')


def to_abs(ref, base):
    """Map a link found in content to an absolute content URL, or None."""
    ref = ref.strip().strip('"\'')
    if not ref or ref.startswith(SKIP_PREFIXES):
        return None
    m = re.search(r'[?&](?:t|tasklist|url)=([^&#\s)]+)', ref)  # /?t=…, ?game=1&url=…
    if m:
        ref = urllib.parse.unquote(m.group(1))
    if ref.startswith('/g/'):
        ref = '//' + ref[3:]
    if ref.startswith('//'):
        ref = DRM + ref[2:]
    elif ref.startswith(('s2://', '/2/')):
        ref = S2 + re.sub(r'^(s2://|/2/)', '', ref)
    elif ref.startswith('/'):
        return None  # a path on audiodrill itself, already in the repo
    elif not ref.startswith('http'):
        if not base:
            return None
        ref = urllib.parse.urljoin(base, ref)
    ref = ref.split('#')[0].split('?')[0]
    if not ref.startswith((DRM, S2)) or ':splat' in ref:
        return None
    path = urllib.parse.urlparse(ref).path
    if path.endswith('.txt') or path.endswith('dir.info'):
        return ref
    if '.' not in path.rsplit('/', 1)[-1] and not path.endswith('/'):
        return ref + '.txt'  # the loader also tries <url>.txt
    return None


def links(text, base):
    for rx in LINK_RES:
        for m in rx.finditer(text):
            u = to_abs(m.group(1), base)
            if u:
                yield u


def local_path(out, url):
    rel = url[len(DRM):] if url.startswith(DRM) else '_s2/' + url[len(S2):]
    return os.path.join(out, *urllib.parse.unquote(rel).split('/'))


def fetch(url, attempts=4):
    """Fetch with curl (keeps TLS verification; this machine's Python has no CA bundle).
    Network errors and 5xx are retried with backoff, so a slow moment doesn't drop a task."""
    err = None
    for i in range(attempts):
        if i:
            time.sleep(2 ** i)
        r = subprocess.run(['curl', '-s', '-A', 'content-snapshot', '--max-time', '20',
                            '-w', '\n%{http_code}', url], capture_output=True)
        body, _, code = r.stdout.rpartition(b'\n')
        if r.returncode != 0:
            err = 'curl exit %d' % r.returncode
            continue
        if code == b'200':
            return body, None
        err = 'HTTP ' + code.decode()
        if not code.startswith(b'5'):
            break
    return None, err


def repo_seeds():
    seeds = set()
    skip = ('.git', '_content', '.claude', 'openspec', 'node_modules')
    for root, dirs, files in os.walk(REPO):
        dirs[:] = [d for d in dirs if d not in skip]
        for f in files:
            if f.endswith(('.txt', '.html', '.js')) or f == '_redirects':
                with open(os.path.join(root, f), encoding='utf-8', errors='replace') as fh:
                    seeds.update(links(fh.read(), None))
    seeds.update(DRM + s for s in INDEX_SEEDS)
    return seeds


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join(REPO, '_content'))
    out = os.path.abspath(ap.parse_args().out)
    tmp = out + '.new'
    shutil.rmtree(tmp, ignore_errors=True)

    queue, seen, dirs = deque(sorted(repo_seeds())), set(), set()
    ok, missing, errors = [], [], []
    while queue and len(seen) < MAX_FILES:
        url = queue.popleft()
        if url in seen:
            continue
        seen.add(url)
        folder = url.rsplit('/', 1)[0] + '/'
        if folder not in dirs:
            dirs.add(folder)
            queue.append(folder + 'dir.info')
        data, err = fetch(url)
        time.sleep(0.05)
        if err:
            (missing if err.startswith('HTTP 404') else errors).append([url, err])
            continue
        p = local_path(tmp, url)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'wb') as fh:
            fh.write(data)
        ok.append(url)
        text = data.decode('utf-8', errors='replace')
        queue.extend(u for u in links(text, url) if u not in seen)
        if url.endswith('dir.info'):
            m = re.search(r'^index-file:\s*(\S+)', text, re.M)
            if m:
                queue.append(urllib.parse.urljoin(url, m.group(1)))

    if not ok:
        sys.exit('Nothing fetched; the old snapshot is kept.')
    with open(os.path.join(tmp, '_manifest.json'), 'w') as fh:
        json.dump({'fetched_at': time.strftime('%Y-%m-%d %H:%M'), 'fetched': sorted(ok),
                   'not_found': sorted(missing), 'errors': errors}, fh, indent=1)
    shutil.rmtree(out, ignore_errors=True)
    os.rename(tmp, out)
    # dir.info 404s are normal: the file is optional
    print('fetched %d, not found %d (dir.info: %d), errors %d -> %s' % (
        len(ok), len(missing), sum(u.endswith('dir.info') for u, _ in missing), len(errors), out))
    if errors:  # the snapshot is incomplete: say so loudly, so nobody tests on a partial set
        print('WARNING: these files failed after retries and are missing from the snapshot. Re-run the script:')
        for u, e in errors:
            print('  %s (%s)' % (u, e))
        sys.exit(2)


if __name__ == '__main__':
    main()
