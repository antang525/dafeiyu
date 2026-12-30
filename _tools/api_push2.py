import base64, json, subprocess, sys, time, urllib.request, os

REPO = "antang525/dafeiyu"
ROOT = r"E:\chajian\dafeiyu"

def git(*args):
    return subprocess.check_output(["git", "-C", ROOT, *args]).decode("utf-8", "replace").strip()

def token():
    return subprocess.check_output([r"E:\chajian\tools\gh\gh.exe", "auth", "token", "--user", "antang525"]).decode().strip()

def call(method, path, data=None, tok=None):
    body = json.dumps(data).encode() if data is not None else None
    last = None
    for rnd in range(5):
        for proxy in (True, False):
            try:
                op = urllib.request.build_opener(urllib.request.ProxyHandler({"https": "http://127.0.0.1:7877"} if proxy else {}))
                req = urllib.request.Request("https://api.github.com" + path, data=body, method=method,
                    headers={"Authorization": "Bearer " + tok, "Accept": "application/vnd.github+json", "Content-Type": "application/json"})
                return json.loads(op.open(req, timeout=40).read().decode())
            except Exception as e:
                last = e
        time.sleep(3)
    raise SystemExit("API failed: %s %s" % (path, last))

tok = token()
head = git("rev-parse", "HEAD")
msg = git("log", "-1", "--pretty=%B")
ref = call("GET", "/repos/%s/git/ref/heads/main" % REPO, tok=tok)
remote_sha = ref["object"]["sha"]
print("remote", remote_sha[:9], "local", head[:9])
if remote_sha == head:
    print("already in sync"); sys.exit(0)
rc = call("GET", "/repos/%s/git/commits/%s" % (REPO, remote_sha), tok=tok)
base_tree = rc["tree"]["sha"]
files = git("diff", "--name-only", "HEAD~1", "HEAD").splitlines()
entries = []
for f in files:
    data = subprocess.check_output(["git", "-C", ROOT, "show", "HEAD:" + f])
    r = call("POST", "/repos/%s/git/blobs" % REPO, {"content": base64.b64encode(data).decode(), "encoding": "base64"}, tok=tok)
    entries.append({"path": f, "mode": "100644", "type": "blob", "sha": r["sha"]})
    print("blob", f, r["sha"][:9])
tr = call("POST", "/repos/%s/git/trees" % REPO, {"base_tree": base_tree, "tree": entries}, tok=tok)
cm = call("POST", "/repos/%s/git/commits" % REPO, {"message": msg, "tree": tr["sha"], "parents": [remote_sha]}, tok=tok)
call("PATCH", "/repos/%s/git/refs/heads/main" % REPO, {"sha": cm["sha"]}, tok=tok)
print("pushed", cm["sha"])
subprocess.run(["git", "-C", ROOT, "update-ref", "refs/remotes/origin/main", cm["sha"]], check=False)