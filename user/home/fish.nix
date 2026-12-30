{ lib, ... }:

let
  fishFiles =
    prefix: dir:
    lib.mapAttrs' (name: _: lib.nameValuePair "${prefix}/${name}" { source = dir + "/${name}"; }) (
      lib.filterAttrs (name: type: type == "regular" && lib.hasSuffix ".fish" name) (builtins.readDir dir)
    );
in
{
  programs.fish = {
    enable = true;
    interactiveShellInit = builtins.readFile ../dotfiles/fish/init.fish;
  };

  xdg.configFile = lib.mkMerge [
    (fishFiles "fish/functions" ../dotfiles/fish/functions)
    (fishFiles "fish/completions" ../dotfiles/fish/completions)
  ];
}
