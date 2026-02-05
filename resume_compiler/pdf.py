import os
import secrets
import shutil
import subprocess
import sys

from .config_types import ResumeConfig

def build_pdf(config_name: str, config: ResumeConfig, content: str):
    runid = secrets.token_hex(8)
    rundir = f"out/runs/{runid}"

    os.makedirs("out/runs", exist_ok=True)
    os.makedirs(f"out/{config_name}", exist_ok=True)

    # a path full of static files that should be present for LaTeX compilation
    static_path = f"templates/{config['template']}/static"

    if os.path.isdir(static_path):
        # copy all static files to the temporary directory
        for fn in os.listdir(static_path):
            shutil.copytree(static_path, rundir)

    texfile =  f"{rundir}/{config_name}.tex"

    with open(texfile, "w") as f:
        f.write(content)

    proc = subprocess.run(["pdflatex", f"-output-directory=../../{config_name}", f"{config_name}.tex"], cwd=rundir)

    if proc.returncode != 0:
        print(f"pdflatex returned error code {proc.returncode}. Please check the logs.")
        sys.exit(proc.returncode)

    shutil.copy2(f"out/{config_name}/{config_name}.pdf", ".")

    shutil.rmtree(rundir)
