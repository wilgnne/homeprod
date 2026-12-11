import json
from pathlib import Path

from huggingface_hub import hf_hub_download


with Path("/etc/models.json").open() as manifest:
    models = json.load(manifest)

for model in models:
    print(f"Checking {model['repo_id']}/{model['filename']}", flush=True)
    hf_hub_download(
        repo_id=model["repo_id"],
        filename=model["filename"],
        revision=model["revision"],
        local_dir="/models",
    )
