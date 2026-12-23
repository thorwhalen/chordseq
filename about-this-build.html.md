# About this build

This documentation was built on **2026-12-23 20:15 UTC** from commit 55873dc on branch main, for **chordseq 0.0.4** (from pyproject.toml).

#### WARNING
The documentation and the package may be misaligned:

- The documented version (0.0.4) is behind the latest release on PyPI (0.0.5): `pip install chordseq` gives newer code than these docs describe.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | 55873dc10e28e7dcc58d337690aab32875a81e4d |
| Branch              | main                                     |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/thorwhalen/chordseq   |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | thorwhalen/chordseq                                                           |
| Run          | 51428152713                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | 55873dc10e28e7dcc58d337690aab32875a81e4d (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.32  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                                         |
|---------------|-----------------------------------------|
| theme         | auto (Sphinx theme pydata_sphinx_theme) |
| accent        | #93332d                                 |
| api_generator | autosummary                             |
| ignore        | tests/, scrap/, examples/               |
| agent_outputs | true                                    |
| aggregates    | md                                      |
| ai_artifacts  | true                                    |

## Package on PyPI

Latest release: 0.0.5, newer than the documented version (0.0.4).

## Reproduce

```bash
git clone https://github.com/thorwhalen/chordseq && cd chordseq
git checkout 55873dc10e28e7dcc58d337690aab32875a81e4d
pip install "epythet==0.2.32"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
