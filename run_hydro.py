"""
A driver script for ilamb3 that builds up data registries (dataframes) and then
runs a configure file.
"""

from pathlib import Path

import pandas as pd

import database as dbase
import ilamb3
import ilamb3.regions as ilr
from ilamb3.run import run_study
import typer
import sys

app = typer.Typer()


@app.command()
def run_hydro(
    yaml_file: str = typer.Argument("hydro.yaml", help="yaml file"),
    source_id: str = typer.Argument(help="source id"),
    downscaled: str = typer.Argument(help="downscaled method"),

) -> None:
    # Help reduce the CMIP things we will be comparing
    BASE_MODELS = [
        "ACCESS-CM2",
        "BCC-CSM2-MR",
        "CNRM-ESM2-1",
        "MPI-ESM1-2-HR",
        "MRI-ESM2-0",
        "NorESM2-MM",
    ]
    VARIALBES = ["pr", "tasmax", "tasmin"]
    
    # Reference data
    df_ref = dbase.dataframe_reference(Path("/lustre/orion/cli137/world-shared/mxu/ILAMB-Hydro/Data/Reference/mon"))
    
    # Model data - CMIP, just the models we care about
    df_cmip = dbase.dataframe_cmip()
    df_cmip = df_cmip[df_cmip["source_id"].isin(BASE_MODELS)]
    df_cmip = df_cmip[df_cmip["variable_id"].isin(VARIALBES)]
    df_cmip = df_cmip[df_cmip["table_id"].str.endswith("mon")]

    
    # Model data - the monthly downscaled data
    df_dnsc = dbase.dataframe_downscale(Path("/lustre/orion/cli137/world-shared/mxu/ILAMB-Hydro/Data/Downscaled/"))
    df_dnsc = df_dnsc[df_dnsc["source_id"].str.contains(downscaled)]
    df_dnsc = df_dnsc[df_dnsc["source_id"].str.contains(source_id)]
    df_dnsc = df_dnsc[df_dnsc["frequency"] == "mon"]


    if downscaled == "DBCCA":
        # Combine the model data
        df_com = pd.concat([df_cmip, df_dnsc])
    else:
        df_com = df_dnsc
    
    # Temporary for testing
    df_com = df_com[df_com["source_id"].str.contains(source_id)]
    
    
    # Setups up the regions and options we will use
    ilamb_regions = ilr.Regions()
    ilamb_regions.add_netcdf("../regions/CONUS.nc")
    ilamb_regions.add_netcdf("../regions/CONUS_HUC2.nc")
    ilamb3.conf.set(
        regions=[
            "conus",
            "R01", "R02", "R03", "R04", "R05", "R06", "R07", "R08", "R09", 
            "R10", "R11", "R12", "R13", "R14", "R15", "R16", "R17", "R18",
        ],
        #regions=["conus", "R17"],
        use_cached_results=False,
        model_name_facets=["source_id"],
        debug_mode=True,
    )

    run_study(
        yaml_file,
        df_com,
        ref_datasets=df_ref,
        output_path=Path("_build"),
    )

if __name__ == "__main__":
    app()
