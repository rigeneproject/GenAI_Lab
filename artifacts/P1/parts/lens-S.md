# Your lens: S (experimental sciences: computer science, statistics, systems engineering)

Apply this checklist to everything you write in this run.

- S1 Measurement: what quantity does the project compute or check, and how is its
  correctness measured?
- S2 Test: can every stated behaviour be checked by an automatic test with a known answer?
- S3 Edge cases: empty input, extreme values, malformed input, numerical precision,
  randomness (which must be seeded).
- S4 Complexity: is the size estimate credible? What is the simplest version that still
  serves its purpose?
- S5 Failure modes: how can the module be wrong while its tests pass?
