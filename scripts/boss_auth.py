#!/usr/bin/env python3
"""Cryptographic Boss Approval & Expiring Single-Use Receipts for Archon.

Supports standard local approvals and OpenSSH Ed25519 detached signature
verification (`ssh-keygen -Y verify`) bound to exact SHA-256 digests and TTLs.
"""

import argparse
import datetime as dt
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import archon_paths

CFG_DIR = archon_paths.archon_dir()
KEY_FILE = CFG_DIR / "boss_owner.pub"
RECEIPTS_FILE = CFG_DIR / "approvals.json"
NAMESPACE = "archon-boss-approval"


def utc_now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def sha256_file(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_receipts() -> dict:
    if RECEIPTS_FILE.exists():
        try:
            return json.loads(RECEIPTS_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {"approvals": []}
    return {"approvals": []}


def save_receipts(data: dict) -> None:
    CFG_DIR.mkdir(parents=True, exist_ok=True)
    RECEIPTS_FILE.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def enroll_key(pub_path: pathlib.Path) -> None:
    text = pub_path.read_text(encoding="utf-8").strip()
    if not text.startswith(("ssh-ed25519 ", "ecdsa-sha2-", "ssh-rsa ")):
        raise SystemExit(f"Invalid OpenSSH public key format in {pub_path}")
    CFG_DIR.mkdir(parents=True, exist_ok=True)
    KEY_FILE.write_text(text + "\n", encoding="utf-8")
    print(f"[archon] Enrolled Boss public key from {pub_path} -> {KEY_FILE}")


def verify_ssh_signature(payload: bytes, sig_path: pathlib.Path, pub_path: pathlib.Path) -> bool:
    if not shutil.which("ssh-keygen"):
        raise SystemExit("ssh-keygen is required to verify Ed25519 Boss signatures.")
    pub_line = pub_path.read_text(encoding="utf-8").strip()
    with tempfile.TemporaryDirectory() as td:
        td_p = pathlib.Path(td)
        allowed = td_p / "allowed_signers"
        allowed.write_text(f"boss@archon {pub_line}\n", encoding="utf-8")
        res = subprocess.run(
            [
                "ssh-keygen",
                "-Y",
                "verify",
                "-f",
                str(allowed),
                "-I",
                "boss@archon",
                "-n",
                NAMESPACE,
                "-s",
                str(sig_path),
            ],
            input=payload,
            capture_output=True,
        )
        return res.returncode == 0


def approve(scope: str, digest: str, ttl_minutes: int, choice: str | None, sig_path: pathlib.Path | None) -> None:
    now = utc_now()
    expires = now + dt.timedelta(minutes=ttl_minutes)
    payload_str = f"{scope}:{digest}:{choice or ''}"

    signed = False
    if KEY_FILE.exists():
        if not sig_path or not sig_path.exists():
            raise SystemExit(
                f"Boss public key is enrolled ({KEY_FILE}); a detached OpenSSH signature (--sig) "
                f"over '{payload_str}' in namespace '{NAMESPACE}' is required."
            )
        if not verify_ssh_signature(payload_str.encode("utf-8"), sig_path, KEY_FILE):
            raise SystemExit("BLOCKED: OpenSSH signature verification failed for Boss approval.")
        signed = True

    data = load_receipts()
    receipt = {
        "scope": scope,
        "digest": digest,
        "choice": choice,
        "signed": signed,
        "issued_at": now.isoformat(),
        "expires_at": expires.isoformat(),
        "consumed": False,
    }
    data["approvals"].append(receipt)
    save_receipts(data)
    print(json.dumps(receipt, indent=2))


def verify_receipt(scope: str, digest: str, consume: bool = False) -> bool:
    data = load_receipts()
    now = utc_now()
    for r in data["approvals"]:
        if r.get("scope") != scope or r.get("digest") != digest:
            continue
        if r.get("consumed"):
            continue
        exp = dt.datetime.fromisoformat(r["expires_at"])
        if exp < now:
            continue
        if KEY_FILE.exists() and not r.get("signed"):
            continue
        if consume:
            r["consumed"] = True
            save_receipts(data)
        return True
    return False


def main() -> None:
    parser = argparse.ArgumentParser(description="Archon Boss cryptographic approval manager")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_en = sub.add_parser("enroll-key")
    p_en.add_argument("pubkey", type=pathlib.Path)

    p_ap = sub.add_parser("approve")
    p_ap.add_argument("scope", help="e.g. plan, release, protected-edit")
    p_ap.add_argument("digest", help="SHA-256 digest or target path")
    p_ap.add_argument("--choice", default=None)
    p_ap.add_argument("--ttl-minutes", type=int, default=60)
    p_ap.add_argument("--sig", type=pathlib.Path, default=None)

    p_vf = sub.add_parser("verify")
    p_vf.add_argument("scope")
    p_vf.add_argument("digest")
    p_vf.add_argument("--consume", action="store_true")

    args = parser.parse_args()
    if args.cmd == "enroll-key":
        enroll_key(args.pubkey)
    elif args.cmd == "approve":
        approve(args.scope, args.digest, args.ttl_minutes, args.choice, args.sig)
    elif args.cmd == "verify":
        ok = verify_receipt(args.scope, args.digest, consume=args.consume)
        print(json.dumps({"valid": ok, "scope": args.scope, "digest": args.digest}))
        sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
