"""OrbitReceipt: verifiable agent-payment receipts anchored on Stellar.

An AI agent (or any API seller) gets paid on Stellar. The payment memo
carries the SHA-256 hash of a canonical receipt describing what was sold.
Anyone can later fetch the transaction from Horizon and check that the
receipt they were given matches the payment that actually happened:
amount, destination, and deliverable hash. No server to trust.
"""
import argparse, base64, hashlib, json, sys, urllib.request
from pathlib import Path

HORIZON = "https://horizon-testnet.stellar.org"
FRIENDBOT = "https://friendbot.stellar.org"

def canonical_receipt(receipt: dict) -> bytes:
    return json.dumps(receipt, sort_keys=True, separators=(",", ":")).encode()

def receipt_hash(receipt: dict) -> bytes:
    return hashlib.sha256(canonical_receipt(receipt)).digest()

def _memo_bytes(memo: str) -> bytes:
    """Horizon returns hash memos base64-encoded, not hex."""
    if len(memo) == 64:
        try:
            return bytes.fromhex(memo)
        except ValueError:
            pass
    try:
        return base64.b64decode(memo, validate=True)
    except Exception:
        return b""

def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "OrbitReceipt/0.1"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

def fund_testnet(public_key: str) -> dict:
    return _get(f"{FRIENDBOT}/?addr={public_key}")

def pay_with_receipt(sender_secret: str, destination: str, amount_xlm: str, receipt: dict) -> str:
    from stellar_sdk import Asset, HashMemo, Keypair, Network, Server, TransactionBuilder
    server = Server(HORIZON)
    kp = Keypair.from_secret(sender_secret)
    account = server.load_account(kp.public_key)
    tx = (
        TransactionBuilder(account, Network.TESTNET_NETWORK_PASSPHRASE, base_fee=100)
        .append_payment_op(destination=destination, amount=amount_xlm, asset=Asset.native())
        .add_memo(HashMemo(receipt_hash(receipt)))
        .set_timeout(60)
        .build()
    )
    tx.sign(kp)
    resp = server.submit_transaction(tx)
    return resp["hash"]

def verify(tx_hash: str, receipt: dict, expected_destination: str, expected_amount: str) -> dict:
    tx = _get(f"{HORIZON}/transactions/{tx_hash}")
    ops = _get(f"{HORIZON}/transactions/{tx_hash}/operations?limit=10")["_embedded"]["records"]
    pay = next((o for o in ops if o["type"] == "payment"), None)
    checks = {
        "transaction_successful": bool(tx.get("successful")),
        "memo_is_receipt_hash": tx.get("memo_type") == "hash"
            and _memo_bytes(tx.get("memo", "")) == receipt_hash(receipt),
        "destination_matches": bool(pay) and pay["to"] == expected_destination,
        "amount_matches": bool(pay) and pay["amount"] == f"{float(expected_amount):.7f}",
        "asset_is_native_xlm": bool(pay) and pay["asset_type"] == "native",
    }
    return {"tx_hash": tx_hash, "checks": checks, "verified": all(checks.values()),
            "ledger": tx.get("ledger"), "created_at": tx.get("created_at")}

def demo(out_dir: Path) -> dict:
    from stellar_sdk import Keypair
    seller, buyer = Keypair.random(), Keypair.random()
    fund_testnet(seller.public_key); fund_testnet(buyer.public_key)
    receipt = {
        "service": "indonesian-translation-review",
        "deliverable_sha256": hashlib.sha256(b"sample translated chapter").hexdigest(),
        "amount_xlm": "0.1000000",
        "seller": seller.public_key,
        "buyer": buyer.public_key,
        "network": "stellar-testnet",
    }
    tx_hash = pay_with_receipt(buyer.secret, seller.public_key, "0.1", receipt)
    proof = verify(tx_hash, receipt, seller.public_key, "0.1")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "receipt.json").write_text(json.dumps(receipt, indent=2))
    (out_dir / "proof.json").write_text(json.dumps(proof, indent=2))
    # Secrets stay local and out of git; testnet only, worth nothing.
    (out_dir / ".env.local").write_text(
        f"SELLER_SECRET={seller.secret}\nBUYER_SECRET={buyer.secret}\n")
    return proof

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("command", choices=["demo", "verify"])
    ap.add_argument("--out", default=".")
    ap.add_argument("--tx"); ap.add_argument("--receipt")
    a = ap.parse_args()
    if a.command == "demo":
        print(json.dumps(demo(Path(a.out)), indent=2))
    else:
        r = json.loads(Path(a.receipt).read_text())
        print(json.dumps(verify(a.tx, r, r["seller"], r["amount_xlm"]), indent=2))
