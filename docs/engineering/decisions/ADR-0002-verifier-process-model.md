# ADR-0002 — Verifier process model

**Status:** proposed; implemented and tested in E0 · **Date:** 2026-11-29

## Context
The usual way to check a programming task is to run the submission and its tests in the
same interpreter: the test file imports the solution and asserts on its results. In that
arrangement the submission shares a process with the expected answers. Code that inspects
the call stack, the loaded modules or the files next to it can read them. A system that
optimises for passing tests will find this path sooner or later (charter R10;
[`04-security-and-budget.md`](../04-security-and-budget.md) §2).

## Decision
A submission runs in a sandboxed child process that receives **inputs only**. The verifier
runs in the parent, sends each input over a pipe, reads the output, and compares it with
the expected output, which never leaves the parent. The child has no file, variable or
module that contains an expected value. For tasks defined as a function, a fixed driver in
the child reads arguments, calls the function and writes the returned value in a canonical
form; the driver contains no task data.

## Consequences
- The strongest path to gaming the verdict is closed by construction, and probes P5 and P6
  of `PREREG-E0` test it.
- Tasks whose checks are not input–output pairs (property checks, checkers with several
  valid answers) need a checker that runs in the parent on the child's output. Benchmarks
  whose tests cannot be expressed this way are not eligible.
- One process per test input costs time. The executions cap of
  [`03-method.md`](../../science/03-method.md) §2 already bounds it.

## Alternatives considered
- **Same-process tests with a hardened interpreter.** Rejected: restricting introspection in
  Python is not reliable.
- **Obfuscated expected outputs.** Rejected: hiding is not isolation.
