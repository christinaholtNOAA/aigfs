import pyflow as pf
from datetime import datetime

AIGFS_ENVARS = {
    "PROJ": "AIGFS",
    "PACKAGEHOME": "/scratch3/BMC/wrfruc/cholt/aigfs/aigfs/ecf",
    "EVAL": "YES",
        }

fcst_len = 12
cycle = datetime(2025, 10, 21, 0)

with pf.Suite("prod") as s:
    with pf.Family("primary"):
        for synop in range(0, 23, 23):
            with pf.Family(f"{synop:02d}"):
                with pf.Family("aigfs"):
                    for k, v in AIGFS_ENVARS.items():
                        pf.Variable(k, v)
                    pf.Defstatus(pf.state.complete)
                    with pf.Family("v1.0"):
                        with pf.Family("forecast"):
                            pf.Task("jaigfs_prep")
                            pf.Task("jaigfs_forecast",
                                    triggers=pf.Trigger("jaigfs_prep == complete"),
                                    events=[pf.Event(f"release_f{fhr:03d}") for fhr in range(0, fcst_len+1, 6)]
                                    )
                            with pf.Family("post"):
                                for fhr in range(0, fcst_len+1, 6):
                                    pf.Task(f"jaigfs_post_f{fhr:03d}",
                                            triggers=pf.Trigger(f"../jaigfs_forecast:release_f{fhr:03d}"),
                                            variables=pf.Variable("FHR", f"{fhr:03d}"),
                                            )

print(s)

