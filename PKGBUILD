# Maintainer: ArchFlow contributors
pkgname=archflow
pkgver=0.1.0
pkgrel=1
pkgdesc="Lightweight keyboard-first application launcher for Linux desktops"
arch=('any')
url="https://github.com/tejastupe-coder/ArchFlow"
license=('MIT')
depends=('gtk4' 'libadwaita' 'python' 'python-gobject' 'python-pyxdg' 'xdg-utils')
makedepends=('git' 'python-build' 'python-installer' 'python-setuptools')
optdepends=('wl-clipboard: copy calculator results directly on Wayland')
_commit='d02864c7a99a731ef2f78fbd5dea47da1637c186'
source=("$pkgname::git+https://github.com/tejastupe-coder/ArchFlow.git#commit=$_commit")
sha256sums=('SKIP')

build() {
  cd "$srcdir/$pkgname"
  python -m build --wheel --no-isolation
}

check() {
  cd "$srcdir/$pkgname"
  python -m unittest discover -s tests -v
}

package() {
  cd "$srcdir/$pkgname"
  python -m installer --destdir="$pkgdir" dist/*.whl
  install -Dm644 LICENSE "$pkgdir/usr/share/licenses/$pkgname/LICENSE"
  install -Dm644 README.md "$pkgdir/usr/share/doc/$pkgname/README.md"
  install -Dm644 data/io.github.tejastupe_coder.ArchFlow.desktop \
    "$pkgdir/usr/share/applications/io.github.tejastupe_coder.ArchFlow.desktop"
}
