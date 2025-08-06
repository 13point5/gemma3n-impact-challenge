#!/bin/bash

# Install dependencies
uv sync

# Install PyTorch nightly build
uv pip install --pre torch torchvision torchaudio --index-url https://download.pytorch.org/whl/nightly/cpu
