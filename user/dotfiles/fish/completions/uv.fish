#
# ~/.config/fish/completions/uv.fish
#

if type -q uv
    uv generate-shell-completion fish | source
end
