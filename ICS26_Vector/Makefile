# Copyright 2026 ETH Zurich and the Alloy authors.

TEX_DEPS = main.tex draft_ics27.tex references.bib codepalette.tex codestyle.tex $(wildcard figures/*.pdf)

# pdflatex needs -interaction=nonstopmode so a bad run reports and exits instead
# of stopping at a `?' prompt. No -shell-escape needed (ACM TAPS compliant).
LATEX = pdflatex -interaction=nonstopmode

.PHONY: default all submission arxiv draft quick refs clean review check-review check-terms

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
	@python3 -c 'import re, subprocess, sys; terms = ("ETH Zurich", "Budanaz", "Hoefler", "ThrudPrimrose", "Ault", "beverin", "Daint"); find_leaks = lambda text: [t for t in terms if re.search(rf"(?<![A-Za-z]){re.escape(t)}(?![A-Za-z])", text, re.IGNORECASE)]; assert find_leaks("The default path remains.") == []; assert find_leaks("Generation ran on Ault.") == ["Ault"]; txt = subprocess.check_output(["pdftotext", "alloy-ics27-review.pdf", "-"], text=True); body = re.split(r"(?im)^\s*(?:(?:\d+\s+)?references\s*$$|\[\d+\]\s+[A-Z])", txt, maxsplit=1)[0]; leaks = find_leaks(body); count_pages = lambda text: len([p for p in text.rstrip("\x0c").split("\x0c") if re.sub(r"(?m)^\s*(ICS .*|Anon\.|\d+)\s*$$", "", p).strip()]); assert count_pages("body one\x0cbody two\x0cICS \u201927, June 5\n\n1277\n\n") == 2; pages = count_pages(body); msg = ", ".join(leaks) if leaks else "NONE"; print(f"Body pages before References: {pages} (limit: 11); Anonymity leaks: {msg}"); sys.exit(1 if (leaks or pages > 11) else 0)'

# Terminology lint: established terms, no coined or borrowed-redefined jargon,
# terms and acronyms defined at first use (see tools/check_terminology.py).
check-terms:
	@python3 tools/check_terminology.py
