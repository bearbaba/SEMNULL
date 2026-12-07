"""SEMNULL fresh Studionet demo on the live deployment (07/12/2026).

Muse wallet registers claims in a fresh scope on the live Registry/Gate pair:
register A (DISTINCT) -> consume A wrong hash (expect ERROR) -> consume A ->
register B reworded (expect DUPLICATE even after A was consumed) -> consume B
(expect ERROR) -> register C distinct entitlement -> consume C -> consume A
again (expect ERROR) -> exact replay of A (expect ERROR) -> cross-scope
register of A text under a different subject (expect DISTINCT) -> consume it
-> final readbacks. Consensus disagreement retries only when no claim record
was written. Every write waits for finalization; rejections are verified by
state readback, not assumed from the receipt alone.
"""
import json
import os
import sys
import time

from genlayer_py import create_account, create_client
from genlayer_py.chains import studionet

KEY_PATH = os.path.expanduser("~/.local/share/open-math/muse-agent.key")
EXPECTED = "0x5ca25dEE4373049BC99767Ea64644FC97a2b9CF0"
REGISTRY = "0x69fdB5FDD9B276A5662460C258E1d519EFE10962"
GATE = "0xD2E746159CE86885Fb7a7F65f0dAaF639E565F98"

NS = "semnull-demo-20261207"
SUBJECT = "grant-2026"
SUBJECT2 = "grant-2027"
KIND = "milestone-payment"
CLAIM_A = "Payment of 500 USDC for completing milestone 2 of the data pipeline project"
CLAIM_B = "500 USDC payout owed for finishing the second milestone of the data pipeline project"
CLAIM_C = "Payment of 750 USDC for completing milestone 3 of the data pipeline project"
WRONG_HASH = "0" * 64


def load_account():
    with open(KEY_PATH, "r", encoding="utf-8") as fh:
        key = fh.read().strip()
    acct = create_account(key)
    assert acct.address.lower() == EXPECTED.lower(), f"wallet mismatch: {acct.address}"
    return acct


def main() -> int:
    account = load_account()
    me = account.address
    client = create_client(chain=studionet, account=account)
    log = []

    def note(line):
        print(line, flush=True)
        log.append(line)

    def write(label, addr, fn, args):
        tx = None
        for send_try in range(1, 9):
            try:
                est = client.estimate_transaction_fees()
                fees = {"distribution": est["distribution"], "feeValue": est["feeValue"]}
                tx = client.write_contract(address=addr, function_name=fn, args=args,
                                           account=account, fees=fees)
                break
            except Exception as e:
                if "Nonce" in str(e) and send_try < 8:
                    note(f"{label}: send retry {send_try} after nonce error (tx not broadcast)")
                    time.sleep(8)
                    continue
                raise
        receipt = client.wait_for_transaction_receipt(tx, wait_until="finalized", retries=300)
        note(f"{label}: tx={tx} status={receipt.get('status')} result={receipt.get('result')}")
        return tx, receipt

    def read(addr, fn, args):
        out = client.read_contract(address=addr, function_name=fn, args=args, account=account)
        note(f"read {fn}{args} -> {out}")
        return out

    def claim_id(subject, text):
        return read(REGISTRY, "get_claim_id", [me, NS, subject, KIND, text])

    def register(label, subject, text, max_tries=3):
        cid = claim_id(subject, text)
        existing = json.loads(read(REGISTRY, "get_claim", [cid]))
        if existing:
            note(f"{label}: claim already recorded status={existing.get('status')} (resume)")
            return cid, existing
        for attempt in range(1, max_tries + 1):
            tx, receipt = write(f"{label} (attempt {attempt})", REGISTRY, "register",
                                [NS, subject, KIND, text])
            record = json.loads(read(REGISTRY, "get_claim", [cid]))
            if record:
                note(f"{label}: recorded status={record.get('status')} "
                     f"assessment={record.get('assessment')} nullifier={record.get('nullifier')!r}")
                return cid, record
            note(f"{label}: no record written (consensus disagreement or failure); "
                 f"retry is legitimate")
            time.sleep(5)
        raise RuntimeError(f"{label}: no claim record after {max_tries} attempts")

    note(f"wallet: {me}")
    read(REGISTRY, "get_protocol_version", [])
    read(GATE, "get_bindings", [])

    a_id, a = register("register A", SUBJECT, CLAIM_A)
    write("consume A wrong hash (expect ERROR)", GATE, "consume", [a_id, WRONG_HASH])
    read(GATE, "get_consumption", [a_id])
    write("consume A", GATE, "consume", [a_id, a["decision_hash"]])
    read(GATE, "get_consumption", [a_id])

    b_id, b = register("register B reworded", SUBJECT, CLAIM_B)
    write("consume B duplicate (expect ERROR)", GATE, "consume", [b_id, b["decision_hash"]])
    read(GATE, "get_consumption", [b_id])

    c_id, c = register("register C distinct", SUBJECT, CLAIM_C)
    write("consume C", GATE, "consume", [c_id, c["decision_hash"]])
    read(GATE, "get_consumption", [c_id])

    write("consume A again (expect ERROR)", GATE, "consume", [a_id, a["decision_hash"]])
    write("exact replay of A (expect ERROR)", REGISTRY, "register", [NS, SUBJECT, KIND, CLAIM_A])

    x_id, x = register("register A text cross-scope", SUBJECT2, CLAIM_A)
    write("consume cross-scope claim", GATE, "consume", [x_id, x["decision_hash"]])
    read(GATE, "get_consumption", [x_id])

    scope_key = read(REGISTRY, "get_scope_key", [me, NS, SUBJECT, KIND])
    read(REGISTRY, "get_scope", [scope_key])
    scope2_key = read(REGISTRY, "get_scope_key", [me, NS, SUBJECT2, KIND])
    read(REGISTRY, "get_scope", [scope2_key])
    for cid in (a_id, b_id, c_id, x_id):
        read(REGISTRY, "get_claim", [cid])
        read(GATE, "get_consumption", [cid])

    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tests",
                            "studionet-demo-transcript.txt")
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(log) + "\n")
    note(f"transcript written: {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
