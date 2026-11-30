# Instructor review guide | Individual Portfolio

**José Miguel Tuozzo Izaguirre · ITAI 2374 · Fall 2026**

This portfolio uses a comprehensive repository with links to additional canonical project repositories. Begin with the [main README](../README.md). The shortest review path is PiDog, RoboGuide and NewsBot; the remaining projects show breadth in applied AI.

## 1. Inspect the featured work

| Project | Documentation and run steps | Source | Evidence |
|---|---|---|---|
| PiDog robotics | [Project README](../ITAI2374-PiDog/README.md) | [Lab 10](../ITAI2374-PiDog/lab10_multisensor.py), [Buddy](../ITAI2374-PiDog/buddy/) | [Terminal observations](../ITAI2374-PiDog/evidence/TERMINAL_OBSERVATIONS.md), [successful CI](https://github.com/jtuozzo1616/Jose-Tuozzo-AI-Portfolio/actions/runs/45946977064) |
| RoboGuide | [Project README](../ITAI2377-RoboGuide/README.md) | [Python package](../ITAI2377-RoboGuide/roboguide/), [Colab](../ITAI2377-RoboGuide/notebooks/RoboGuide_Colab.ipynb) | [Metrics](../ITAI2377-RoboGuide/results/metrics.json), [figures](../ITAI2377-RoboGuide/docs/figures/) |
| NewsBot 2.0 | [Project README](../ITAI2373-NewsBot-Final/README.md) | [Python package](../ITAI2373-NewsBot-Final/newsbot2/), [master notebook](../ITAI2373-NewsBot-Final/evidence/NewsBot_JoseT_2_0_Master_Colab.ipynb) | [Results](../ITAI2373-NewsBot-Final/artifacts/verified_final_summary.json), [executed evidence](../ITAI2373-NewsBot-Final/evidence/README.md) |
| HealthLens | [Canonical project](https://github.com/jtuozzo1616/HealthLens-AI-Explainable-Symptom-Analysis) | Source and tests in canonical repository | Synthetic evaluation only |
| NewsBot midterm | [Project README](../ITAI2373-NewsBot-Midterm/README.md) | [Notebook](../ITAI2373-NewsBot-Midterm/Midterm_NewsBot_Intelligence_System.ipynb) | [Results summary](../ITAI2373-NewsBot-Midterm/docs/Technical_Results_Summary.md) |
| Computer vision | [Project README](../ComputerVision-ITAI1378/README.md) | [Lab notebooks](../ComputerVision-ITAI1378/) | [Data guidance](../ComputerVision-ITAI1378/Data_Access.md) |
| Waste classification | [Canonical project](https://github.com/jtuozzo1616/Waste_Classification) | EfficientNet-B0 notebook | Synthetic fallback; real-data accuracy unverified |
| Housing regression | [Project README](../MachineLearning-Projects/README.md) | [Notebook](../MachineLearning-Projects/MidTerm_Group3.ipynb) | Saved preprocessing outputs |
| Data analysis | [Project README](../Cybersecurity/README.md) | [Python and notebooks](../Cybersecurity/) | Saved output and plots |

## 2. Reproduce a hardware-free robotics check

```bash
git clone https://github.com/jtuozzo1616/Jose-Tuozzo-AI-Portfolio.git
cd Jose-Tuozzo-AI-Portfolio/ITAI2374-PiDog
python3 verify_offline.py
```

Python 3.10+; no robot or external package is needed for the offline check. It validates selected decision logic, parser behavior and source syntax, not physical navigation. To review machine-learning applications, use the project-specific environments and commands in their READMEs.

## 3. Interpret the results correctly

- PiDog: eight Lab 10 offline unit tests plus Buddy self-tests; no claim of a verified continuous physical orbit.
- RoboGuide: development MRR@5 increased from 0.7742 to 0.8387 on 35 hand-authored questions; both methods reached 1.000 on eight test questions. The benchmark is small and not independent real-user validation.
- NewsBot: 90.8% accuracy and 0.9079 macro-F1 in three-fold cross-validation on 250 historical BBC articles. The separate midterm holdout is not directly comparable.
- See the [verification matrix](PORTFOLIO_VERIFICATION.md) for limitations and previously recorded checks.

## 4. Ownership and professional practice

RoboGuide is a team project; the [canonical team contribution record](https://github.com/kimnguyen02/ITAI2377_RoboGuide_Tung-Tung-Saha-Group/blob/main/docs/CONTRIBUTIONS_TEMPLATE.md) lists José's architecture, integration and evaluation responsibilities, subject to member confirmation. NewsBot has a separate [contribution record](../ITAI2373-NewsBot-Final/docs/CONTRIBUTIONS.md). Individual attribution must reflect actual completed work; portfolio metrics are not claims of sole authorship.

My technical learning across these projects is to separate perception, decision logic and execution, compare against explicit baselines, record failure modes and make results reproducible. My next steps are controlled physical robot trials, broader independent datasets, and stronger deployment validation.

## 5. Assignment crosswalk

| Grading focus | Where to review |
|---|---|
| Accessibility and professional naming | Public portfolio URL and main README |
| Structure and navigation | Project directories and this review guide |
| Code and reproducibility | Project-local source, dependency files and run commands |
| Documentation | Problem, approach, evidence, data access, learning and next steps in project READMEs |
| Professional polish | Project visuals, clear result scope, attribution and contact details |

Before Canvas upload, open the public portfolio in a signed-out/incognito browser; confirm the URL and upload the single PDF with the assignment's specified course suffix.
