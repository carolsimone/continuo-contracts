# Stability

What may a new version change, and which version should I pin?

## Hashes

A hash that the [test vectors](vectors.md) fix does not move between versions. A moved
`content_hash` changes the hash of every node that continuo runs. A moved `contract_hash` gives
every node it covers a new contract version.

The exception is a version that moves a hash and says so in its TL;DR, the summary at the top of
its section in `CHANGELOG.md`, with how continuo adopts it. That is a
[re-baseline](glossary.md#re-baseline), unless the TL;DR names another plan, such as a clean
break that starts continuo's install empty. A version that moves no
hash says so there ("No hash moves", or "No hash of <version> moves").

0.4.0 moves no hash for a contract that writes no [binding](glossary.md#binding): the vector files
of 0.3.1 are byte for byte the same, and `ontology.json` is the one new file. Two cases move a
hash once:

- A dbt node that already writes binding keys under `meta.continuo` (`entity`, `grain`, `fixed` and
  `filter` on the node, `property`, `local`, `from`, `agg`, `where` and `period` on a column),
  which 0.3.1 ignored. Its `source_sha256` moves once, because those paths are now read. The
  stored form of its contract holds the bindings now, so the `contract_hash` of that form moves
  once too, for a caller that hashes it as it is. `ontology.strip` of the stored form gives back
  the stored form and the `contract_hash` that 0.3.1 gave, which is what a release that uses no
  ontology stores, and a [resolved form](ontology.md#resolve) hashes differently again. A node
  with no binding key keeps both hashes.
- An enforced snapshot. Its columns and constraints are classified in `fingerprints.yaml` as a
  model's are, so a consumer that hashes them moves the `content_hash` of such a snapshot once.
  This package hashes none of it. 0.4.1 refuses the contract of such a snapshot, so it is not a
  supported case: see [Contracts](#contracts).

0.5.0 moves every `contract_hash` once. The `continuo` property that names a node's project is
``project`, which was `service`, so every stored form holds `project` and hashes differently.
continuo adopts it with a clean break instead of a re-baseline: its install starts empty and every
project is released again, so there is no stored hash to recompute. No `content_hash` and no `source_sha256` moves.

0.6.0 moves no hash for a contract that asks for no memory and no CPU: every case of the vector files
of 0.5.0 is the same. One case moves a hash once: a dbt node that already writes `memory` or `cpu`
under `meta`, which 0.5.0 ignored. Its contract holds the value now and its `source_sha256` reads it,
so both hashes of that node move once. Its `content_hash` does not.

## Contracts

The contract check only widens, with four exceptions below. A newer version accepts every contract an
older one accepted, and gives it the same [stored form](glossary.md#stored-form) and the same
`contract_hash`. The vocabulary of a contract, its kinds, custom properties and values, grows, and a
rule that would refuse a contract an earlier version accepted is not added. An upgrade needs no edit
to a contract.

The first exception is the binding keys of a dbt node. 0.4.0 adds seven bindings to the vocabulary: a
Python contract may write them, which 0.3.1 refused as `unknown_property`. It also reads a dbt
node's `meta.continuo` binding keys, and refuses a binding of the wrong shape whatever any setting
of the install says ([validation](validation.md#binding-values)). So a dbt project whose
`meta.continuo` carries a binding key of the wrong shape, such as `grain: []` or `entity: 42`, which
0.3.1 ignored, now gives a `value` issue, and the [lite check](glossary.md#lite-check) fails on it.
Correct or remove the key.

The second exception is an enforced contract on a dbt snapshot. dbt does not support contracts on
snapshots, so 0.4.1 refuses a `dbt-snapshot` node that writes `contractEnforced: true` as a
`kind_rule` issue ([validation](validation.md#dbt-contract-rules)), which 0.3.x and 0.4.0 accepted,
and the [lite check](glossary.md#lite-check) fails on it. Remove `contract.enforced` from the
snapshot's config. A model or a seed with an enforced contract, and a snapshot with none, are
accepted as before.

The third exception is the name of a contract's project. 0.5.0 calls the `continuo` property
`project`, which 0.4.x called `service`, so a Python contract that writes `service` is refused as
`unknown_property`, and the [declared project](glossary.md#declared-project) is compared with
`project` (reason `project`, which was `service`). Rename the property. An ontology file declares
its projects under `principals.projects`, which was `principals.services`, and one that writes
`services` does not load. The commands take `--project`, which was `--service`, and the JSON of
`dbt check` names it `project`.

The fourth exception is the memory and the CPU of a dbt node. 0.6.0 reads `memory` and `cpu` under a
dbt node's `meta`, which 0.5.0 ignored, and refuses a value outside the [accepted
ones](validation.md#memory-and-cpu) as a `value` issue. So a dbt project that already writes one of
these keys for another tool, such as `memory: high`, fails the [lite
check](glossary.md#lite-check). Correct or rename the key. A Python contract that writes `memory` or
`cpu`, which 0.5.0 refused as `unknown_property`, is accepted.

Other output can change. 0.3.1, a patch, changed `dbt.generate`'s output for two inputs and made
the [lite check](glossary.md#lite-check) reject more: read a version's CHANGELOG section before you
upgrade. Its vectors stayed byte for byte the same, so no hash moved. 0.4.0 adds the `warning`
level to the lines of the lite check, which `dbt check --json` reports as `"level": "warning"`.

## Which version to use

Pin an exact version, `continuo-contracts==X.Y.Z`, because a hash compares only between runs of
the same code. Use the version that continuo's [release](glossary.md#release) uses, which whoever
runs continuo can tell you: a newer version may accept a contract that the release's version
refuses. `continuo_contracts.__version__` gives the installed version.

The owner publishes each version as [CONTRIBUTING](../CONTRIBUTING.md#releasing) describes.
