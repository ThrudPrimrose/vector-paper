TEX_DEPS = main.tex draft_ics27.tex references.bib codepalette.tex codestyle.tex \
	figures/alloy_gemm_4color.pdf figures/alloy_cross_isa_lookup.pdf \
	figures/alloy_per_scope_sweep.pdf figures/transcendental_2x2_exp_log.pdf

# pdflatex needs -interaction=nonstopmode so a bad run reports and exits instead
# of stopping at a `?' prompt. No -shell-escape needed (ACM TAPS compliant).
LATEX = pdflatex -interaction=nonstopmode

.PHONY: default all submission arxiv draft quick refs clean review check-review

# Default is the ICS '27 submission: ACM sigconf, anonymous double-blind review format.
default: all

all: $(TEX_DEPS)
	$(LATEX) -jobname=main main
	bibtex main
	$(LATEX) -jobname=main main
	$(LATEX) -jobname=main main

# The arXiv version: named authors, no venue metadata (isolated jobname).
arxiv: $(TEX_DEPS)
	$(LATEX) -jobname=alloy-arxiv "\def\arxivversion{}\input{main}"
	bibtex alloy-arxiv
	$(LATEX) -jobname=alloy-arxiv "\def\arxivversion{}\input{main}"
	$(LATEX) -jobname=alloy-arxiv "\def\arxivversion{}\input{main}"

# Former name of the default build, kept for scripts that call it.
submission: all

draft: all

quick: $(TEX_DEPS)
	$(LATEX) -jobname=main main

refs:
	bibtex main

clean:
	-rm -rf main.aux main.bbl main.blg main.dvi main.log main.pdf main.ps main.out \
		alloy-arxiv.aux alloy-arxiv.bbl alloy-arxiv.blg alloy-arxiv.log alloy-arxiv.out \
		alloy-ics27-review.aux alloy-ics27-review.bbl alloy-ics27-review.blg alloy-ics27-review.log alloy-ics27-review.out \
		_minted* *~

# The ICS '27 paper in the anonymous review format, written to alloy-ics27-review.pdf.
review: $(TEX_DEPS)
	$(LATEX) -jobname=alloy-ics27-review "\def\icssubmission{}\input{main}"
	bibtex alloy-ics27-review
	$(LATEX) -jobname=alloy-ics27-review "\def\icssubmission{}\input{main}"
	$(LATEX) -jobname=alloy-ics27-review "\def\icssubmission{}\input{main}"

# Verify double-blind anonymity (outside References) and ICS '27 11-page body limit.
check-review: review
	@python3 -c 'import re, subprocess, sys; txt = subprocess.check_output(["pdftotext", "alloy-ics27-review.pdf", "-"], text=True); body = re.split(r"(?im)^\s*(?:(?:\d+\s+)?references\s*$$|\[\d+\]\s+[A-Z])", txt, maxsplit=1)[0]; leaks = [t for t in ("ETH Zurich", "Budanaz", "Hoefler", "ThrudPrimrose") if t.lower() in body.lower()]; pages = len(body.rstrip("\x0c").split("\x0c")); msg = ", ".join(leaks) if leaks else "NONE"; print(f"Body pages before References: {pages} (limit: 11); Anonymity leaks: {msg}"); sys.exit(1 if (leaks or pages > 11) else 0)'
