{
  description = "Generator for the Topiary logo and related artwork";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { nixpkgs, ... }:
    let
      systems = [
        "x86_64-linux"
        "aarch64-linux"
        "x86_64-darwin"
        "aarch64-darwin"
      ];
      forAllSystems = f: nixpkgs.lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});
    in
    {
      devShells = forAllSystems (pkgs: {
        # Nix supplies the interpreter and uv; uv manages the (pure Python)
        # development dependencies from uv.lock, so the same workflow works
        # outside Nix too.
        default = pkgs.mkShell {
          packages = [
            pkgs.python3
            pkgs.uv
          ];
          env = {
            UV_PYTHON = pkgs.python3.interpreter;
            UV_PYTHON_DOWNLOADS = "never";
          };
        };
      });
    };
}
