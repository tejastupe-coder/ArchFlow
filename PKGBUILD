# Maintainer: ArchFlow contributors
pkgname=archflow
pkgver=0.1.0
pkgrel=1
pkgdesc="Lightweight keyboard-first application launcher for Linux desktops"
arch=('any')
url="https://github.com/tejastupe-coder/ArchFlow"
license=('MIT')
depends=('python' 'gtk4' 'libadwaita' 'python-gobject' 'python-xdg')
makedepends=('python-setuptools')
optdepends=('wl-clipboard: copy calculator results on Wayland')
source=("$pkgname-$pkgver.tar.gz::https://github.com/tejastupe-coder/ArchFlow/archive/refs/tags/v$pkgver.tar.gz")
sha256sums=('SKIP')

package() {
  cd "$srcdir/ArchFlow-$pkgver"
  install -Dm644 LICENSE "$pkgdir/usr/share/licenses/$pkgname/LICENSE"
  install -Dm644 README.md "$pkgdir/usr/share/doc/$pkgname/README.md"
  python -m pip install --root="$pkgdir" --prefix=/usr --no-deps --no-build-isolation .
}
