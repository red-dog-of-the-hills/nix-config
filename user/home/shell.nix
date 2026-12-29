# Shared by bash and fish.
_:

{
  home.sessionVariables = {
    PAGER = "less";
    NIX_PAGER = "cat";
    LESS = "-R";
    COLORTERM = "truecolor";
    BAT_PAGER = "";
    MANPAGER = "sh -c 'col -bx | bat --language=man --style=plain --paging=always'";
  };

  home.shellAliases = {
    cat = "bat";
    ls = "lsd -lAX --group-dirs first";
  };

  programs = {
    bat.enable = true;

    lsd = {
      enable = true;
      # Keep only the aliases defined above.
      enableBashIntegration = false;
      enableFishIntegration = false;
    };

    fd.enable = true;
    ripgrep.enable = true;

    fzf = {
      enable = true;
      defaultCommand = "fd --type f --hidden --follow --exclude .git";
      # Ctrl-T: files, with a preview.
      fileWidget = {
        command = "fd --type f --hidden --follow --exclude .git";
        options = [ "--preview 'bat -n --color=always --line-range :200 {}'" ];
      };
      # Alt-C: directories.
      changeDirWidget.command = "fd --type d --hidden --follow --exclude .git";
      defaultOptions = [
        "--height 40%"
        "--layout=reverse"
        "--border"
      ];
    };

    direnv = {
      enable = true;
      nix-direnv.enable = true;
    };

    starship.enable = true;

    helix = {
      enable = true;
      defaultEditor = true;
    };
  };

  xdg.configFile = {
    "starship.toml".source = ../dotfiles/starship.toml;
    "helix/config.toml".source = ../dotfiles/helix.toml;
  };
}
