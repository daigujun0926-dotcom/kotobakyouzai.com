#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
# Publish the existing URL structure and assets unchanged.
rm -rf dist
mkdir -p dist
cp -R index.html articles assets contact privacy robots.txt sitemap.xml tools dist/
test -f dist/index.html
test -f dist/articles/toys/index.html
test -f dist/articles/picture-books/index.html
test -f dist/assets/hero.webp
test ! -e dist/docs
test ! -e dist/tests
