{
  pkgs,
  username,
  hostname,
  ...
}:

{
  wsl.enable = true;
  wsl.defaultUser = username;

  networking.hostName = hostname;

  environment.systemPackages = with pkgs; [
    curl
    git
    gnupg
    less
    openssh
    python3
    unzip
    util-linux
    wget
  ];

  nix.settings.experimental-features = [
    "nix-command"
    "flakes"
  ];

  security.sudo.extraConfig = ''
    Defaults env_keep += "WSL_DISTRO_NAME"
  '';

  system.stateVersion = "26.11";
}
