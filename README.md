# OpenGateLLM × NeoMundi

[Français](README_FR.md) · [Use cases](docs/USE_CASE_DRAFT.md) · [Experiment results](docs/EXPERIMENTATION_MATRIX.md) · [Limitations](LIMITATIONS.md)

**OpenGateLLM routes requests to models. NeoMundi helps document what happened and identify answers that need review.** NeoMundi tested the open-source gateway on a self-hosted instance using synthetic questions. The institutional Albert API service was outside the scope of these NeoMundi-run tests.

## Two ways to measure

| Mode | What it provides |
| --- | --- |
| **Read-only connector** | Reads metadata for completed requests from the PostgreSQL `usage` table after execution. Routing, token counts and latency can be associated with a NeoMundi observation. The E2 qualification submitted five real observations and retrieved all five from the measurement API. |
| **Content test harness** | A separate script collects synthetic prompts and responses. NeoMundi evaluates the responses and flags claims for review. With a reference document, the evaluator can quote claims in the answer that the document does not support. |

[E2 qualification record](evidence/e2_qualification_20261224T140600Z.json) · [Architecture](docs/ARCHITECTURE_DECISION.md)

## Four tested use cases

| Question | What the test showed |
| --- | --- |
| **RSA welfare benefits · Which documents are required?** | Six of eight answers to an identical question were flagged. Reading the responses confirmed that three answers cited different form numbers for the same form. [Data](experiments/20261224_stability/) |
| **France Travail · What is someone entitled to?** | Thirty answers across five synthetic situations. Six answers to the question on working while receiving benefits gave conflicting guidance, including an answer that said payments would stop completely. [Data](experiments/20261224_france_travail/) |
| **Income tax · Is a claim supported by the reference?** | All 30 answers were flagged. In a withholding case, the document evaluator isolated a date and a decree citation that the supplied source did not support. [Data](experiments/20261225_impots/) |
| **Health reimbursement · Is the explanation consistent?** | All 30 answers were flagged. One answer on daily sick-leave benefits gave three inconsistent caps. Some grounding results were partial. [Data](experiments/20261225_sante/) |

## What NeoMundi improves

On a France Travail answer already identified as problematic, the generic evaluator returned a factuality score. With a reference document, the document evaluator identified **ten unsupported claims**, with excerpts a reviewer could check. This demonstrates more specific diagnosis. The experiment did not evaluate a correction to the model’s answers. [Comparison with and without a reference](docs/EXPERIMENTATION_MATRIX.md#7-activating-cohere-document-grounding--sharper-cited-detection)

A flag is a prompt for review. These bounded tests document one model and one test instance. Response text is collected by the separate test harness. The `usage` connector reads available metadata only. [Scope and limitations](LIMITATIONS.md)

## Try the connector

Use Python 3.12 or 3.13. Install the experimental package from this repository.

```bash
python -m pip install git+https://github.com/neomundi-io/neomundi-opengatellm-connector.git
```

[Offline example](examples/01_dry_run.py) · [Quickstart notebook](notebooks/quickstart.ipynb) · [Connector catalogue](https://github.com/neomundi-io/neomundi-integrations/blob/main/CATALOG.md#opengatellm)

For live calls, configure a read-only PostgreSQL role, a persistent cursor and your NeoMundi credentials. Each submitted observation is a billable measurement. [Configuration and qualification](docs/QUALIFICATION_PLAN.md)

[Apache-2.0 license](LICENSE).
