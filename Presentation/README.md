# Applied AI Portfolio — presentation and evidence

**José Miguel Tuozzo Izaguirre | Artificial Intelligence A.A.S. | HCC**

The five-slide portfolio summary is submitted separately to Canvas in PDF form, with an editable PowerPoint version. This online guide provides the same review route and source attribution.

| Slide | Topic | Evidence |
|---|---|---|
| 1 | Professional introduction | [Public portfolio](../README.md) |
| 2 | Learning journey | [Course map](../README.md#course-and-project-map) |
| 3 | Featured projects | [RoboGuide AI](../ITAI2377-RoboGuide/README.md), [NewsBot 2.0](../ITAI2373-NewsBot-Final/README.md), [GreenOrbit + Buddy](../projects/GreenOrbit/README.md) |
| 4 | Technical and professional skills | [Source and reproduction guide](../docs/INSTRUCTOR_REVIEW.md) |
| 5 | Reflection and next steps | [Verification and limitations](../docs/PORTFOLIO_VERIFICATION.md), [contact](../README.md#contact) |

## Slide 3 metric sources and interpretation

- **RoboGuide:** [benchmark JSON](../ITAI2377-RoboGuide/results/metrics.json) records development MRR@5 of 0.7742 baseline and 0.8387 hybrid. Both scored 1.000 on the eight-question test slice; there is no demonstrated held-out improvement. The 43-question benchmark is hand-authored.
- **NewsBot:** [historical BBC evaluation](../ITAI2373-NewsBot-Final/evidence/real_bbc_final_evaluation.json) records 0.908 accuracy from three-fold stratified out-of-fold predictions on 250 articles; no contemporary or multilingual generalization is implied.
- **GreenOrbit + Buddy:** [Team Edition README](../projects/GreenOrbit/README.md) reports 22 software-only unit and integration tests and additional self-tests. See [physical acceptance checklist](../projects/GreenOrbit/HARDWARE_VALIDATION.md); the replacement runtime has not been physically accepted.

The visual diagrams and bars in the submitted presentation are original schematic depictions of documented project evidence, not fabricated photographs or field measurements. Group-project ownership is shared; consult [RoboGuide team roles](https://github.com/kimnguyen02/ITAI2377_RoboGuide_Tung-Tung-Saha-Group/blob/main/docs/CONTRIBUTIONS_TEMPLATE.md) and [GreenOrbit team collaboration](../projects/GreenOrbit/COLLABORATION.md). 

## Quick start

Clone this repository, open the project-specific README and use its stated dependencies and sample data/access instructions. For a hardware-free check:
```bash
cd ITAI2374-PiDog
python3 verify_offline.py
```

Use the [instructor review guide](../docs/INSTRUCTOR_REVIEW.md) for the remaining projects and evidence links.