# Freezing certificate banks

Freeze the inputs to a certificate replay when it needs to be repeatable or
auditable. A content digest identifies the exact input bytes. Replay evidence
records what a particular verifier checked. The final Lean theorem also depends
on the relationship between the encoded claim and its mathematical statement.

## Record the inputs

1. Pin the source snapshot, toolchain, dependencies, generator and verifier
   versions, and commands. Record options, seeds, and environment settings that
   affect the output. For custom tools, retain the source revision or executable
   digest.
2. Inventory the source instances and encodings, the certificates, and any
   generated Lean or replay plan supplied as input. Identify the checker,
   soundness theorem, statement connecting the encoding to the mathematical
   claim, and final Lean declaration.
3. Derive expected instance, shard, and replay identifiers from the source
   instances and configuration or a separately recorded inventory. Retain the
   expected identifiers and their order wherever a state transition depends on
   the preceding step. A matching count can still conceal a missing item and a
   duplicate.
4. Record each input's relative path, role, size, and SHA-256 digest in a
   versioned manifest. Hash the manifest to identify the bank. Use a defined
   canonical serialization if different tools will recreate the manifest.
   Store the inputs together under their digest or in an immutable archive.
   Keep the expected digest in a trusted source if the artifact store is
   untrusted.

If regeneration matters, run the generator in separate clean directories with
the recorded inputs and compare the bytes. Record the toolchains and environments
tested. Retain the exact solver output when the solver can emit different valid
certificates for the same instance.

## Replay and record the result

- Verify the manifest and input digests before use. When extracting an archive,
  check its digest against the expected digest and reject absolute paths,
  parent traversal, duplicate destinations, and links that could redirect
  access. Check for missing, unexpected, and modified files after extraction.
- Replay the recorded certificate against its recorded instance. Compare the
  observed identifiers against the expected coverage and order. See the
  [SAT certificate workflow](generated-proofs.md#bank-large-sat-certificates).
- Record the bank digest, verifier version, command, exit status, observed
  coverage, and log and output digests together. Write replay output separately
  from the inputs so another run can use the same bank.
- For Lean results, build the module containing the final consumer and check its
  axiom dependencies. Report the claim the checker established and whether the
  final theorem uses the checked evidence through the encoding lemma. See
  [Proof discipline](proof-discipline.md).
