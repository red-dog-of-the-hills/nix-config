_:

{
  programs.fish = {
    enable = true;

    interactiveShellInit = ''
      set -g fish_greeting

      # Restore the default cursor after each command.
      function __restore_cursor --on-event fish_postexec
          printf '\e[0 q'
      end
    '';
  };

  xdg.configFile."fish/functions/ptouch.fish".source = ../dotfiles/ptouch.fish;
}
