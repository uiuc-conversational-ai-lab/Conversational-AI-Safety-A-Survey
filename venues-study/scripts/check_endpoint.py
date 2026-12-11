"""Check the coding/screening endpoint with ONE request, fast, before a real run.

Reads LLM_BASE_URL and LLM_API_KEY from the environment. Neither is ever printed: every line of output is
scrubbed of both values first, and the URL is reported only as "resolved / connected", never spelled out.

Checks in order, stopping at the first failure, so the answer is specific:
  1. both variables are set
  2. the host resolves (DNS)
  3. a TCP connection opens on the port
  4. POST /v1/chat/completions with the given model returns 200 and a usable message

No retries and a short timeout, so an unreachable endpoint answers in seconds instead of looking like a hang.

Usage: python3 scripts/check_endpoint.py [--model gpt-5.6-luna] [--effort medium]
"""
import json, os, socket, sys, time, urllib.parse

BASE, KEY = os.environ.get("LLM_BASE_URL"), os.environ.get("LLM_API_KEY")


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def scrub(text):
    """Never let the key or the URL reach the terminal, whatever an error body contains."""
    out = str(text)
    for secret in (KEY, BASE):
        if secret:
            out = out.replace(secret, "<redacted>")
            host = urllib.parse.urlparse(secret).hostname if "://" in secret else None
            if host:
                out = out.replace(host, "<redacted-host>")
    return out


def fail(msg):
    print("FAIL: " + scrub(msg))
    sys.exit(1)


def main():
    if not BASE or not KEY:
        fail(f"LLM_BASE_URL {'set' if BASE else 'NOT set'}, LLM_API_KEY {'set' if KEY else 'NOT set'} "
             "in this shell. Export both, then run this in the same shell.")
    print("1. both variables are set")

    u = urllib.parse.urlparse(BASE if "://" in BASE else "https://" + BASE)
    host, port = u.hostname, u.port or (443 if u.scheme == "https" else 80)
    if not host:
        fail("LLM_BASE_URL has no host in it")
    try:
        infos = socket.getaddrinfo(host, port, proto=socket.IPPROTO_TCP)
    except socket.gaierror as ex:
        fail(f"the host does not resolve ({type(ex).__name__}: {ex}). Check the URL for a typo, "
             "and whether it needs a VPN.")
    private = all(i[4][0].startswith(("10.", "192.168.", "127.")) or i[4][0].split(".")[0] == "172"
                  for i in infos)
    print(f"2. host resolves ({len(infos)} address{'es' if len(infos) > 1 else ''}"
          f"{', private address space' if private else ''})")

    t = time.time()
    try:
        with socket.create_connection((host, port), timeout=10):
            pass
    except (OSError, socket.timeout) as ex:
        fail(f"cannot open a TCP connection on port {port} ({type(ex).__name__}: {ex}). "
             "The host resolves, so this is a firewall, a VPN, or the service not listening.")
    print(f"3. TCP connection opens on port {port} ({1000*(time.time()-t):.0f} ms)")

    try:
        import requests
    except ImportError:
        fail("this interpreter has no `requests`. Use one that does "
             "(pip install -r requirements.txt).")
    url = BASE.rstrip("/") + "/v1/chat/completions"
    body = {"model": arg("--model", "gpt-5.6-luna"), "reasoning_effort": arg("--effort", "medium"),
            "messages": [{"role": "system", "content": "Reply with the single word OK."},
                         {"role": "user", "content": "ping"}]}
    t = time.time()
    try:
        r = requests.post(url, json=body, headers={"Authorization": f"Bearer {KEY}"}, timeout=(10, 60))
    except Exception as ex:
        fail(f"the POST failed ({type(ex).__name__}: {ex})")
    dt = time.time() - t
    if r.status_code != 200:
        fail(f"HTTP {r.status_code} after {dt:.1f}s. Body: {r.text[:300]}")
    try:
        j = r.json()
        msg = j["choices"][0]["message"]["content"]
        usage = j.get("usage", {})
    except Exception as ex:
        fail(f"HTTP 200 but the body is not a usable chat completion ({type(ex).__name__}). "
             f"Body: {r.text[:300]}")
    print(f"4. HTTP 200 in {dt:.1f}s; model replied {str(msg)[:40]!r}; "
          f"usage {usage.get('prompt_tokens')} in / {usage.get('completion_tokens')} out")
    print("\nOK: the endpoint works. Run the pilot.")


if __name__ == "__main__":
    main()
