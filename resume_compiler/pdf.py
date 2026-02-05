import logging
import os
import secrets
import shutil
import subprocess
import sys

from .config_types import ResumeConfig

logger = logging.getLogger(__name__)

def build_pdf(config_name: str, config: ResumeConfig, content: str):
    logger.info("Creating PDF")

    runid = secrets.token_hex(8)
    rundir = f"out/runs/{runid}"
    logger.debug("Unique run id: %s, build directory: %s", runid, rundir)

    os.makedirs("out/runs", exist_ok=True)
    os.makedirs(f"out/{config_name}", exist_ok=True)

    # a path full of static files that should be present for LaTeX compilation
    static_path = f"templates/{config['template']}/static"

    if os.path.isdir(static_path):
        logger.debug("Found static files path. Copying %s -> %s", static_path, rundir)
        # copy all static files to the temporary directory
        for fn in os.listdir(static_path):
            shutil.copytree(static_path, rundir)
    else:
        logger.debug("Found no static path. Creating %s from scratch", rundir)
        os.mkdir(rundir)

    texfile =  f"{rundir}/{config_name}.tex"

    with open(texfile, "w") as f:
        logger.debug("Writing built content to %s", texfile)
        f.write(content)

    command = ["pdflatex", f"-output-directory=../../{config_name}", f"{config_name}.tex"]

    logger.debug("pdflatex command: %s", command)
    proc = subprocess.run(command, cwd=rundir)

    if proc.returncode != 0:
        logger.error("pdflatex returned error code %s. Please check the logs.", proc.returncode)
        logger.error("This was run %s. Runtime directory kept, saved at %s", runid, rundir)
        sys.exit(proc.returncode)

    logger.debug("pdflatex exited successfully. copying output to current directory.")

    shutil.copy2(f"out/{config_name}/{config_name}.pdf", ".")

    logger.info("Done!")
    logger.info("pdflatex output files written to out/%s", config_name)
    logger.info("You can also find your PDF at ./%s.pdf", config_name)

    logger.debug("Removing run directory %s", rundir)
    try:
        shutil.rmtree(rundir)
    except:
        logger.exception("Could not remove run directory %s.")
