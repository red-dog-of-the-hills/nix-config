_:

{
  programs.bash = {
    enable = true;

    historyControl = [
      "ignoreboth"
      "erasedups"
    ];

    profileExtra = ''
      export GPG_TTY=$(tty)
    '';

    initExtra = ''
      ${builtins.readFile ../dotfiles/functions.bash}

      # Write history after every command.
      PROMPT_COMMAND="history -a''${PROMPT_COMMAND:+;$PROMPT_COMMAND}"

      # Restore the default cursor after each prompt.
      __restore_cursor() { printf '\e[0 q'; }
      PROMPT_COMMAND="$PROMPT_COMMAND;__restore_cursor"
    '';
  };
}
