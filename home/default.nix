{ username, homeDirectory, ... }:

{
  imports = [ ./git.nix ];

  home = {
    inherit username homeDirectory;
    stateVersion = "26.11";
  };

  programs.home-manager.enable = true;
}
