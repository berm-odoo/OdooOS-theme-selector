# Build the Odoo-OS Debian package on Ubuntu.
#
#   make build-deps   install the build tools with apt (through sudo; as root: make build-deps SUDO=)
#   make deb          build dist/odooos-theme-selector_<version>_all.deb
#   make lint         check the built package with lintian
#   make pdf          rebuild the shortcut import guide from its HTML (needs weasyprint)
#   make clean        remove the build output
#   make version      print the version about to be built
#
# The version comes from debian/changelog: add an entry there (dch -v X.Y.Z) and set the
# same __version__ in odooos_theme_selector/__init__.py; make deb refuses to build if they differ.

PACKAGE      := odooos-theme-selector
VERSION      := $(shell dpkg-parsechangelog --show-field Version 2>/dev/null)
APP_VERSION  := $(shell sed -n 's/^__version__ = "\(.*\)"$$/\1/p' odooos_theme_selector/__init__.py)
HOST_ARCH    := $(shell dpkg --print-architecture 2>/dev/null)
DIST_DIR     := dist
DEB          := $(DIST_DIR)/$(PACKAGE)_$(VERSION)_all.deb
# debhelper and dpkg-dev build the package (see Build-Depends in debian/control); lintian checks it.
BUILD_TOOLS  := debhelper dpkg-dev lintian
GUIDE_DIR    := docs/shortcuts-import
SUDO         ?= sudo

.PHONY: help build-deps deb lint pdf clean version check-tools check-version

help:
	@sed -n 's/^#   //p' $(firstword $(MAKEFILE_LIST))

build-deps:
	$(SUDO) apt-get install --yes $(BUILD_TOOLS)

check-tools:
	@command -v dpkg-buildpackage >/dev/null && command -v dh >/dev/null || { echo "dpkg-buildpackage or dh not found: run make build-deps first (Ubuntu)" >&2; exit 1; }

check-version: check-tools
	@test -n "$(VERSION)" || { echo "could not read the version from debian/changelog" >&2; exit 1; }
	@test "$(VERSION)" = "$(APP_VERSION)" || { echo "debian/changelog says $(VERSION), odooos_theme_selector/__init__.py says $(APP_VERSION): make them match" >&2; exit 1; }

deb: check-version
	dpkg-buildpackage --unsigned-source --unsigned-changes --build=binary
	mkdir -p $(DIST_DIR)
	mv ../$(PACKAGE)_$(VERSION)_all.deb ../$(PACKAGE)_$(VERSION)_$(HOST_ARCH).buildinfo ../$(PACKAGE)_$(VERSION)_$(HOST_ARCH).changes $(DIST_DIR)/
	@echo "Built $(DEB)"

lint:
	@test -f $(DEB) || { echo "$(DEB) not found: run make deb first" >&2; exit 1; }
	lintian --info $(DIST_DIR)/$(PACKAGE)_$(VERSION)_$(HOST_ARCH).changes

pdf:
	cd $(GUIDE_DIR) && weasyprint import-keyboard-shortcuts.html import-keyboard-shortcuts.pdf

clean:
	@if command -v dh >/dev/null; then debian/rules clean; fi
	rm -rf $(DIST_DIR)

version:
	@echo $(VERSION)
