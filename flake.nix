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
      packages = forAllSystems (
        pkgs:
        let
          # Only the generator itself, so that editing the README or the
          # tests doesn't rebuild the artwork.
          src = pkgs.lib.fileset.toSource {
            root = ./.;
            fileset = pkgs.lib.fileset.unions [
              ./topiary_logo
              ./pyproject.toml
            ];
          };

          # The generator has no runtime dependencies: Python alone suffices.
          svg = pkgs.runCommand "topiary-logo-svg" { nativeBuildInputs = [ pkgs.python3 ]; } ''
            cd ${src}
            PYTHONDONTWRITEBYTECODE=1 python -m topiary_logo.build $out
          '';

          # resvg renders SVG faithfully, but not CSS animation, so the logo's
          # butterfly is at rest; ImageMagick only bundles the favicon's sizes
          # into an ICO, stripped of timestamps to keep it reproducible.
          raster =
            pkgs.runCommand "topiary-logo-raster"
              {
                nativeBuildInputs = [
                  pkgs.resvg
                  pkgs.imagemagick
                ];
              }
              ''
                mkdir -p $out
                for size in 16 32 48; do
                  resvg -w $size -h $size ${svg}/favicon.svg $out/favicon-$size.png
                done
                magick $out/favicon-16.png $out/favicon-32.png $out/favicon-48.png -strip $out/favicon.ico
                resvg -w 180 -h 180 ${svg}/touch-icon.svg $out/apple-touch-icon.png
                for avatar in ball cube; do
                  resvg -w 512 -h 512 ${svg}/avatar-$avatar.svg $out/avatar-$avatar.png
                done
                resvg -w 1840 ${svg}/topiary-static.svg $out/topiary.png
              '';
        in
        {
          inherit svg raster;
          default = pkgs.symlinkJoin {
            name = "topiary-logo";
            paths = [
              svg
              raster
            ];
          };
        }
      );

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
