{
  description = "Machine configuration";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-26.11";

    nixos-wsl = {
      url = "github:nix-community/NixOS-WSL/release-26.11";
      inputs.nixpkgs.follows = "nixpkgs";
    };

    home-manager = {
      url = "github:nix-community/home-manager/release-26.11";
      inputs.nixpkgs.follows = "nixpkgs";
    };
  };

  outputs =
    { nixpkgs, nixos-wsl, home-manager, ... }:
    let
      fromEnv =
        name:
        let
          value = builtins.getEnv name;
        in
        if value == "" then throw "${name} is not set. Run setup.py." else value;

      username = fromEnv "NIX_USERNAME";
      hostname = fromEnv "NIX_HOSTNAME";

      pkgs = nixpkgs.legacyPackages.x86_64-linux;
    in
    {
      nixosConfigurations.wsl = nixpkgs.lib.nixosSystem {
        system = "x86_64-linux";
        specialArgs = { inherit username hostname; };
        modules = [
          nixos-wsl.nixosModules.default
          ./nixos/configuration.nix
        ];
      };

      homeConfigurations.default = home-manager.lib.homeManagerConfiguration {
        pkgs = nixpkgs.legacyPackages.${builtins.currentSystem};
        extraSpecialArgs = {
          inherit username;
          homeDirectory = fromEnv "NIX_HOME_DIRECTORY";
        };
        modules = [
          ./home
          (
            { pkgs, lib, ... }:
            {
              targets.genericLinux.enable = lib.mkDefault (
                pkgs.stdenv.hostPlatform.isLinux && !builtins.pathExists /etc/NIXOS
              );
            }
          )
        ];
      };

      packages = nixpkgs.lib.genAttrs [ "x86_64-linux" "aarch64-linux" "aarch64-darwin" ] (system: {
        inherit (home-manager.packages.${system}) home-manager;
      });

      formatter.x86_64-linux = pkgs.nixfmt-tree;

      devShells.x86_64-linux.default = pkgs.mkShellNoCC {
        packages = with pkgs; [
          deadnix
          nil
          nixfmt
          statix
        ];
      };
    };
}
