#!/bin/bash
# This script downloads the required models for the ArchiFuture pipeline,
# specifically for the AnyDoor and BoxDiff tools.

# Exit immediately if a command exits with a non-zero status.
set -e

# Ensure the script is run from the project root.
if [ ! -d "ArchiFuture" ]; then
    echo "❌ This script must be run from the GenArtist project root directory."
    exit 1
fi

# --- AnyDoor Model Download ---
ANYDOOR_CHECKPOINT_DIR="ArchiFuture/tools/editing/anydoor/checkpoints"
ANYDOOR_MODEL_FILE="${ANYDOOR_CHECKPOINT_DIR}/anydoor.ckpt"
ANYDOOR_MODEL_URL="https://huggingface.co/xinsir/AnyDoor/resolve/main/anydoor.ckpt?download=true"

echo "--- 1. Checking AnyDoor Model ---"
if [ -f "${ANYDOOR_MODEL_FILE}" ]; then
    echo "✅ AnyDoor model already exists at ${ANYDOOR_MODEL_FILE}. Skipping."
else
    echo "🔽 AnyDoor model not found. Downloading..."
    mkdir -p "${ANYDOOR_CHECKPOINT_DIR}"
    python3 scripts/download_anydoor_hf.py
    if [ $? -eq 0 ]; then
        echo "✅ Successfully downloaded AnyDoor model."
    else
        echo "❌ Failed to download AnyDoor model."
        exit 1
    fi
fi
echo ""

# --- BoxDiff Model Download ---
BOXDIFF_MODEL_DIR="ArchiFuture/tools/generation/boxdiff/diffusers-generation-text-box"
BOXDIFF_REPO_URL="https://huggingface.co/gligen/diffusers-generation-text-box"

echo "--- 2. Checking BoxDiff Model ---"
if [ -d "${BOXDIFF_MODEL_DIR}" ]; then
    echo "✅ BoxDiff model directory already exists at ${BOXDIFF_MODEL_DIR}. Skipping."
    echo "   If the repository is incomplete, please remove the directory and run this script again."
else
    echo "🔽 BoxDiff model directory not found. Cloning from Hugging Face..."
    # Check for git-lfs dependency
    if ! command -v git-lfs &> /dev/null; then
        echo "⚠️ 'git-lfs' is not installed, but it is required to download the BoxDiff model."
        echo "   Please install it (e.g., 'sudo apt-get install git-lfs') and then run 'git lfs install'."
        exit 1
    fi

    # Clone the repository
    git clone "${BOXDIFF_REPO_URL}" "${BOXDIFF_MODEL_DIR}"
    if [ $? -eq 0 ]; then
        echo "✅ Successfully cloned BoxDiff model repository."
    else
        echo "❌ Failed to clone BoxDiff model repository."
        exit 1
    fi
fi
echo ""

echo "🎉 All required models are now in place."
