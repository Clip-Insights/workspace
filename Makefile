.DEFAULT_GOAL := help
.PHONY: help setup sync update status doctor verify

help:
	@echo 'make setup [PROFILE=name] [DEPS=0]  Save the profile, check out its pins, install dependencies'
	@echo 'make sync                           Restore the recorded pins'
	@echo 'make update [ACCEPT="names"]        Move to origin/main and stage the new pins'
	@echo 'make status                         Show each checkout against its pin'
	@echo 'make doctor                         Check the required tools'
	@echo 'make verify                         Check pins, generated guides and shared copies'
	@echo 'Profiles: full (default), frontend, backend, web-app, main-site, chrome-extension'
	@echo 'PROFILE=name works with every command. Only setup saves it.'

export PROFILE ACCEPT
setup sync update status doctor verify:
	@./scripts/workspace $@ $(if $(PROFILE),--profile "$$PROFILE") $(if $(filter setup-0,$@-$(DEPS)),--no-deps) $(if $(and $(filter update,$@),$(ACCEPT)),--accept "$$ACCEPT")
