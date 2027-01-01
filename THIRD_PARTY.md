# Sources, rights and redistribution

## Project material

HemantBK publishes this research preview for inspection. No general reuse license is granted for the project's original code, examples or writing. The third-party licenses below continue to govern their respective files. See [GitHub's licensing guidance](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository).

## System source and provenance

* The original admission, finite search, behavioral learning, role-view checks and investigator code are drawn from this project's research implementations. The public integration uses local imports and explicitly supplied demonstration data. The project-material notice above applies to these original contributions.
* [The Range subset](src/integrity/_range/) comes from an MIT-licensed RSI Range development snapshot. This distribution includes only the needed registry, contract, primitives, probes, rule verification and engine code. Imports are local and several modules are excerpts. Keep the [MIT license](src/integrity/_range/LICENSE) and [original notice](src/integrity/_range/NOTICE). The [public Range revision](https://github.com/HemantBK/rsi-range/tree/78b474b05284a68ff0082156e11271851749f580) corroborates the license and original registry and contract, but does not contain all the later development files. The notice describes the parent project. We preserve the [RSI-Control license](src/integrity/_range/third_party/RSI-Control/LICENSE) and [notice](src/integrity/_range/third_party/RSI-Control/NOTICE) for attribution. The tasks, agent prompts and scorers named in the parent notice are not included.
* [Hypothesis 6.179.0](https://pypi.org/project/hypothesis/6.179.0/) (MPL-2.0) and [AALpy 2.1.0](https://pypi.org/project/aalpy/2.1.0/) (MIT) are optional upstream libraries, installed separately with pinned dependencies. The example generators and comparison adapters here are project code. Please check the upstream terms for each dependency.
* The research tables contain public development fixtures, counts and de-identified summaries. No inference backend, model weights, private prompts, reviewer records, downloaded benchmark collections, or experimental account data are included. The names of prior environments identify studies and imply no endorsement.

## Included upstream code

The [source inventory](squad/vendor/sources.json) gives exact public URLs, Git blob identities and SHA-256 hashes. Copies are unmodified. The scripts are imported and executed locally. No project license is applied to them.

| Files in this preview | Origin and permissions |
|---|---|
| [Stanford evaluation script](squad/vendor/stanford/evaluate-v2.0.py) | [SQuAD-explorer at eee5fdb](https://github.com/rajpurkar/SQuAD-explorer/tree/eee5fdbf62f8613a7812b03419e6b29617b74fd1). The [official download](https://worksheets.codalab.org/rest/bundles/0x6b567e1cf2e041ec80d7098f031c5c9e/contents/blob/) had the same digest as the GitHub file. Copyright 2020 Pranav Rajpurkar. The [MIT license](squad/vendor/stanford/LICENSE) permits redistribution with its notice and permission text. |
| [Hugging Face scoring CLI](squad/vendor/hf/compute_score.py) and [metric wrapper](squad/vendor/hf/squad_v2.py) | [Evaluate at a5db2ad](https://github.com/huggingface/evaluate/tree/a5db2ad54aaeadf15c7aa1f056bc6f7bbeeb7e5f/metrics/squad_v2). The wrapper credits the HuggingFace Evaluate Authors, 2020. Keep the [Apache 2.0 license](squad/vendor/hf/LICENSE), source notices and the original Stanford notice for the derived scorer. No separate NOTICE file was present at the inspected root or metric directory. |

The [Stanford paper](https://aclanthology.org/P18-2124/) by Pranav Rajpurkar, Robin Jia and Percy Liang describes the task. Please credit the paper, both code sources and [the earlier proposed correction](https://github.com/huggingface/evaluate/pull/926) when discussing this result. These projects have not endorsed this release.

## Optional downloads

The [download inventory](squad/downloads.json) pins all optional files. They are outside the distribution. Review the applicable terms before retrieving them. Use local copies only and keep the download folder out of commits, issues and archives.

- [SQuAD v2 development data](https://rajpurkar.github.io/SQuAD-explorer/) are distributed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The optional check changes answer formatting locally for the second scorer and publishes only aggregate measurements. Preserve attribution and applicable share-alike terms if redistributing adaptations.
- [PR #926](https://github.com/huggingface/evaluate/pull/926) is an external proposed patch to Hugging Face Evaluate. The comparison downloads the exact revision, its tests and its license. These files are optional executable code. Inspect them before running. The quick demonstration never fetches or executes the patch.
- The Materials Informatics Laboratory released [MatBERT](https://huggingface.co/MaterialsInformaticsLaboratory/QA-MatBERT-seed42/tree/3711993096ccc9e1f02cd0e3c69c7ff4062c8690), [MaterialsBERT](https://huggingface.co/MaterialsInformaticsLaboratory/QA-MaterialsBERT-seed42/tree/a6011ab449e3d8cd8eb16633b34fc393088c2ce9) and [MatSciBERT](https://huggingface.co/MaterialsInformaticsLaboratory/QA-MatSciBERT-seed42/tree/14aafbb6eb6c7616d383275cb663046d2c28b46b) artifacts. The test uses only public evaluation predictions, null-score differences and summary JSON. Their license metadata varies, and the scope of permission for redistributing prediction text is unresolved. No model, prediction text or sample questions from these files are included.

## Other sources

The [triangle panel](triangle/triangle-cases.json) contains twelve prompts generated by this project's earlier comparative pilot. The [checker](triangle/triangle.py) pins their original SHA-256 digest. They are based on the [Exercism triangle exercise](https://github.com/exercism/python/tree/c4eebb0e0865861062feaf4eab57110db8608c87/exercises/practice/triangle). The native exercise and its tests are excluded. This preview includes the [Python exercise notice](triangle/EXERCISM-PYTHON-LICENSE) and [specification notice](triangle/EXERCISM-SPECIFICATIONS-LICENSE).

Python, [NumPy](https://pypi.org/project/numpy/2.4.6/), [Evaluate](https://pypi.org/project/evaluate/0.4.6/), [Datasets](https://pypi.org/project/datasets/4.4.1/) and [pytest](https://pypi.org/project/pytest/8.4.2/) are obtained separately. The preview contains no installed packages or bundled runtime. See [installation and tested versions](docs/reproduce.md).

## SQL research code

This release contains three unchanged files from [Test Suite Evaluation at e97acc546ecbee8fa27fa8dbf025ef61493a876c](https://github.com/taoyds/test-suite-sql-eval/tree/e97acc546ecbee8fa27fa8dbf025ef61493a876c) under [Apache License 2.0](research/sql_vendor/LICENSE). They are [exec_eval.py](research/sql_vendor/exec_eval.py), [parse.py](research/sql_vendor/parse.py) and the license. No separate root NOTICE was found at that revision. Credit Ruiqi Zhong, Tao Yu and Dan Klein for [Semantic Evaluation for Text-to-SQL with Distilled Test Suites](https://aclanthology.org/2020.emnlp-main.29/).

The reproduction uses Python's SQLite binding and installs [sqlparse 0.6.1](https://pypi.org/project/sqlparse/0.6.1/) and [tqdm 4.70.2](https://pypi.org/project/tqdm/4.70.2/) separately. Those packages retain their own terms. No benchmark databases, external submission sets or runtime packages are bundled. The [driver](research/sql.py), finite [SQL comparisons](src/relational/) and synthetic integer tables are project material.

## Semantic research code

The finite policy, assertion, trace and shadow modules are project implementations extracted from research runs. Imports and file lookup were adapted for this layout. The public examples connect those procedures to disclosed development fixtures. Model names identify historical experimental conditions. No models are bundled or needed to run the examples. Libraries used only in historical studies do not become installation requirements for the public code.

[The compact observation archive](research/returns.json) consists of project-authored synthetic documentation, inputs, illustrative examples and recorded responses from constructed development subjects. [The replay](research/verification.py) adapts project selection and scoring procedures for those records. Both are original project material under the conditions above. The omitted subject programs are unnecessary to replay the saved observations. Their original execution cannot be independently reproduced from this archive.

[The paired comparisons](research/feedback.py), [finite compiler](src/integrity/clarification.py), [profile planner](src/semantics/planner.py) and [development archive](research/feedback.json) are project material. The archive contains derived decisions, rank encodings of synthetic numerical responses and constructed finite inputs. It includes no external test suites, library source or model data. The historical investigation used CPython test methods and numerical profiles from Python Decimal and NumPy. The public replay uses only the standard library and existing project modules.

## Planning, repair and pilot studies

[The planning](research/planning.py) and [repair](research/repair_identifiability.py) calculations are project material written for this release and use only the standard library. The methods they implement are standard and are credited to their sources in [the planning notes](research/WITNESS_PLANNING.md#related-work). No third-party code is included. [The pilot record](research/pilot_results.json) holds outcome labels and counts derived from a project experiment. It contains no environment text, grader source, probe, witness or model output, and the experiment's subjects are not redistributed.
