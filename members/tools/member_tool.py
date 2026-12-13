#!/usr/bin/env python3
"""Arete & Co Members' Portal: create member logins and publish encrypted member data.

Security model (v2)
  * Each member has a folder data/<id>/ where
        id = first 32 hex of SHA-256( lowercase(email) + "\\n" + password )
    The id cannot be worked out from an email address alone, so nobody can test
    whether a given person is an Arete & Co member.
  * key.json   public key (JWK, P-256) + the private key, AES-256-GCM encrypted under
               PBKDF2-SHA256 (600,000 iterations) of the password.
  * data.json  the dashboard record, encrypted to the public key
               (ephemeral ECDH P-256 + HKDF-SHA256 + AES-256-GCM).
  * Passwords are five random words from the EFF long list (7,772 words) plus a
    two-digit number: about 71 bits, far beyond offline guessing at 600k iterations.
  * Publishing needs only the member's id and public key, so the weekly task never
    sees or stores a password. Keep the email -> id index privately in OneDrive
    (Arete & Co/Members Portal/members-index.json), never in this repository.

  python3 portal_tool.py newmember EMAIL --out REPO_DIR      -> prints JSON {"id","password"}
  python3 portal_tool.py publish   ID DATA.json --out REPO_DIR
"""
import argparse, base64, hashlib, json, os, secrets
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ITER = 600_000
HERE = os.path.dirname(os.path.abspath(__file__))


def b64(b): return base64.urlsafe_b64encode(b).rstrip(b"=").decode()
def ub64(s): return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def cid(email, password):
    return hashlib.sha256((email.strip().lower() + "\n" + password.strip()).encode()).hexdigest()[:32]


def jwk_pub(pub):
    n = pub.public_numbers()
    return {"kty": "EC", "crv": "P-256", "x": b64(n.x.to_bytes(32, "big")), "y": b64(n.y.to_bytes(32, "big"))}


def pub_from_jwk(j):
    return ec.EllipticCurvePublicNumbers(int.from_bytes(ub64(j["x"]), "big"), int.from_bytes(ub64(j["y"]), "big"), ec.SECP256R1()).public_key()


def passphrase():
    words = [w.strip() for w in open(os.path.join(HERE, "..", "..", "tools", "eff-words.txt")) if w.strip()]
    assert len(words) > 7000, "eff-words.txt missing or short"
    return "-".join(secrets.choice(words) for _ in range(5)) + "-" + str(secrets.randbelow(90) + 10)


def newmember(email, out, password=None):
    password = password or passphrase()
    priv = ec.generate_private_key(ec.SECP256R1())
    pkcs8 = priv.private_bytes(serialization.Encoding.DER, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    salt, iv = os.urandom(16), os.urandom(12)
    k = PBKDF2HMAC(hashes.SHA256(), 32, salt, ITER).derive(password.encode())
    rec = {"v": 2, "pub": jwk_pub(priv.public_key()), "kdf": {"salt": b64(salt), "iter": ITER},
           "iv": b64(iv), "priv": b64(AESGCM(k).encrypt(iv, pkcs8, None))}
    i = cid(email, password)
    d = os.path.join(out, "data", i); os.makedirs(d, exist_ok=True)
    json.dump(rec, open(os.path.join(d, "key.json"), "w"))
    return {"id": i, "password": password}


def publish(member_id, data_path, out):
    d = os.path.join(out, "data", member_id)
    rec = json.load(open(os.path.join(d, "key.json")))
    eph = ec.generate_private_key(ec.SECP256R1())
    shared = eph.exchange(ec.ECDH(), pub_from_jwk(rec["pub"]))
    salt, iv = os.urandom(16), os.urandom(12)
    k = HKDF(hashes.SHA256(), 32, salt, b"arete-members-v1").derive(shared)
    plain = json.dumps(json.load(open(data_path)), ensure_ascii=False).encode()
    json.dump({"v": 2, "epk": jwk_pub(eph.public_key()), "salt": b64(salt), "iv": b64(iv),
               "ct": b64(AESGCM(k).encrypt(iv, plain, None))}, open(os.path.join(d, "data.json"), "w"))
    return os.path.join(d, "data.json")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("newmember"); a.add_argument("email"); a.add_argument("--password"); a.add_argument("--out", required=True)
    b = sub.add_parser("publish"); b.add_argument("id"); b.add_argument("data"); b.add_argument("--out", required=True)
    x = ap.parse_args()
    if x.cmd == "newmember": print(json.dumps(newmember(x.email, x.out, x.password)))
    else: print(publish(x.id, x.data, x.out))
