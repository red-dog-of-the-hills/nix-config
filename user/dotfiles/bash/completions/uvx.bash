#
# ~/.local/share/bash-completion/completions/uvx
#

if command -v uvx >/dev/null 2>&1; then
    eval "$(uvx --generate-shell-completion bash)"
fi
