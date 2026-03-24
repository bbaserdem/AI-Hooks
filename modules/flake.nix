{inputs, ...}: {
  # Flake setup utilities
  flake-file.inputs = {
    flake-parts.url = "github:hercules-ci/flake-parts";
    flake-file.url = "github:vic/flake-file";
    import-tree.url = "github:vic/import-tree";
    allfollow.url = "github:spikespaz/allfollow";
    pkgs-by-name.url = "github:drupol/pkgs-by-name-for-flake-parts";
    packages = {
      url = "path:./packages";
      flake = false;
    };
  };

  # Flake-parts modules for utilities
  imports = [
    inputs.flake-file.flakeModules.dendritic
    inputs.flake-file.flakeModules.allfollow
    inputs.flake-parts.flakeModules.modules
    inputs.pkgs-by-name.flakeModule
  ];

  # Systems we want to build for
  systems = [
    "aarch64-darwin"
    "aarch64-linux"
    "x86_64-darwin"
    "x86_64-linux"
  ];

  # Export configured derivations as packages
  perSystem = {...}: {
    pkgsDirectory = inputs.packages;
  };
}
