_:

let
  requiredEnv =
    name:
    let
      value = builtins.getEnv name;
    in
    if value == "" then throw "${name} is not set. Run setup.py." else value;
in
{
  _module.args = {
    inherit requiredEnv;
  };

  imports = [
    ./bash.nix
    ./bat.nix
    ./direnv.nix
    ./fd.nix
    ./fish.nix
    ./fzf.nix
    ./git.nix
    ./helix.nix
    ./lsd.nix
    ./profile.nix
    ./ripgrep.nix
    ./starship.nix
  ];

  home = {
    username = requiredEnv "NIX_USERNAME";
    homeDirectory = requiredEnv "NIX_HOME_DIRECTORY";
    stateVersion = "26.11";
  };

  programs.home-manager = {
    enable = true;
  };

  news.display = "silent";
}
