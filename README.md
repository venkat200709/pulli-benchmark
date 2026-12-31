# Pulli benchmark

This repository holds the prompts, the runner and the results of the benchmark of Pulli, a tool that turns a request in plain English into AWS Terraform and checks it against the CIS AWS Foundations Benchmark.

## The results

Finished on 30 December 2026. A run passes when the Terraform plans, every CIS check that applies to it holds, and everything asked for is there. Behind each share stands its 95 % interval.

### The second measurement, with Pulli 0.9.0

Pulli was improved because of the first measurement, so its prompts could not judge it again. 50 public prompts were drawn by chance before that work began, and nobody read them until every answer was in.

With `qwen2.5-coder:7b`, each prompt 3 times, finished on 2026-12-30, 1680 runs in [`results/qwen2.5-coder-7b-0.9.json`](results/qwen2.5-coder-7b-0.9.json):

| | 50 prompts from the public IaC-Eval data set, that nobody read before Pulli was measured | 40 prompts from the public IaC-Eval data set, used to improve Pulli | 50 prompts of our own, used to improve Pulli |
|---|---|---|---|
| The model alone | **5 %** (0 to 12) | **10 %** (2 to 19) | **5 %** (1 to 9) |
| The model, told to follow CIS | **2 %** (0 to 5) | **8 %** (1 to 18) | **7 %** (2 to 14) |
| Pulli's first draft | **19 %** (9 to 31) | **26 %** (13 to 40) | **87 %** (78 to 96) |
| What Pulli hands over | **35 %** (22 to 48) | **39 %** (25 to 53) | **99 %** (96 to 100) |

### The first measurement

With `qwen2.5-coder:7b`, each prompt 3 times, finished on 2026-12-29, 840 runs in [`results/qwen2.5-coder-7b.json`](results/qwen2.5-coder-7b.json):

| | 20 prompts of our own, kept aside while Pulli was improved | 30 prompts of our own, used to improve Pulli | 20 prompts from the public IaC-Eval data set |
|---|---|---|---|
| The model alone | **3 %** (0 to 8) | **6 %** (0 to 12) | **10 %** (0 to 25) |
| The model, told to follow CIS | **5 %** (0 to 10) | **9 %** (0 to 20) | **10 %** (0 to 25) |
| Pulli's first draft | **75 %** (55 to 95) | **86 %** (72 to 97) | **20 %** (5 to 40) |
| Pulli after its repairs | **75 %** (55 to 95) | **87 %** (73 to 97) | **20 %** (5 to 40) |

With `mimo-v2.6:9b`, asked not to think first, each prompt 3 times, finished on 2026-12-30, 840 runs in [`results/mimo-v2.6-9b.json`](results/mimo-v2.6-9b.json):

| | 20 prompts of our own, kept aside while Pulli was improved | 30 prompts of our own, used to improve Pulli | 20 prompts from the public IaC-Eval data set |
|---|---|---|---|
| The model alone | **0 %** (0 to 0) | **0 %** (0 to 0) | **3 %** (0 to 10) |
| The model, told to follow CIS | **0 %** (0 to 0) | **0 %** (0 to 0) | **0 %** (0 to 0) |
| Pulli's first draft | **60 %** (40 to 80) | **67 %** (50 to 82) | **20 %** (5 to 40) |
| Pulli after its repairs | **60 %** (40 to 80) | **70 %** (53 to 84) | **22 %** (5 to 40) |

With `openai/gpt-oss-120b`, asked to think only a little, each prompt once, finished on 2026-12-30, 80 runs in [`results/gpt-oss-120b.json`](results/gpt-oss-120b.json):

| | 20 prompts of our own, kept aside while Pulli was improved |
|---|---|
| The model alone | **20 %** (5 to 40) |
| The model, told to follow CIS | **20 %** (5 to 40) |
| Pulli's first draft | **70 %** (50 to 90) |
| Pulli after its repairs | **75 %** (55 to 90) |

The judge knows the controls that Pulli checks, and no others. The prompts of our own come from the people and the model that build Pulli, so the public prompts of [IaC-Eval](https://huggingface.co/datasets/autoiac-project/iac-eval) are there as well (CC BY 4.0, used as they are). `batches/016-more-room` is an extra check: answers that ran into the length limit, asked again with twice the room.

## How it works

1. `batches/*/questions.jsonl` holds every question that a language model gets, word for word, with its settings.
2. The workflow `Answer` splits them over GitHub's runners, asks the model with Ollama on the processor, and writes `answers.jsonl` beside them. Each answer names the model's digest, the machine, the tokens, the seconds and the workflow run that made it.
3. Pulli reads the answers, checks the Terraform in its sandbox, and asks the next questions, such as repairs, in the next batch.

The second measurement did all of this on the runners. `whole.json` names the commit of Pulli, into how many parts the prompts are split, and one group of prompts if not all are meant. The workflow `Whole` builds Pulli's sandbox from that commit, and each part asks the model, plans and checks, until no question is open. The questions and answers are kept in `batches` like all others, the judged runs in `whole`.

A question's ID is the hash of its text and settings, so an answer can never belong to a different question.

## The hosted model

`hosted/*/questions.jsonl` holds the questions for one larger model on a free hosted plan, in the format of that host. The workflow `Hosted` asks them one after the other, stops when the plan's limit for the day is reached, and goes on when it is started again. The key is a secret of this repository. It is not in any file, and no pull request can reach it.
