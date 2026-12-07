# SEMNULL — Semantic Nullifier Registry

Two standalone, composable GenLayer Intelligent Contracts for scoped, semantic replay protection. Two differently worded claims can refer to the same entitlement even when their byte hashes differ.

**V1 · GenLayer Studionet · Two composable contracts · 21 passing mock tests**

SEMNULL brings semantic replay protection to on-chain workflows: consensus distinguishes reworded claims from genuinely different claims, while a deterministic consumption gate enforces one-time use of accepted nullifiers.

## Live Studionet deployments and evidence

| Contract | Address / Open in Studio |
|---|---|
| SemanticNullifierRegistry | [`0x69fdB5FDD9B276A5662460C258E1d519EFE10962`](https://studio.genlayer.com/?import-contract=0x69fdB5FDD9B276A5662460C258E1d519EFE10962) |
| NullifierConsumptionGate | [`0xD2E746159CE86885Fb7a7F65f0dAaF639E565F98`](https://studio.genlayer.com/?import-contract=0xD2E746159CE86885Fb7a7F65f0dAaF639E565F98) |

| Test | Observed result | Transaction hash |
|---|---|---|
| Original claim | FINALIZED SUCCESS — DISTINCT (state readback) | `0x2b3f9ae7cc3aea73c46caebe14d1656baa2b538200ab1d490b9fc5c3d6c56e80` |
| Reworded claim | FINALIZED SUCCESS — SAME (consensus) | `0x997e8aeacbfbd82534e2a83ffb6bb801f6d497980fee08aa828ad757573e8c0e` |
| Different item | FINALIZED SUCCESS — DISTINCT (consensus) | `0xc746542cd6bff267b6490567e277e3b2b55c5239c7f2264c8475f7a7b70a7339` |
| Ambiguous claim | FINALIZED SUCCESS — UNKNOWN eligibility and labels (consensus) | `0x77ef4b9aa982349fc31b586001c8417562f69667deb62c0fb60d776c552f831f` |
| Consume original | FINALIZED SUCCESS — receipt returned | `0xeeb74b9465d34af4806926b881049eed68bf78445ad18eb117d0bc2ce7439efb` |
| Repeat consumption | FINALIZED ERROR — already consumed (expected rejection) | `0x82d5e9f21769cb0b59f55d05bb0e469b84934ea6010790eccac52e187a4163e8` |

The gate binding readback matches the deployed registry. The original DISTINCT claim and consumption receipt share the same nullifier, scope, owner and decision hash.

| Evidence field | Value |
|---|---|
| Nullifier | `c830b7a7fcbbb8d4c40d15d2be3d3ee1ef618292daeef489a2112112e8f87c3e` |
| Decision hash | `04ce0d7f09a061388aeef99bb49d9511848629114b9d113b38a96fdb7d99a894` |
| Consumption receipt hash | `a711906712144a5935299ffed0c3cd50cf1fec4e78b0c643e3d75651c37d2ef8` |

**Verification:** Six finalized writes plus binding and receipt readbacks matched the expected outcomes of the eight-step demo. Consensus labels and state readbacks are identified separately above. Source: operator-recorded Studio logs, December 3, 2026. [CI — 11 mock tests](https://github.com/bearbaba/SEMNULL/actions/runs/47005820532).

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

Deploy [contracts/SemanticNullifierRegistry.py](contracts/SemanticNullifierRegistry.py) in [GenLayer Studio](https://studio.genlayer.com/), no constructor arguments. Then deploy [contracts/NullifierConsumptionGate.py](contracts/NullifierConsumptionGate.py) with the finalized registry address as `registry_address`. Verify the gate's `get_bindings()`. Use a single test wallet for these writes. The following test vectors reproduce the demonstration and include a scope-isolation example.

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

## Upgrade evidence — 07/12/2026

Fresh Studionet demo on the live deployment (Muse wallet `0x5ca25dEE4373049BC99767Ea64644FC97a2b9CF0`, scope namespace `semnull-demo-20261207`, kind `milestone-payment`). Full transcript with readbacks: [tests/studionet-demo-transcript.txt](tests/studionet-demo-transcript.txt). Demo video: [video/semnull-demo.mp4](video/semnull-demo.mp4) (Muse TTS narration, real explorer frames). Security mapping: [SECURITY.md](SECURITY.md). Submission package: [SUBMISSION.md](SUBMISSION.md).

| Step | Result | Transaction hash |
|---|---|---|
| Register A (500 USDC, milestone 2) | DISTINCT — nullifier issued | `0xeb8dd2de1f757f5cbb1ed337f0dfdf4bece0d78b2efabe1d1632c4a246b7763c` |
| Consume A, wrong decision hash | Rejected — no receipt written | `0x315195afb51ecef13187ab74b4fc56cae9f8e8614b92af7c1f195f1311c77410` |
| Consume A | Receipt `355a54a1…3906` | `0x144cb6590d08d01c6d321140c5bd7917fa2e9018142bde428dd9a56f02e55cd0` |
| Register B (reworded A) | DUPLICATE — SAME vs spent claim A | `0x9c6ff815a1043c09e043495a3e841ebb71df3b987aeed363e3e1142e0df0be6c` |
| Consume B | Rejected — no receipt written | `0xb426ba7b3ddf68a2b32d8d0675e0b85c1e1f410b8a851c308294eb9c7fe9160e` |
| Register C (750 USDC, milestone 3) | DISTINCT | `0xd162a59e64073663308150c61d35eb649f413fcb7618b4b3ceaa338a5307c340` |
| Consume C | Receipt `98d42e6f…0857` | `0xd53501092fb07d1caf9f021e219d4a0bc5b63bede3cb29dc3b73f0772b997fbd` |
| Consume A again | Rejected — receipt unchanged | `0x64bbd147f08f041f06c5d43a7594bde7d4135939d684868a3941e86cf7f0d965` |
| Exact replay of A | Rejected — scope unchanged | `0x8f197d2b8db19db6b00f77dfd372df47fc1f2182928c4b39a1d6c882faac94ff` |
| Register A text, subject `grant-2027` | DISTINCT — cross-scope isolation | `0x97bef9092aed9e881b613b37c95d442f4384779f531475df0534f709dfd6cde9` |
| Consume cross-scope claim | Receipt `bc89f375…499c` | `0x525a13f48c316cc09b02420a0420e3a84c6c2be44c76430b41734b2091c30d8e` |

Rejections are proven by post-finalization state readbacks in the transcript. Test suite expanded to **21 tests** (10 upgrade tests: cross-scope consume isolation, FULL-scope consumption rejection, prompt-injection claim text, scope-membership binding, decision-hash binding, input bounds, UNKNOWN-label blocking, spent-claim candidate memory, AMBIGUOUS consumption, non-owner consumption) — [CI run 47801455216](https://github.com/bearbaba/SEMNULL/actions/runs/47801455216) success. `genvm-lint check` clean on both contracts (Registry 6 methods, Gate 3 methods), verified 07/12/2026. Explorer screenshots in [screenshots/](screenshots/).
