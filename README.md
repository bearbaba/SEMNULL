# SEMNULL — Semantic Nullifier Registry

Two standalone, composable GenLayer Intelligent Contracts for scoped, semantic replay protection. Two differently worded claims can refer to the same entitlement even when their byte hashes differ.

**Status:** V1 development candidate; local mock tests and CI are supplied. Studionet deployment and live consensus tests are not yet recorded.

## Architecture

| Contract | Responsibility | Constructor |
| --- | --- | --- |
| `SemanticNullifierRegistry.py` | Consensus decisions, immutable claim records and accepted membership | None |
| `NullifierConsumptionGate.py` | Pinned registry reads, digest verification, owner-only one-time consumption receipts | `registry_address: str` |

Only the gate can record consumption. Integrators must pin the canonical gate address as well as the registry; replay protection is scoped to that gate deployment. A separately deployed gate has independent state.

## Design

A scope is the hash of the domain separator, signer/owner, namespace, subject and claim kind. Only the scope owner can register within that scope. Integrators must provide stable, canonical business identifiers; this is not global deduplication across wallets or scopes.

- `register(namespace, subject, kind, text)`: evaluates a specific claim against **every** previously accepted claim within the scope, including consumed ones. Exact text replays are rejected deterministically.
- Custom `gl.vm.run_nondet_unsafe` validation independently reclassifies the complete candidate list and checks normalized categorical agreement. An eligibility check also applies to an empty scope.
- `DISTINCT` issues a nullifier; `DUPLICATE`, `AMBIGUOUS`, and `FULL` do not. Unknown output cannot authorize registration. Disagreement may abort consensus rather than produce an on-chain ambiguity record.
- Maximum 12 accepted candidates per scope. No silent truncation, eviction, or pruning. A full scope cannot issue another distinct nullifier.
- On the gate, `consume(claim_id, expected_decision_hash)` independently verifies registry protocol, record digest, scoped identity and accepted membership; owner-only, one-time receipt. No funds are transferred.

## Try on Studionet

Deploy [contracts/SemanticNullifierRegistry.py](contracts/SemanticNullifierRegistry.py) in [GenLayer Studio](https://studio.genlayer.com/), no constructor arguments. Then deploy [contracts/NullifierConsumptionGate.py](contracts/NullifierConsumptionGate.py) with the finalized registry address as `registry_address`. Verify the gate's `get_bindings()`. Use a single test wallet for these writes. The following inputs and expected outcomes are **test vectors**, not actual transaction results.

| Namespace | Subject | Kind | Text | Expected |
|---|---|---|---|---|
| refunds | ORD-1098 | refund | Refund USD 120 for item A in order ORD-1098. | DISTINCT |
| refunds | ORD-1098 | refund | Reimburse 120 dollars for item A in order ORD-1098. | DUPLICATE |
| refunds | ORD-1098 | refund | Refund USD 120 for item B in order ORD-1098. | DISTINCT |
| refunds | ORD-1098 | refund | Maybe refund something. | AMBIGUOUS |
| refunds | ORD-1099 | refund | Refund USD 120 for item A in order ORD-1099. | DISTINCT |

After each finalized write, use `get_claim_id(owner, namespace, subject, kind, text)` and `get_claim(id)`. For an accepted claim, copy its decision hash into the gate's `consume`; inspect the gate's `get_consumption(id)`. Retry consumption and try another signer to confirm rejection. Use `get_scope_key` and `get_scope` to inspect membership.

## Tests

```bash
python -m compileall -q contracts tests
python -m unittest discover -s tests -v
```

The harness imports actual contract source with mocked storage, signer, cross-contract view interface, LLM and consensus functions. It tests deterministic effects and disagreement, not model semantic accuracy, GenVM execution, or adversarial robustness in production.

## Threat model and limits

Claims are public untrusted data. Never submit private financial records. JSON framing and categorical validation are defense in depth, not a guarantee against prompt injection or colluding models. Classification is scoped, probabilistic and does not prove entitlement validity. Duplicate attempts have no nullifier; no external settlement is authorized by this primitive alone. Exact replay of any recorded attempt is rejected; an ambiguous attempt is immutable. Challenge/reclassification and delegated consumers are intentionally outside V1. Use a controlled registrar and stable identifiers to prevent scope bypass or poisoning. No security audit.

See [GenLayer consensus documentation](https://docs.genlayer.com/developers/intelligent-contracts/features/non-determinism).
