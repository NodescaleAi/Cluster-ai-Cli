#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

REPO_URL="https://github.com/NodescaleAi/Cluster-ai-Cli.git"
INSTALL_DIR="$HOME/.local/share/clusterai-cli"
BIN_DIR="$HOME/.local/bin"

command -v python >/dev/null 2>&1 || {
  echo "Python is required. Run: pkg install python" >&2
  exit 1
}
command -v git >/dev/null 2>&1 || {
  echo "Git is required. Run: pkg install git" >&2
  exit 1
}

mkdir -p "$HOME/.local/share" "$BIN_DIR"
if [ -d "$INSTALL_DIR/.git" ]; then
  git -C "$INSTALL_DIR" pull --ff-only
else
  git clone "$REPO_URL" "$INSTALL_DIR"
fi

cat > "$BIN_DIR/clusterai" <<EOF
#!/data/data/com.termux/files/usr/bin/sh
exec python "$INSTALL_DIR/clusterai_cli.py" "\$@"
EOF
chmod 755 "$BIN_DIR/clusterai"

case ":$PATH:" in
  *":$BIN_DIR:"*) ;;
  *)
    echo "Add this to ~/.bashrc: export PATH=\"\$HOME/.local/bin:\$PATH\""
    ;;
esac

echo "Cluster AI CLI installed."
echo "Set CLUSTERAI_CORE_DIR to your Cluster-ai source directory, then run: clusterai"
