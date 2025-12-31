#!/bin/bash
# runpod_setup.sh - Auto-setup script for RunPod instances
# Run this on a fresh RunPod RTX 4090 instance

set -e

echo "🚀 Setting up ComfyUI on RunPod..."

# Update system
echo "📦 Updating system packages..."
apt-get update && apt-get upgrade -y

# Install dependencies
echo "📦 Installing dependencies..."
apt-get install -y \
    git \
    python3-pip \
    python3-venv \
    ffmpeg \
    libsm6 \
    libxext6 \
    wget \
    curl

# Navigate to workspace
cd /workspace

# Clone ComfyUI
echo "📥 Cloning ComfyUI..."
if [ ! -d "ComfyUI" ]; then
    git clone https://github.com/comfyanonymous/ComfyUI.git
fi
cd ComfyUI

# Create virtual environment
echo "🐍 Setting up Python environment..."
python3 -m venv venv
source venv/bin/activate

# Install Python requirements
echo "📦 Installing Python packages..."
pip install --upgrade pip
pip install -r requirements.txt

# Install PyTorch with CUDA 12.1
echo "🔥 Installing PyTorch with CUDA support..."
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# Install ComfyUI Manager
echo "📦 Installing ComfyUI Manager..."
cd custom_nodes
if [ ! -d "ComfyUI-Manager" ]; then
    git clone https://github.com/ltdrdata/ComfyUI-Manager.git
fi

# Install essential custom nodes
echo "📦 Installing custom nodes..."

install_node() {
    local repo=$1
    local name=$(basename "$repo" .git)
    if [ ! -d "$name" ]; then
        echo "  Installing $name..."
        git clone "https://github.com/$repo.git" || echo "  ⚠ Failed to install $name"
    fi
}

install_node "city96/ComfyUI-GGUF"
install_node "cubiq/ComfyUI_IPAdapter_plus"
install_node "Fannovel16/comfyui_controlnet_aux"
install_node "rgthree/rgthree-comfy"
install_node "pythongosssss/ComfyUI-Custom-Scripts"
install_node "WASasquatch/was-node-suite-comfyui"
install_node "melMass/comfy_mtb"
install_node "crystian/ComfyUI-Crystools"

# Install node requirements
echo "📦 Installing node dependencies..."
for dir in */; do
    if [ -f "$dir/requirements.txt" ]; then
        echo "  Installing requirements for $dir..."
        pip install -r "$dir/requirements.txt" || true
    fi
done

cd /workspace/ComfyUI

# Create model directories
echo "📁 Creating model directories..."
mkdir -p models/unet models/clip models/vae models/loras models/controlnet models/ipadapter models/clip_vision

# Download Flux models (instructions)
echo "📥 Flux model download instructions:"
echo "  You need to download Flux models manually:"
echo ""
echo "  1. Flux.1-dev FP8 (recommended for 24GB VRAM):"
echo "     wget -O models/unet/flux1-dev-fp8.safetensors \\"
echo "       'https://huggingface.co/Comfy-Org/flux1-dev/resolve/main/flux1-dev-fp8.safetensors'"
echo ""
echo "  2. CLIP models:"
echo "     wget -O models/clip/clip_l.safetensors \\"
echo "       'https://huggingface.co/comfyanonymous/flux_text_encoders/resolve/main/clip_l.safetensors'"
echo "     wget -O models/clip/t5xxl_fp8_e4m3fn.safetensors \\"
echo "       'https://huggingface.co/comfyanonymous/flux_text_encoders/resolve/main/t5xxl_fp8_e4m3fn.safetensors'"
echo ""
echo "  3. VAE:"
echo "     wget -O models/vae/ae.safetensors \\"
echo "       'https://huggingface.co/black-forest-labs/FLUX.1-schnell/resolve/main/ae.safetensors'"
echo ""

# Create startup script
echo "📝 Creating startup script..."
cat > /workspace/start_comfyui.sh << 'EOF'
#!/bin/bash
cd /workspace/ComfyUI
source venv/bin/activate
python main.py --listen 0.0.0.0 --port 8188 --enable-cors-header
EOF

chmod +x /workspace/start_comfyui.sh

# Create systemd service (optional)
echo "📝 Creating systemd service..."
cat > /etc/systemd/system/comfyui.service << 'EOF'
[Unit]
Description=ComfyUI Service
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/workspace/ComfyUI
Environment="PATH=/workspace/ComfyUI/venv/bin"
ExecStart=/workspace/ComfyUI/venv/bin/python main.py --listen 0.0.0.0 --port 8188 --enable-cors-header
Restart=always

[Install]
WantedBy=multi-user.target
EOF

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "  1. Download Flux models (see instructions above)"
echo "  2. Start ComfyUI: /workspace/start_comfyui.sh"
echo "  3. Access at: http://YOUR_IP:8188"
echo ""
echo "To enable systemd service:"
echo "  systemctl enable comfyui"
echo "  systemctl start comfyui"

