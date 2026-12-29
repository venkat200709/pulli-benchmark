# Pulli benchmark

This repository holds the prompts, the runner and the results of the benchmark of Pulli, a tool that turns a request in plain English into AWS Terraform and checks it against the CIS AWS Foundations Benchmark. Pulli is the course project of N. Venkatesan and Neethivendhan.T at Chennai Institute of Technology.

## How it works

1. `batches/*/questions.jsonl` holds every question that a language model gets, word for word, with its settings.
2. The workflow `Answer` splits them over GitHub's runners, asks the model with Ollama on the processor, and writes `answers.jsonl` beside them. Each answer names the model's digest, the machine, the tokens, the seconds and the workflow run that made it.
3. Pulli reads the answers, checks the Terraform in its sandbox, and asks the next questions, such as repairs, in the next batch.

A question's ID is the hash of its text and settings, so an answer can never belong to a different question.
