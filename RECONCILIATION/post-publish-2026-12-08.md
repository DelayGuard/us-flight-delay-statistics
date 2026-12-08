# Post-publish verification, release 1.1.0

Date: 2026-12-08 (Europe/Amsterdam). Method: every published file was downloaded back from the public platform and its sha256 compared with SHA256SUMS-release.txt (and MANIFEST.md for GitHub).

| platform | URL | version / id | result |
|---|---|---|---|
| GitHub | https://github.com/DelayGuard/us-flight-delay-statistics | commit e6a27d0f9bb572a5ec1076e81738271a7149272a, tags v1.0.0 (fc5bc78) and v1.1.0 | 35/35 files match SHA256SUMS-release.txt; 34/34 files match MANIFEST.md |
| GitHub release | https://github.com/DelayGuard/us-flight-delay-statistics/releases/tag/v1.1.0 | v1.1.0 | zip sha256 matches (711149a65ed58f93347cbdbb888b98f07d16e2c3bbe49a87c173f8014c8e2ba6) |
| Kaggle | https://www.kaggle.com/datasets/delayguard/us-flight-delay-and-cancellation-stats-2023-2025 | version 2 | 23/23 downloadable files match (dataset-metadata.json is managed by Kaggle and is not returned) |
| Hugging Face | https://huggingface.co/datasets/delayguard/us-flight-delay-statistics | MANIFEST commit 074939828aae | 23/23 files match |
| Zenodo | https://zenodo.org/records/24977077 | version 1.1.0, version DOI 10.5281/zenodo.24977077; concept DOI 10.5281/zenodo.24445333 | zip md5 4e546a610343043a60d20a66f0fc3edd equals the local zip; sha256 of the file downloaded from the public record matches 711149a65ed58f93347cbdbb888b98f07d16e2c3bbe49a87c173f8014c8e2ba6 |

Concept DOI check: https://doi.org/10.5281/zenodo.24445333 redirects to https://zenodo.org/records/24977077 (version 1.1.0). Version 1.0.0 stays at https://zenodo.org/records/24445334.

Known notes
- Kaggle rejected the keyword "time series" as an invalid tag; the live tags are transportation, aviation, tabular, travel.
- `.gitignore` and `scripts/build_tables.py` are version 1 files in the repository that are not listed in MANIFEST.md.
