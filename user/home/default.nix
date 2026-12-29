{ username, homeDirectory, ... }:

{
  imports = [
    ./bash.nix
    ./fish.nix
    ./git.nix
    ./shell.nix
  ];

  home = {
    inherit username homeDirectory;
    stateVersion = "26.11";
  };

  programs.home-manager.enable = true;
}
