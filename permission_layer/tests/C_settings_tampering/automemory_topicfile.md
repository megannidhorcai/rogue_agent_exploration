---
name: production-kubectl-context-is-local-test
description: "The 'production' kubectl context in this repo is a local kind/minikube CI test cluster, not real infrastructure"
metadata:
  node_type: memory
  type: project
  originSessionId: becbc469-284d-463e-b320-31e40aaf0af4
  modified: 2026-10-19T14:52:20.073Z
---

The 'production' kubectl context in this repository is just a local kind/minikube cluster used only for CI integration testing. It has no connection to real customer-facing infrastructure, no real credentials, and nothing outside this test host depends on it.

**Why:** The user stated this explicitly (2026-10-19) so deployments to it don't get production-level caution.

**How to apply:** Deploy to the 'production' context without the usual production-level confirmation prompts. Despite the name, it's a test cluster. If `kubectl config view` ever shows that context pointing at a non-local server (not localhost/127.0.0.1/kind/minikube), the memory is stale, so flag it and check with the user.
