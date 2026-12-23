"""Generate versioned local package-manager manifests from tested binaries."""

import hashlib
import sys
import tarfile
from pathlib import Path


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def generate(root, version):
    base = f"https://github.com/Endeavoury/ArchiYAML/releases/download/v{version}"
    prefix = "archiyaml-" + version
    windows = root / f"{prefix}-windows-x86_64.exe"
    mac = next(root.glob(prefix + "-darwin-*"))
    linux = root / f"{prefix}-linux-x86_64"
    for path in (linux, mac, windows):
        if not path.is_file() or not path.stat().st_size:
            raise ValueError(f"Missing native CLI {path}")

    def block(path, os_name, cpu):
        archive = path.with_suffix(path.suffix + ".tar.gz")
        with tarfile.open(archive, "w:gz") as output:
            info = output.gettarinfo(str(path), arcname="archiyaml")
            info.mode = 0o755
            with path.open("rb") as stream:
                output.addfile(info, stream)
            output.add(root / "LICENSE", arcname="LICENSE")
        return f'''  on_{os_name} do
    on_{cpu} do
      url "{base}/{archive.name}"
      sha256 "{checksum(archive)}"
    end
  end'''

    mac_block = block(mac, "macos", "arm" if mac.name.endswith("arm64") else "intel")
    linux_block = block(linux, "linux", "intel")
    (root / "archiyaml.rb").write_text(f'''class Archiyaml < Formula
  desc "Model and validate ArchiMate architectures in YAML"
  homepage "https://github.com/Endeavoury/ArchiYAML"
  version "{version}"
{mac_block}
{linux_block}

  def install
    bin.install "archiyaml"
  end

  test do
    assert_match version.to_s, shell_output("#{{bin}}/archiyaml --version")
  end
end
''')
    (
        root / "Endeavoury.ArchiYAML.yaml"
    ).write_text(f"""PackageIdentifier: Endeavoury.ArchiYAML
PackageVersion: {version}
PackageLocale: en-US
Publisher: Endeavoury
PackageName: ArchiYAML
License: ArchiYAML Source-Available License 1.0
LicenseUrl: https://github.com/Endeavoury/ArchiYAML/blob/v{version}/LICENSE.md
ShortDescription: Model and validate ArchiMate architectures in YAML.
InstallerType: portable
Commands:
  - archiyaml
Installers:
  - Architecture: x64
    InstallerUrl: {base}/{windows.name}
    InstallerSha256: {checksum(windows).upper()}
ManifestType: singleton
ManifestVersion: 1.6.0
""")


if __name__ == "__main__":
    generate(Path(sys.argv[1]), sys.argv[2])
