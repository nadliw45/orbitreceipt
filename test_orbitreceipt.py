import base64, hashlib, unittest
from orbitreceipt import _memo_bytes, canonical_receipt, receipt_hash

R = {"service": "translation", "amount_xlm": "0.1000000", "seller": "GABC"}

class TestReceipt(unittest.TestCase):
    def test_hash_is_sha256_of_canonical_json(self):
        self.assertEqual(receipt_hash(R), hashlib.sha256(canonical_receipt(R)).digest())
        self.assertEqual(len(receipt_hash(R)), 32)  # fits Stellar MemoHash
    def test_key_order_does_not_change_hash(self):
        shuffled = dict(reversed(list(R.items())))
        self.assertEqual(receipt_hash(R), receipt_hash(shuffled))
    def test_tampered_amount_changes_hash(self):
        self.assertNotEqual(receipt_hash(R), receipt_hash({**R, "amount_xlm": "9.9"}))
    def test_tampered_deliverable_changes_hash(self):
        a = {**R, "deliverable_sha256": "aa" * 32}
        b = {**R, "deliverable_sha256": "bb" * 32}
        self.assertNotEqual(receipt_hash(a), receipt_hash(b))

    def test_horizon_base64_memo_decodes_to_hash(self):
        h = receipt_hash(R)
        self.assertEqual(_memo_bytes(base64.b64encode(h).decode()), h)
        self.assertEqual(_memo_bytes(h.hex()), h)
        self.assertEqual(_memo_bytes("not a memo!!"), b"")

if __name__ == "__main__":
    unittest.main()
