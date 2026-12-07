# Changelog

## [v0.5.1] - 2026-12-07

### Other Changes (CI, Docs, Refactor)
- Merge pull request #20 from IcicleStars/docs/Finalize-README-after-project-completion (2ad3346)
- docs: Update README with report link and installation details (0aa6466)

## [v0.5.0] - 2026-12-07

### Features
- feat: Add classifier evaluation and report figures (1128193)

### Other Changes (CI, Docs, Refactor)
- Merge pull request #19 from IcicleStars/test/evaluations (4f624be)

## [v0.4.0] - 2026-11-26

### Features
- feat: Split dashboard APIs into Flask blueprints (1759194)
- feat: Add throwing telemetry dashboard (3e43dbf)

### Bug Fixes
- fix: remove "unused" global active_thread (d6ca118)

### Other Changes (CI, Docs, Refactor)
- Merge pull request #18 from IcicleStars/feat/Web-Dashboard (a393617)
- Merge branch 'feat/Web-Dashboard' of https://github.com/IcicleStars/EmbedQB into feat/Web-Dashboard (9678d22)
- docs: Revise README with updated dependencies and instructions (6d41f54)
- docs: Add file purposes and explanations for developer readability (2d8a6d1)
- chore: install Flask (5f74085)

## [v0.3.0] - 2026-11-22

### Features
- feat: Add event and classifier evaluation (e443200)
- feat: Add throw form classifier training pipeline (b2ba424)

### Other Changes (CI, Docs, Refactor)
- Merge pull request #17 from IcicleStars/feat/machine-learning (641f3c9)
- docs: update README (1d5b72f)
- chore(ML): Add ML dependencies to requirements.txt (1074120)

## [v0.2.0] - 2026-11-21

### Features
- feat: Add labeled trial metrics and spectral analysis (76b93a6)

### Other Changes (CI, Docs, Refactor)
- Merge pull request #16 from IcicleStars/feat/dataset-recorder (8a8ab9d)
- docs: Update sensor pipeline documentation (3daca62)
- ci: strip changelog before prepending future versions (76def8d)
- ci: Fix trigger path & expand smoke test (9ed14f6)

## [v0.1.0] - 2026-11-16

### Features
- feat: Add on-device IMU filtering, event detection, and change filter to Butterworth (d1a8c9a)

### Other Changes (CI, Docs, Refactor)
- Merge pull request #15 from IcicleStars/ci/Automate-release-based-on-semantic-commit (bd34705)
- ci: Update release.yml to update changelog based on semantic commit message (ec6f760)
- Merge pull request #14 from IcicleStars/feat/On-Device-DSP (41051df)
- Merge pull request #4 from IcicleStars/ci/create-continuous-integration-files (a8cc3cd)
- chore: Create PR template (5e7edba)
- ci: create release.yml (a4e0090)
- ci: create secrets.yml (a33cbed)
- ci: Add Python and firmware CI workflows (f63677f)
- Add Threshhold (85cf85c)
- Merge pull request #3 from IcicleStars/Add-energy-window-calculation (d6ffe63)
- Add energy window calculation based on filtered processing to analysis python file (ff75077)
- Adjust naming convention and directory organization (f1c4965)
- Update README.md Signal Acquisition Change (279e0e8)
- Merge pull request #2 from IcicleStars/set-up-IMU (26fa1b2)
- Fixed extra data collection moment in analysis.py (ad8cb52)
- Update Analysis.py to collect "before and after" data (bd2afc1)
- Add EWMA filter to Gyro data and print in csv format (55f1c21)
- Add EWMA filter variables and functionality (cc3ce31)
- Add circuit & censor configurations (ec60e65)
- Update README based on most recent branch merge (6e88cb8)
- Merge pull request #1 from IcicleStars/set-up-IMU (7cc36db)
- draft data collection and plotting in analysis.py (27f4b96)
- Update delay to be 400hz (df2680d)
- Update CSV formatting to add new line after each recording (5ec67a9)
- fix initialization error (add6af0)
- Update CSV format in serial output (82d505a)
- Update README with Arduino dependencies (87d85d4)
- Fix connection issue + typo (14ff935)
- Set up main loop for prototype (9dd8b37)
- sensor setup (89a35b2)
- Merge branch 'main' of https://github.com/IcicleStars/EmbedQB (b527980)
- Update gitignore (ebe62f2)
- Fix README (6a3645f)
- Update README.md (d98a0f5)
- Install dependencies (573e468)
- Set up skeleton code (8a0546e)
- Initial README commit (dd4352f)
- Initial commit (3287f73)

