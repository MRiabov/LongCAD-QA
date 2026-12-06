# CAD-QA Dataset Card

Dataset version: `cadqa-v0.1`
Rows: `1419`
Sources: `10`
Traces: `10`
Source manifest hash: `sha256:3dafb2c3db907126d01c03296a037b18bf396bb7a88a6b80fb74361cd8909a24`
Generation config hash: `sha256:5e24e496b52bc2606e236462afc062bc68b6eed58397167297ff84bfe3628265`

## Task Counts

| Task | Rows |
| --- | --- |
| `bbox_after_step` | 143 |
| `feature_provenance_choice` | 87 |
| `operation_count` | 92 |
| `point_membership` | 10 |
| `signed_volume_delta` | 92 |
| `topology_count_after_step` | 995 |

## Split Counts

| Split | Rows |
| --- | --- |
| `test_random` | 163 |
| `train` | 958 |
| `validation` | 298 |

## Validation

Status: `pass`
Leakage audit: `pass`
Failure records: `5`

## Label Policy

```json
{
  "angular_tolerance_rad": 1e-06,
  "bbox_tolerance_mm": 1e-06,
  "linear_tolerance_mm": 1e-06,
  "near_boundary_sampling_band_mm": 0.001,
  "point_boundary_tolerance_mm": 1e-05,
  "selector_dedup_tolerance_mm": 1e-07,
  "volume_tolerance_abs_mm3": 1e-06,
  "volume_tolerance_ratio": 1e-08
}
```

## Known Limitations

- CadQuery execution is optional and depends on the local environment.
- Feature provenance rows are conservative and require stored provenance records.
- Smoke fixtures are for golden validation and do not replace CADEvolve release data.

## Baselines

```json
{
  "majority": {
    "accuracy": 0.33298538622129437,
    "by_split": {
      "train": {
        "accuracy": 0.33298538622129437,
        "invalid_output_rate": 0.0,
        "row_count": 958
      }
    },
    "by_task_type": {
      "bbox_after_step": {
        "accuracy": 0.09375,
        "invalid_output_rate": 0.0,
        "row_count": 96
      },
      "feature_provenance_choice": {
        "accuracy": 0.05084745762711865,
        "invalid_output_rate": 0.0,
        "row_count": 59
      },
      "operation_count": {
        "accuracy": 0.45714285714285713,
        "invalid_output_rate": 0.0,
        "row_count": 70
      },
      "point_membership": {
        "accuracy": 1.0,
        "invalid_output_rate": 0.0,
        "row_count": 6
      },
      "signed_volume_delta": {
        "accuracy": 0.25806451612903225,
        "invalid_output_rate": 0.0,
        "row_count": 62
      },
      "topology_count_after_step": {
        "accuracy": 0.3804511278195489,
        "invalid_output_rate": 0.0,
        "row_count": 665
      }
    },
    "invalid_output_rate": 0.0,
    "row_count": 958
  },
  "oracle": {
    "accuracy": 1.0,
    "by_split": {
      "train": {
        "accuracy": 1.0,
        "invalid_output_rate": 0.0,
        "row_count": 958
      }
    },
    "by_task_type": {
      "bbox_after_step": {
        "accuracy": 1.0,
        "invalid_output_rate": 0.0,
        "row_count": 96
      },
      "feature_provenance_choice": {
        "accuracy": 1.0,
        "invalid_output_rate": 0.0,
        "row_count": 59
      },
      "operation_count": {
        "accuracy": 1.0,
        "invalid_output_rate": 0.0,
        "row_count": 70
      },
      "point_membership": {
        "accuracy": 1.0,
        "invalid_output_rate": 0.0,
        "row_count": 6
      },
      "signed_volume_delta": {
        "accuracy": 1.0,
        "invalid_output_rate": 0.0,
        "row_count": 62
      },
      "topology_count_after_step": {
        "accuracy": 1.0,
        "invalid_output_rate": 0.0,
        "row_count": 665
      }
    },
    "invalid_output_rate": 0.0,
    "row_count": 958
  },
  "random": {
    "accuracy": 0.10020876826722339,
    "by_split": {
      "train": {
        "accuracy": 0.10020876826722339,
        "invalid_output_rate": 0.0,
        "row_count": 958
      }
    },
    "by_task_type": {
      "bbox_after_step": {
        "accuracy": 0.0,
        "invalid_output_rate": 0.0,
        "row_count": 96
      },
      "feature_provenance_choice": {
        "accuracy": 0.01694915254237288,
        "invalid_output_rate": 0.0,
        "row_count": 59
      },
      "operation_count": {
        "accuracy": 0.12857142857142856,
        "invalid_output_rate": 0.0,
        "row_count": 70
      },
      "point_membership": {
        "accuracy": 0.3333333333333333,
        "invalid_output_rate": 0.0,
        "row_count": 6
      },
      "signed_volume_delta": {
        "accuracy": 0.04838709677419355,
        "invalid_output_rate": 0.0,
        "row_count": 62
      },
      "topology_count_after_step": {
        "accuracy": 0.12180451127819548,
        "invalid_output_rate": 0.0,
        "row_count": 665
      }
    },
    "invalid_output_rate": 0.0,
    "row_count": 958
  },
  "regex_operation_count": {
    "accuracy": 0.33089770354906056,
    "by_split": {
      "train": {
        "accuracy": 0.33089770354906056,
        "invalid_output_rate": 0.10020876826722339,
        "row_count": 958
      }
    },
    "by_task_type": {
      "bbox_after_step": {
        "accuracy": 0.0,
        "invalid_output_rate": 1.0,
        "row_count": 96
      },
      "feature_provenance_choice": {
        "accuracy": 0.0,
        "invalid_output_rate": 0.0,
        "row_count": 59
      },
      "operation_count": {
        "accuracy": 0.8714285714285714,
        "invalid_output_rate": 0.0,
        "row_count": 70
      },
      "point_membership": {
        "accuracy": 0.0,
        "invalid_output_rate": 0.0,
        "row_count": 6
      },
      "signed_volume_delta": {
        "accuracy": 0.04838709677419355,
        "invalid_output_rate": 0.0,
        "row_count": 62
      },
      "topology_count_after_step": {
        "accuracy": 0.3804511278195489,
        "invalid_output_rate": 0.0,
        "row_count": 665
      }
    },
    "invalid_output_rate": 0.10020876826722339,
    "row_count": 958
  },
  "selector_heuristic": {
    "accuracy": 0.30062630480167013,
    "by_split": {
      "train": {
        "accuracy": 0.30062630480167013,
        "invalid_output_rate": 0.10020876826722339,
        "row_count": 958
      }
    },
    "by_task_type": {
      "bbox_after_step": {
        "accuracy": 0.0,
        "invalid_output_rate": 1.0,
        "row_count": 96
      },
      "feature_provenance_choice": {
        "accuracy": 0.0,
        "invalid_output_rate": 0.0,
        "row_count": 59
      },
      "operation_count": {
        "accuracy": 0.45714285714285713,
        "invalid_output_rate": 0.0,
        "row_count": 70
      },
      "point_membership": {
        "accuracy": 0.0,
        "invalid_output_rate": 0.0,
        "row_count": 6
      },
      "signed_volume_delta": {
        "accuracy": 0.04838709677419355,
        "invalid_output_rate": 0.0,
        "row_count": 62
      },
      "topology_count_after_step": {
        "accuracy": 0.3804511278195489,
        "invalid_output_rate": 0.0,
        "row_count": 665
      }
    },
    "invalid_output_rate": 0.10020876826722339,
    "row_count": 958
  },
  "static_operation_count": {
    "accuracy": 0.34029227557411273,
    "by_split": {
      "train": {
        "accuracy": 0.34029227557411273,
        "invalid_output_rate": 0.10020876826722339,
        "row_count": 958
      }
    },
    "by_task_type": {
      "bbox_after_step": {
        "accuracy": 0.0,
        "invalid_output_rate": 1.0,
        "row_count": 96
      },
      "feature_provenance_choice": {
        "accuracy": 0.0,
        "invalid_output_rate": 0.0,
        "row_count": 59
      },
      "operation_count": {
        "accuracy": 1.0,
        "invalid_output_rate": 0.0,
        "row_count": 70
      },
      "point_membership": {
        "accuracy": 0.0,
        "invalid_output_rate": 0.0,
        "row_count": 6
      },
      "signed_volume_delta": {
        "accuracy": 0.04838709677419355,
        "invalid_output_rate": 0.0,
        "row_count": 62
      },
      "topology_count_after_step": {
        "accuracy": 0.3804511278195489,
        "invalid_output_rate": 0.0,
        "row_count": 665
      }
    },
    "invalid_output_rate": 0.10020876826722339,
    "row_count": 958
  }
}
```
