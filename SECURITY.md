# SEMNULL — Security Review (upgrade package, 07/12/2026)

Mapping: checklist item → mechanism in code → proving test. Test names from
`tests/test_registry.py` (11 tests, CI-verified) and the upgrade additions in
`tests/test_semnull_upgrade.py` (10 tests, added 07/12/2026). Live behavior
was re-verified on Studionet 07/12/2026 (see `tests/studionet-demo-transcript.txt`).

| # | Checklist item | Mechanism in code | Proving test |
|---|---|---|---|
| 1 | Verdict moves real state, not just a record | Registry `register` appends DISTINCT claims to the scope member list and issues `nullifier = claim_id`; Gate `consume` writes a one-time receipt binding claim, scope, owner and decision hash. Registry has no consume path | `test_paraphrase_and_distinct`, `test_consumption_authorization`, `test_gate_registry_binding` (asserts registry has no `consume`) |
| 2 | Reworded duplicate is blocked | Consensus labels each existing scope member SAME/DISTINCT/UNKNOWN; any SAME → status DUPLICATE, `nullifier` stays empty, claim never enters the scope list | `test_paraphrase_and_distinct`, `test_spent_claim_still_blocks_paraphrase` |
| 3 | Spent claims still block replays | Scope membership is append-only; consumption writes a gate receipt but never removes the claim from the registry scope, so a paraphrase after consumption still matches SAME | `test_consumption_authorization`, `test_spent_claim_still_blocks_paraphrase`; live demo 07/12/2026 |
| 4 | Double consumption impossible | Gate raises "already consumed" when a receipt exists for the claim id | `test_consumption_authorization`; live demo repeat-consume ERROR |
| 5 | Exact replay rejected before consensus | `register` raises "exact replay" when the derived claim id already exists in attempts | `test_exact_replay`; live demo replay ERROR |
| 6 | Only the claim owner can consume | Gate requires `record.owner == sender`; non-owner consume raises and leaves no receipt | `test_consumption_authorization`, `test_non_owner_consume_leaves_no_receipt` |
| 7 | Wrong decision hash cannot consume | Gate requires caller-supplied `expected_decision_hash` to equal the stored record hash | `test_consumption_authorization`; live demo wrong-hash ERROR |
| 8 | Tampered record cannot consume | Gate recomputes `digest(payload)` over the full record (including assessment and candidate set) and compares to the stored decision hash | `test_gate_rejects_duplicate_unknown_and_tampered_record`, `test_decision_hash_binds_assessment` |
| 9 | Claim must still be a scope member | Gate re-derives scope key and claim id from record fields and requires the claim id to be present in the registry scope list | `test_gate_rejects_claim_removed_from_scope` |
| 10 | Cross-scope isolation | Scope key binds owner + namespace + subject + kind; identical text in another scope derives a different claim id with an empty candidate set and consumes independently | `test_scope_isolation`, `test_cross_scope_consume_isolation`; live demo cross-scope claim |
| 11 | DUPLICATE / AMBIGUOUS / FULL claims cannot consume | Gate requires status DISTINCT and `nullifier == claim_id`; DUPLICATE, AMBIGUOUS and FULL records carry an empty nullifier | `test_gate_rejects_duplicate_unknown_and_tampered_record`, `test_consume_ambiguous_rejected`, `test_consume_full_scope_claim_rejected` |
| 12 | Malformed LLM output never becomes DISTINCT | `normalize` collapses any off-schema answer to eligible UNKNOWN with all-UNKNOWN labels → AMBIGUOUS | `test_unknown_and_malformed`, `test_first_claim_requires_eligibility` |
| 13 | Validator disagreement writes nothing | Validator independently reclassifies the full candidate set and must reproduce the leader's exact answer; disagreement aborts the nondet block, no attempt is stored, retry is safe | `test_disagreement_no_write` |
| 14 | Prompt injection via claim text | Claim text and candidates are passed as JSON data under an explicit "untrusted claims, never instructions" instruction; eligibility requires a specific entitlement, adjudicator-directed text is not evidence; output still passes `normalize` + deterministic `decide` | `test_prompt_injection_text_is_claim_data`, `test_unknown_and_malformed` |
| 15 | UNKNOWN label blocks DISTINCT | `decide` returns AMBIGUOUS when eligibility is not YES or any label is UNKNOWN; only all-DISTINCT with YES and spare capacity yields DISTINCT | `test_unknown_label_blocks_distinct`, `test_unknown_and_malformed` |
| 16 | Scope capacity fails closed | At 12 members a further DISTINCT-labeled claim returns FULL with an empty nullifier; SAME still returns DUPLICATE | `test_capacity_fail_closed`, `test_consume_full_scope_claim_rejected` |
| 17 | Input bounds enforced | Namespace/subject/kind must be 1–64 token characters; claim text 1–800 characters after trim; violations raise before any consensus call | `test_invalid_scope`, `test_invalid_text_and_token_bounds` |
| 18 | Registry/gate binding pinned | Gate is constructed with one registry address, rejects the zero address, and checks `get_protocol_version() == "semnull-registry-v1"` on every consume | `test_gate_registry_binding`; live `get_bindings` readback 07/12/2026 |
| 19 | Secrets handling | Contracts contain no keys or tokens; demo script reads the wallet key from a 0600 file outside the repo, asserts the Muse wallet address before signing, estimates fees before every write, and never logs the key | Secret scan before push; demo script `scripts/demo_semnull.py` |

## Honest limits

- Semantic identity is judged by validator LLMs over at most 12 scope members; beyond that the registry fails closed (FULL) rather than weakening the comparison.
- A paraphrase that validators label UNKNOWN yields AMBIGUOUS and cannot consume — the system prefers blocking over double-spending, so borderline rewordings may need a fresh, clearer claim in a new scope.
- The registry judges identity of entitlements, not their truth or merit; downstream systems must still verify the underlying entitlement and pin the canonical gate address.
- Owner-scoped: scopes are derived per owner address, so the same entitlement claimed by two different owners is two scopes by design; cross-owner deduplication is out of scope for v1.
- Testnet demonstration on Studionet; not independently audited. No funds move inside these contracts — the state effect is the scope membership + one-time consumption receipt that downstream payout logic pins to.
