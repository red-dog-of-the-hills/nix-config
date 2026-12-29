{
  description = "Machine configuration";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-26.11";

    nixos-wsl = {
      url = "github:nix-community/NixOS-WSL/release-26.11";
      inputs.nixpkgs.follows = "nixpkgs";
    };
  };

  outputs =
    { nixpkgs, nixos-wsl, ... }:
    let
      fromEnv =
        name:
        let
          value = builtins.getEnv name;
        in
        if value == "" then throw "${name} is not set. Run setup.py." else value;

      username = fromEnv "NIX_USERNAME";
      hostname = fromEnv "NIX_HOSTNAME";
    in
    {
      nixosConfigurations.wsl = nixpkgs.lib.nixosSystem {
        system = "x86_64-linux";
        specialArgs = { inherit username hostname; };
        modules = [
          nixos-wsl.nixosModules.default
          ./configuration.nix
        ];
      };
    };
}
