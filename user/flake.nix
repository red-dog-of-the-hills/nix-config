{
  description = "User configuration";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-26.11";

    home-manager = {
      url = "github:nix-community/home-manager/release-26.11";
      inputs.nixpkgs.follows = "nixpkgs";
    };
  };

  outputs =
    { nixpkgs, home-manager, ... }:

    {
      homeConfigurations.default = home-manager.lib.homeManagerConfiguration {
        pkgs = nixpkgs.legacyPackages.${builtins.currentSystem};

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
    };
}
