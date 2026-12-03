# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
from genlayer import *
import json
import hashlib

def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)

def digest(value):
    return hashlib.sha256(encode(value).encode("utf-8")).hexdigest()

@gl.contract_interface
class RegistryAPI:
    class View:
        def get_protocol_version(self) -> str: ...
        def get_claim(self, claim_id: str) -> str: ...
        def get_scope(self, key: str) -> str: ...
    class Write:
        pass

class NullifierConsumptionGate(gl.Contract):
    registry: Address
    receipts: TreeMap[str, str]

    def __init__(self, registry_address: str):
        self.registry = Address(registry_address)
        if self.registry.as_hex.lower() == "0x" + "0" * 40:
            raise Exception("nonzero registry required")

    @gl.public.view
    def get_bindings(self) -> str:
        return encode({"registry": self.registry.as_hex.lower(), "version": "semnull-gate-v1"})

    @gl.public.view
    def get_consumption(self, claim_id: str) -> str:
        return self.receipts.get(claim_id, "{}")

    @gl.public.write
    def consume(self, claim_id: str, expected_decision_hash: str) -> None:
        if claim_id in self.receipts:
            raise Exception("already consumed")
        api = RegistryAPI(self.registry).view()
        if api.get_protocol_version() != "semnull-registry-v1":
            raise Exception("incompatible registry")
        record = json.loads(api.get_claim(claim_id))
        owner = gl.message.sender_address.as_hex.lower()
        if (record.get("version") != "semnull-registry-v1"
                or record.get("claim_id") != claim_id
                or record.get("nullifier") != claim_id
                or record.get("status") != "DISTINCT"
                or record.get("owner") != owner
                or record.get("decision_hash") != expected_decision_hash):
            raise Exception("authorized distinct claim required")
        payload = dict(record)
        if payload.pop("decision_hash", None) != digest(payload):
            raise Exception("invalid decision digest")
        scope = digest(["semnull:v1:scope", owner, record["namespace"], record["subject"], record["kind"]])
        if (record.get("scope_key") != scope
                or claim_id != digest(["semnull:v1:claim", scope, record["text"]])
                or claim_id not in json.loads(api.get_scope(scope))):
            raise Exception("invalid claim binding")
        receipt = {"version": "semnull-gate-v1", "registry": self.registry.as_hex.lower(),
                   "nullifier": claim_id, "scope_key": scope, "owner": owner,
                   "decision_hash": expected_decision_hash}
        receipt["receipt_hash"] = digest(receipt)
        self.receipts[claim_id] = encode(receipt)
