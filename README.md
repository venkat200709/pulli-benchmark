# Pulli benchmark

This repository holds the prompts, the runner and the results of the benchmark of Pulli, a tool that turns a request in plain English into AWS Terraform and checks it against the CIS AWS Foundations Benchmark.

## How it works

1. `batches/*/questions.jsonl` holds every question that a language model gets, word for word, with its settings.
2. The workflow `Answer` splits them over GitHub's runners, asks the model with Ollama on the processor, and writes `answers.jsonl` beside them. Each answer names the model's digest, the machine, the tokens, the seconds and the workflow run that made it.
3. Pulli reads the answers, checks the Terraform in its sandbox, and asks the next questions, such as repairs, in the next batch.

A question's ID is the hash of its text and settings, so an answer can never belong to a different question.

## The hosted model

`hosted/*/questions.jsonl` holds the questions for one larger model on a free hosted plan, in the format of that host. The workflow `Hosted` asks them one after the other, stops when the plan's limit for the day is reached, and goes on later. The key is a secret of this repository. It is not in any file, and no pull request can reach it.
