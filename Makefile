# Results site. Plaintext lives in content/ (git-ignored); only ciphertext is published.
#
#   make init                    start content/ from the example in example/ (only when there is no content/)
#   make publish                 build, encrypt and force-push the site to gh-pages
#   make serve [PORT=8000]       build and preview on http://localhost:8000
#   make build                   build into _site/ only
#   make link P=dynamo           share link that opens a project without its password
#   make passwd P=dynamo [PW=..] new password for a project (or P=master); random if PW is empty
#   make rekey P=dynamo          new content key: revokes remembered keys and share links
#   make spec [RUN=stellar.12k]  print a run block for a page, filled by RUNSPEC (photo_tr utils/runspec.py in Dispatch-Bifrost)
#                                from the run's namelists and snapshots; without RUN the blank template
#   make refresh                 update status, snapshots, aux and sizes in every run card, and the run logs (publish does it too)
#   make runlog [RUN=stellar.6k] add new events to content/runlogs/<run>.md for every ```runlog``` block (or that run),
#                                by RUNLOG (photo_tr utils/runlog.py); lines already in a log stay as they are
#   make clean                   remove _site/ and the movie cache
#
# Settings of this machine go in local.mk (git-ignored), e.g. the Dispatch-Bifrost checkout whose
# photo_tr tools fill the run cards and run logs: DISPATCH = /path/to/dispatch-bifrost
# Without it the run cards and logs are kept as typed.

-include local.mk
PY   ?= python3
PORT ?= 8000
DISPATCH ?=
PHOTO_TR ?= $(DISPATCH)/experiments/photo_tr
DATA     ?= $(PHOTO_TR)/data
RUNSPEC  ?= $(PHOTO_TR)/utils/runspec.py
RUNLOG   ?= $(dir $(RUNSPEC))runlog.py
NOTOOL    = set DISPATCH in local.mk to a Dispatch-Bifrost checkout

.PHONY: help init build serve publish link passwd rekey spec refresh runlog clean
help:
	@sed -n '1,/^$$/p' Makefile | sed 's/^# \{0,1\}//'
init:
	@test ! -e content || { echo 'content/ exists: make init only starts a new one'; exit 1; }
	cp -r example content
	@echo 'next: set title and url in content/site.yml, then make serve'
build:
	$(PY) publish.py build
serve:
	$(PY) publish.py serve $(PORT)
publish: refresh
	$(PY) publish.py push
link:
	@test -n "$(P)" || { echo 'make link P=<project>'; exit 1; }
	@$(PY) publish.py link $(P)
passwd:
	@test -n "$(P)" || { echo 'make passwd P=<project|master> [PW=...]'; exit 1; }
	$(PY) publish.py passwd $(P) $(if $(PW),'$(PW)')
rekey:
	@test -n "$(P)" || { echo 'make rekey P=<project>'; exit 1; }
	$(PY) publish.py rekey $(P)
spec:
	@test -f $(RUNSPEC) || { echo 'no $(RUNSPEC): $(NOTOOL)'; exit 1; }
	@$(PY) $(RUNSPEC) --data $(DATA) $(if $(RUN),--format pages $(RUN),--template)
refresh: runlog
	@if [ -f $(RUNSPEC) ]; then $(PY) $(RUNSPEC) --data $(DATA) --refresh $(wildcard content/*/index.md); else echo 'run cards kept as typed: $(NOTOOL)'; fi
runlog:
	@if [ -f $(RUNLOG) ]; then $(PY) $(RUNLOG) --data $(DATA) $(if $(RUN),$(RUN) -o content/runlogs/$(RUN).md,--pages $(wildcard content/*/index.md) --out-dir content/runlogs); else echo 'run logs kept as typed: $(NOTOOL)'; fi
clean:
	rm -rf _site _site.tmp content/.cache
