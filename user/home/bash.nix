{ lib, ... }:

let
  completionsDir = ../dotfiles/bash/completions;
  completions = lib.filterAttrs (name: type: type == "regular" && lib.hasSuffix ".bash" name) (
    builtins.readDir completionsDir
  );
in
{
  programs.bash = {
    enable = true;

    historyControl = [
      "ignoreboth"
      "erasedups"
    ];

    initExtra = lib.mkMerge [
      (lib.mkOrder 50 (builtins.readFile ../dotfiles/bash/init.bash))
      (builtins.readFile ../dotfiles/bash/post.bash)
    ];
  };

  home.file = {
    ".bash_functions".source = ../dotfiles/bash/functions.bash;
  };

  xdg.dataFile = lib.mapAttrs' (
    name: _:
    lib.nameValuePair "bash-completion/completions/${lib.removeSuffix ".bash" name}" {
      source = completionsDir + "/${name}";
    }
  ) completions;
}
