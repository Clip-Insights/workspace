.DEFAULT_GOAL := help
.PHONY: help setup pull status doctor verify

help:
	@echo 'make setup [PROFILE=name] [DEPS=0]  Clone the repositories and install dependencies'
	@echo 'make pull                           Bring every clean checkout on main up to date'
	@echo 'make status                         Show how each checkout differs from GitHub'
	@echo 'make doctor                         Check the required tools'
	@echo 'make verify                         Check generated guides and shared copies'
	@echo 'Profiles: full (default), frontend, backend, web-app, main-site, chrome-extension'

export PROFILE
setup:
	@./scripts/workspace setup $(if $(PROFILE),--profile "$$PROFILE") $(if $(filter 0,$(DEPS)),--no-deps)
pull status doctor verify:
	@./scripts/workspace $@
