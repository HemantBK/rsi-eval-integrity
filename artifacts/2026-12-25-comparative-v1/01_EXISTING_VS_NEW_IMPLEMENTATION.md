# Scope and provenance

This branch extends the published real-data-validation-v1 commit c46252f0e08ad59f290ba1622a6397f0da54f351. All inherited files are unchanged.

Reused validation/design, history, annotation, ledger and oracle, R9 controls.paired and select, stock structural checks in the original exercise, existing V3 repair tests and original controller accounting. New pilot/core.py proposes a typed-by-adapter JSON contract, checks source, claim and receipt consistency, split separation and executable truth. This is a new narrow comparison gate, separate from the integrated Range Registry. New stock and triangle adapters, a frozen specification, comparative runner and guarded tranche code are in pilot/. See SHA256SUMS for the public evidence and the branch diff for implementation changes. The external diagnostic source is excluded.

The live path is unvalidated. It requires the original project gate, owner operation, independent review and private evidence outside the implementation. The offline test exercises the tranche with the original Ledger and simulated responses. It does not exercise a real account or successful live grant. Existing paid code, provider and launcher are external dependencies. Legacy single-pass replay and V6/V6.1 data are excluded from transfer.
