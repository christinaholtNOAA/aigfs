#!/usr/bin/env python

from datetime import datetime
from ecflow import Defs, Family, Event, Edit, Defstatus, DState, Task, Trigger

fcst_len = 12
cycle = datetime(2025, 10, 21, 0)

AIGFS_ENVARS = {
    "PROJ": "AIGFS",
    "PACKAGEHOME": "/scratch3/BMC/wrfruc/cholt/aigfs/aigfs/ecf",
    "EVAL": "YES",
        }


defs = Defs()
suite = defs.add_suite("prod")
suite += Edit(ECF_HOME="/scratch3/BMC/wrfruc/cholt/aigfs/aigfs/ecf")
primary = suite.add_family("primary")

for synop in range(0, 23, 23):
    synop_fam = primary.add_family(f"{synop:02d}")
    synop_fam.add_family(
        Family("aigfs",
            Edit(**AIGFS_ENVARS),
            Defstatus(DState.complete),
            Family("v1.0",
                Family("forecast",
                    Task("jaigfs_prep"),
                    Task("jaigfs_forecast",
                        Trigger("jaigfs_prep == complete"),
                        *[Event(f"release_f{fhr:03d}") for fhr in range(0, fcst_len+1, 6)]
                        ),
                    Family("post",
                        *[Task(f"jaigfs_post_f{fhr:03d}",
                            Trigger(f"../jaigfs_forecast:release_f{fhr:03d}"),
                            Edit(FHR=f"{fhr:03d}")) for fhr in range(0, fcst_len+1, 6)],
                    ),
                )
            )
        )
        )
"""
suite_prod:
  family_00:
    family_aigfs:
       vars:
       v1.0:
         forecast:
           task_jaigfs_prep:
           task_jaigfs_forecast:
             trigger:
         
"""

print(defs)
print(defs.check())
defs.save_as_defs("./test.def")
