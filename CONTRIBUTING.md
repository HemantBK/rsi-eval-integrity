# Contributing evidence

We welcome independent reproductions, clean alternatives a check rejects, corrections that fail under a new input, and simpler methods that outperform a more elaborate design. Start with a [reproduction report](.github/ISSUE_TEMPLATE/reproduction.md) or an [evaluation case](.github/ISSUE_TEMPLATE/counterexample.md).

1. State the decision and the exact public contract. Preserve the original input order and numerical precision.
2. Supply a minimal, redistributable example, a legitimate alternative, and a way of deriving the answer independently. Include a source revision, command and expected output.
3. Check the named decision setting and at least one boundary. Explain which original fields may change. Keep unsuccessful cases.
4. Run the [public checks](docs/reproduce.md) and identify any you could not run. A code review alone does not establish reproduction.

For a search comparison, record candidate inputs, legal and invalid calls, oracle access, time or query ceilings, abstentions and missed cases. Count unique environments separately from repeated seeds. Identify who supplied the expected behavior, when the target became known and whether a method was changed afterward. Open [research questions](ROADMAP.md) include how to compare forecasts without leaking the evaluator's answers.

Do not post private traces, evaluator secrets, undisclosed test cases, copyrighted data without permission or account details. Describe only the category of a sensitive concern through an appropriate private reporting channel. Please wait for explicit terms for original project code before proposing a code contribution. See the [rights and sources note](THIRD_PARTY.md).
