# Disable greeting
set -g fish_greeting

# Restore default cursor after each prompt
function __restore_cursor --on-event fish_postexec
    printf '\e[0 q'
end
