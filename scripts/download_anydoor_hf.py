import os
from pathlib import Path
from huggingface_hub import hf_hub_download

def download_anydoor():
    """
    Downloads the anydoor.ckpt model from Hugging Face Hub
    using the huggingface_hub library to handle downloads correctly.
    """
    repo_id = "xinsir/AnyDoor"
    filename = "anydoor.ckpt"
    
    # The target directory where the file should be saved
    target_dir = Path("ArchiFuture/tools/editing/anydoor/checkpoints")
    target_dir.mkdir(parents=True, exist_ok=True)
    
    local_path = target_dir / filename
    
    # Check if a non-empty file already exists
    if local_path.exists() and local_path.stat().st_size > 1024:
        print(f"✅ AnyDoor model already exists at {local_path} and seems valid. Skipping.")
        return

    print(f"🔽 Downloading {filename} from repository {repo_id}...")

    try:
        # Use hf_hub_download for robust downloading
        downloaded_path = hf_hub_download(
            repo_id=repo_id,
            filename=filename,
            cache_dir=None,  # Download directly to the target path
            local_dir=str(target_dir),
            local_dir_use_symlinks=False # Copy the file instead of symlinking
        )
        print(f"✅ Successfully downloaded AnyDoor model to {downloaded_path}")
    except Exception as e:
        print(f"❌ Failed to download AnyDoor model using huggingface_hub: {e}")
        exit(1)

if __name__ == "__main__":
    download_anydoor()
