---
title: "Running local agents"
description: "When the agent runs on your own hardware: local models and when they're actually enough, small models for narrow jobs, sandboxing what you run, and the privacy and cost case for keeping it off someone else's cloud."
status: planned
pubDatetime: 2026-06-30T08:00:00.000Z
---

Not everything needs a frontier model on someone else's servers. There's a real
and growing case for running agents locally: privacy, cost, latency, and not
handing your codebase and context to a third party by default.

This series is the practical version of that argument — not "local is morally
better," but *where local actually holds up*, where it doesn't, and how to run it
safely when it does.

<!-- DRAFT chapter list (Claude, 2026-12-02), from the sequence agreed with Luisa: she rewrites it in her voice before this page goes live. The intro above is from June and may need a pass too. -->

Planned chapters:

1. **Which open-weight model to run?** Start at the top, then step down: the
   three numbers (memory, speed, quality) that decide it.
2. **Will it fit?** Working out the memory for a real model, Amazon's Ergo,
   before looking at the answer.
3. **Quantization** — the two dials: fitting one user on smaller hardware, or
   serving many users on the same hardware.
4. **Evals** — scoring the model *and* the harness on your own test set.
5. **How to try them** — on a laptop, through a hosted API, or on your own
   server, and why the inference server matters.
6. **The harness** — which agent loops work with open models, and sandboxing
   what you run, so "local" doesn't mean "unguarded".

A roadmap, not a backlog yet. Chapters land as I write them.
