# Plan-ticket-gate playbook

Per-ticket overlay beside the wiki plan documents. Generalized lessons only; ticket-specific facts stay in the plan and its issues.

## 2026-11-24, issue #149 (Rust Model migration design), 88 -> 98 over 2 iterations

- **Label every repo-state premise, including capability and "nothing in flight" claims.** The premise rule is not satisfied by labelling only the table of verified current-state facts. Sentences such as "the editor cannot save config overrides", "the repo does not have a GDScript art tool" and "no implementation is in flight" each need MEASURED with the command or `file:line`, or an explicit UNVERIFIED. Three iteration-2 findings were all this same shape: an assertion outside the labelled section.
- **A capability claim can be half true.** "The editor cannot save config overrides" looked false only after grepping: `set_config_value` is called for narrow seeding and path storage, but there is no arbitrary override UI. State what was measured and mark the unverified remainder, rather than flipping the assertion.
- **Give every plan item a reverse trace to the ticket.** A ticket-sentence-to-section table is not enough: steps named only in a ledger (config keys, final verification, a tool mode) are invisible to the minimality check until each maps back to a ticket sentence.
- **Name one ledger.** Saying both "copy this ledger into a plan document" and "the checkpoint is the single resume point" creates two sources of truth. The plan section holds the ledger; the checkpoint holds a checklist and a pointer.
- **A mutation protocol needs a scope guard.** Require a recorded green baseline on the unmodified tree and confirmation that the test file is unchanged before trusting a mutant; a `sed` that also edits the assertion is a false survivor (shared lesson `01M78AZ46E9J15RZC9NC2P4S01`).
- **Provenance wording must match what was actually run.** "Not searched" cannot sit beside the command that was run. If the lookups resolved nothing, say "no PRs exist" and name them; also name every source class not searched, with the reason.
