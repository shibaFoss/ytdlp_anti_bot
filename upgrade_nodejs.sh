#!/bin/bash
# Script to upgrade Node.js or install Deno

echo "=== Node.js/Deno Upgrade Script ==="
echo ""

# Check current Node.js version
CURRENT_NODE=$(node --version 2>/dev/null || echo "not installed")
echo "Current Node.js: $CURRENT_NODE"

# Option 1: Install Deno (doesn't require sudo)
echo ""
echo "Option 1: Installing Deno (recommended, no sudo required)..."
curl -fsSL https://deno.land/install.sh | sh

# Add to PATH for current session
export DENO_INSTALL="$HOME/.deno"
export PATH="$DENO_INSTALL/bin:$PATH"

# Add to shell profile
if [ -f "$HOME/.bashrc" ]; then
    if ! grep -q "DENO_INSTALL" "$HOME/.bashrc"; then
        echo "" >> "$HOME/.bashrc"
        echo "# Deno" >> "$HOME/.bashrc"
        echo 'export DENO_INSTALL="$HOME/.deno"' >> "$HOME/.bashrc"
        echo 'export PATH="$DENO_INSTALL/bin:$PATH"' >> "$HOME/.bashrc"
        echo "✓ Added Deno to ~/.bashrc"
    fi
fi

if [ -f "$HOME/.zshrc" ]; then
    if ! grep -q "DENO_INSTALL" "$HOME/.zshrc"; then
        echo "" >> "$HOME/.zshrc"
        echo "# Deno" >> "$HOME/.zshrc"
        echo 'export DENO_INSTALL="$HOME/.deno"' >> "$HOME/.zshrc"
        echo 'export PATH="$DENO_INSTALL/bin:$PATH"' >> "$HOME/.zshrc"
        echo "✓ Added Deno to ~/.zshrc"
    fi
fi

# Verify Deno installation
if command -v deno &> /dev/null; then
    DENO_VERSION=$(deno --version | head -n1)
    echo "✓ Deno installed: $DENO_VERSION"
    echo ""
    echo "🎉 Deno is ready to use!"
    echo "   Restart your terminal or run: source ~/.bashrc"
else
    echo "✗ Deno installation failed"
fi

echo ""
echo "Option 2: Upgrade Node.js (requires sudo)"
echo "To upgrade Node.js manually, run:"
echo "  curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -"
echo "  sudo apt-get install -y nodejs"
echo ""
echo "Or use nvm (Node Version Manager):"
echo "  curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash"
echo "  source ~/.bashrc"
echo "  nvm install 18"
echo "  nvm use 18"

