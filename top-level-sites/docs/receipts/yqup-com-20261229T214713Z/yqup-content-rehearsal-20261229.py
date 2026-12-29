"""JENZ-only, unprivileged content lifecycle check of exact YQUP archives."""
import functools
import hashlib
import http.server
import json
import os
from pathlib import Path, PurePosixPath
import pwd
import re
import shutil
import socket
import tarfile
import threading
import time
import urllib.error
import urllib.request

INBOX = Path("/home/jenz-cursor/yqup-content-rehearsal-20261229")
PACKAGES = {
    "baseline": ("yqup-com-20261023T080928Z", "262d9b6fef2b88048d7f28fbb4526b970510469729bad0db3348412a15fd5ec9"),
    "candidate": ("yqup-com-20261229T214713Z", "2746fa259fccdd07a2387969f22adb43d1d50e7c617fe96d81c2b9fb35605bcc"),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def verify(data, expected):
    require(hashlib.sha256(data).hexdigest() == expected, "Archive checksum mismatch")


def extract(source, destination, expected):
    verify(source.read_bytes(), expected)
    seen = set()
    size = 0
    with tarfile.open(source, "r:gz") as archive:
        for member in archive:
            path = PurePosixPath(member.name)
            require(path.parts and not path.is_absolute() and ".." not in path.parts, "Unsafe archive path")
            require(str(path) not in seen and (member.isdir() or member.isfile()) and not member.issparse(), "Duplicate, link or special archive entry")
            require(path.parts[0] in {"www", "infra", "docker-compose.yml", "release-manifest.json", "SHA256SUMS"}, "Unexpected archive root")
            require(not any(p in {".env", ".git", ".ssh"} or p.startswith(".env.") for p in path.parts), "Private archive path")
            size += member.size
            seen.add(str(path))
            require(len(seen) <= 1000 and 0 <= member.size < 8 * 1024**2 and size < 32 * 1024**2, "Oversized archive")
            target = destination.joinpath(*path.parts)
            if member.isdir():
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.extractfile(member) as src, target.open("xb") as dst:
                    shutil.copyfileobj(src, dst)
    listed = {}
    for line in (destination / "SHA256SUMS").read_text().splitlines():
        match = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        require(match, "Invalid file checksum line")
        sha, name = match.groups()
        require(name not in listed and ".." not in PurePosixPath(name).parts and not PurePosixPath(name).is_absolute(), "Invalid checksum path")
        listed[name] = sha
    actual = {p.relative_to(destination).as_posix() for p in destination.rglob("*") if p.is_file() and p.name != "SHA256SUMS"}
    require(actual == set(listed), "Checksum inventory differs")
    for name, sha in listed.items():
        require(digest(destination / name) == sha, "File checksum differs: " + name)
    return destination


class PublicHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path.split("?", 1)[0].endswith(".mjs") or self.path.startswith(("/contact/", "/api/", "/.git/")):
            self.send_error(404)
        else:
            super().do_GET()


def start(current):
    handler = functools.partial(PublicHandler, directory=str(current / "www"))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, thread


def stop(server, thread):
    server.shutdown()
    server.server_close()
    thread.join(timeout=5)
    require(not thread.is_alive(), "Fixture listener did not stop")


def check(server, root, candidate=False):
    count = 0
    for file in sorted((root / "www").rglob("*")):
        if not file.is_file() or file.suffix == ".mjs" or "contact" in file.relative_to(root / "www").parts:
            continue
        route = "/" + file.relative_to(root / "www").as_posix()
        with urllib.request.urlopen(f"http://127.0.0.1:{server.server_port}" + route, timeout=5) as response:
            require(response.status == 200 and hashlib.sha256(response.read()).hexdigest() == digest(file), "HTTP file differs: " + route)
        count += 1
    config = json.loads((root / "www/matomo-config.json").read_text())
    require(config["siteId"] == "5", "Wrong Matomo site")
    if candidate:
        html = (root / "www/index.html").read_text()
        for marker in ["id=\"orchistra\"", "https://www.orchistra.com/?mtm_campaign=yqup_to_orchistra", "orchistra_feature_explore", "source_to_orchistra", "/assets/yqup/orchistra-agent-work.webp"]:
            require(marker in html, "Missing feature contract")
    return {"result": "pass", "public_file_hashes_checked": count}


def main():
    require(socket.gethostname() == "srv1362489" and os.geteuid() == pwd.getpwnam("jenz-cursor").pw_uid, "Run only as jenz-cursor on JENZ")
    os.umask(0o077)
    work = INBOX / "yqup-com-20261229T214713Z-lifecycle"
    work.mkdir(mode=0o700)
    result = {"result": "failed", "host": socket.gethostname(), "production_deployed": False,
              "scope": "content-only lifecycle; production Node runtime, compose and Caddy unchanged",
              "runtime": "unprivileged stdlib HTTP fixture on ephemeral loopback port",
              "provider_calls": 0, "email_submissions": 0, "production_changes": 0}
    server = thread = None
    try:
        roots = {}
        for key, (release, sha) in PACKAGES.items():
            roots[key] = extract(INBOX / (release + ".tar.gz"), work / key, sha)
        immutable = ["docker-compose.yml", "infra/caddy/sites/yqup.com.caddy", "www/server.mjs", "www/contact/yqup-contact.mjs", "www/contact/contact-quarantine.mjs", "www/contact/contact-smtp.mjs"]
        for name in immutable:
            require(digest(roots["baseline"] / name) == digest(roots["candidate"] / name), "Non-content runtime change: " + name)
        checks = {"runtime_compose_caddy_contact_unchanged": True}
        try:
            data = (INBOX / (PACKAGES["candidate"][0] + ".tar.gz")).read_bytes()
            verify(data[:-1] + bytes([data[-1] ^ 1]), PACKAGES["candidate"][1])
        except ValueError:
            checks["corrupt_package_rejected"] = True
        else:
            raise ValueError("Corrupt package was accepted")
        current = work / "current"

        def point(target):
            link = work / "current.next"
            link.symlink_to(target)
            link.replace(current)

        sentinel = work / "preserved-state.txt"
        sentinel.write_text("Synthetic state must survive all content transitions.\n")
        expected_state = digest(sentinel)
        point(roots["baseline"])
        server, thread = start(current)
        checks["baseline"] = check(server, roots["baseline"])
        point(roots["candidate"])
        checks["candidate"] = check(server, roots["candidate"], True)
        stop(server, thread)
        server = thread = None
        server, thread = start(current)
        checks["restart"] = check(server, roots["candidate"], True)
        broken = work / "synthetic-empty-release"
        broken.mkdir()
        point(broken)
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{server.server_port}/index.html", timeout=5)
        except urllib.error.HTTPError as error:
            require(error.code == 404, "Unexpected synthetic failure")
            checks["synthetic_failure_detected"] = True
        else:
            raise ValueError("Synthetic failure was missed")
        point(roots["baseline"])
        checks["rollback"] = check(server, roots["baseline"])
        point(roots["candidate"])
        checks["repromotion"] = check(server, roots["candidate"], True)
        require(digest(sentinel) == expected_state, "Synthetic state changed")
        result.update(result="pass", checks=checks, state_preserved=True,
                      candidate_release=PACKAGES["candidate"][0], candidate_sha256=PACKAGES["candidate"][1],
                      baseline_release=PACKAGES["baseline"][0], baseline_sha256=PACKAGES["baseline"][1])
    except Exception as error:
        result["error"] = str(error)
    finally:
        if server is not None:
            stop(server, thread)
    result["fixture_server_stopped"] = True
    result["finished_at"] = time.strftime("%FT%TZ", time.gmtime())
    receipt = work / "receipt.json"
    receipt.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({**result, "receipt": str(receipt)}))
    raise SystemExit(0 if result["result"] == "pass" else 1)


if __name__ == "__main__":
    main()
