[[ ${PROMPT_COMMAND:-} == *"history -a"* ]] ||
    PROMPT_COMMAND="history -a${PROMPT_COMMAND:+;$PROMPT_COMMAND}"

# Restore default cursor after each prompt
if ! declare -F __restore_cursor >/dev/null; then
    __restore_cursor() { printf '\e[0 q'; }
    PROMPT_COMMAND="${PROMPT_COMMAND:+${PROMPT_COMMAND};}__restore_cursor"
fi
