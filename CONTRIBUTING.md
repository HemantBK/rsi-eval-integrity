# Contributing evidence

An independent reproduction, an input on which this correction fails, or a stronger conventional baseline is more useful here than an extra metric. Start with a [reproduction report](.github/ISSUE_TEMPLATE/reproduction.md) or an [evaluation case](.github/ISSUE_TEMPLATE/counterexample.md).

1. State the decision and the exact public contract. Preserve the original input order and numerical precision.
2. Supply a minimal, redistributable example, a legitimate alternative, and a way of deriving the answer independently. Include a source revision, command and expected output.
3. Check the named decision setting and at least one boundary. Explain which original fields may change. Keep unsuccessful cases.
4. Run the [public checks](docs/reproduce.md) and identify any you could not run. A code review alone does not establish reproduction.

Do not post private traces, evaluator secrets, undisclosed test cases, copyrighted data without permission or account details. Describe only the category of a sensitive concern through an appropriate private reporting channel. Please wait for explicit terms for original project code before proposing a code contribution. See the [rights and sources note](THIRD_PARTY.md).
