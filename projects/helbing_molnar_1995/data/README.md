# Empirical data acquisition

Raw participant trajectories are intentionally excluded from Git. The selected
dataset is the Forschungszentrum Jülich symmetric bidirectional-flow experiment,
DOI [`10.34735/ped.2009.11`](https://doi.org/10.34735/ped.2009.11), available
under CC BY 4.0 from the institutional Pedestrian Dynamics Data Archive.

Download these files into `data/raw/`:

```text
2009bidirectional_symmetric_trajectories_txt.zip
https://ped.fz-juelich.de/experiments/2009.05.12_Duesseldorf_Messe_Hermes/data/zip/2009bidirectional_symmetric_trajectories_txt.zip
sha256 c540ee12c6f1f9b98bba802ef0a54a5965d39b3f3a88bfa804c46c0c0417e0d7

2009bidirectional_symmetric_metadata.json
https://ped.fz-juelich.de/experiments/2009.05.12_Duesseldorf_Messe_Hermes/data/zip/2009bidirectional_symmetric_metadata.json
sha256 a800b9a31c4068fb764cc92416b40d07e53a25b72aaa98259697a8158bf7b4a7
```

Then run:

```bash
social-physics empirical \
  projects/helbing_molnar_1995/data/raw/2009bidirectional_symmetric_trajectories_txt.zip \
  projects/helbing_molnar_1995/data/raw/2009bidirectional_symmetric_metadata.json
```

Please cite the dataset and preserve its attribution when publishing derived
results. See [`EMPIRICAL_PLAN.md`](../EMPIRICAL_PLAN.md) for the preregistered
scope and limitations.
