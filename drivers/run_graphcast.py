

    runner = GraphCastModel(args.weights, args.input, args.case_name, args.config, args.output, int(args.pressure), int(args.length))
....
    runner.load_pretrained_model()
    runner.load_gdas_data()
    runner.extract_inputs_targets_forcings()
    runner.load_normalization_stats()
    runner.get_predictions()


"""
A driver for Graphcast Inference.
"""

from __future__ import annotations

import re
import logging
from functools import cache
from pathlib import Path
from subprocess import STDOUT, CalledProcessError, check_output
import xarray as xr

from iotaa import Asset, task, collection
from uwtools.api.config import get_yaml_config
from uwtools.drivers.driver import DriverCycleBased
from uwtools.drivers.stager import FileStager
from uwtools.logging import INDENT, log
from uwtools.utils.tasks import file

class GraphCastModel(DriverCycleBased, FileStager):

    @task
    def model_weights(self):
        """
        Load the pre-trained model weights.
        """
        model_weights_path = self.config["model_weights_path"]
        weights = None
        yield "model weights"
        yield Asset(model, lambda: bool(weights))
        yield file(model_weights_path)

        with open(model_weights_path, "rb", encoding="UTF-8") as weights:
            weights = checkpoint.load(f, graphcast.CheckPoint)

    @task
    def initial_conditions(self):
        """
        Load the initial conditions for the model.
        """
        ds = None
        yield "initial conditions"
        yield Asset(ds, lambda: bool(ds))
        ics_path = self.config["ics_path"]
        yield file(ics_path)
        fcst_length = self.config["forecast_length"]
        ds = xr.load_dataset(ics_path).compute()
        adjust_time(ds, fcst_length)


def adjust_time(ds, fcst_length):
    if (fcst_length + 2 - len(ds["time"])) > 0:
        logging.INFO("Updating dataset to account for forecast length.")
        new_times = [timedelta(hours=6) * f for f in range(fcst_length + 2)]
        new_datetimes = [ds["datetime"][0][0] + td for td in new_times]
        ds = ds.reindex(time=np.asarray(new_times).astype("timedelta64")
        ds["datetime"][0] = np.asarray(new_datetimes).astype("timedelta64")





