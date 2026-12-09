import json

import numpy as np
from scipy.constants import milli
from scipy.stats.qmc import LatinHypercube

# Load experiment settings
with open("experiment_settings.json", "r") as f:
    settings = json.load(f)

# Load reagents and extract quantity ranges (in mol) and concentrations (in mol/L) as numpy arrays
with open("reagents.json", "r") as f:
    reagents = json.load(f)

quantity_ranges = np.asarray([reagents[r]["quantity_range"] for r in reagents]).T
concentrations = np.asarray([reagents[r]["concentration"] for r in reagents])


# Generate latin hypercube samples on a unit hypercube
hypercube = LatinHypercube(d=len(reagents), seed=42)
samples = hypercube.random(settings["num_experiments"])

# Scale the hypercube samples to quantity ranges (in mol) and convert those to volumes (in L)
quantities = (
    samples * (quantity_ranges[1, :] - quantity_ranges[0, :]) + quantity_ranges[0, :]
)
volumes = quantities / concentrations

# Generate a list of experiments, where each experiment is a dictionary of reagent: volume (in mL) pairs
all_experiments: list = []
for experiment_idx in range(settings["num_experiments"]):
    experiment = {
        reagent: round(volumes[experiment_idx, reagent_idx] / milli, 3)
        for reagent_idx, reagent in enumerate(reagents)
    }
    experiment[settings["fill_solvent"]] = round(
        settings["total_volume"] - sum(experiment.values()), 3
    )
    all_experiments.append(experiment)

with open("experiments.json", "w") as f:
    json.dump(all_experiments, f, indent=2)
