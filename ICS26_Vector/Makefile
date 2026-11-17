SOURCES	= \
	main.tex

# pdflatex needs -interaction=nonstopmode so a bad run reports and exits instead
# of stopping at a `?' prompt; -shell-escape runs minted and svg.
LATEX = pdflatex -shell-escape -interaction=nonstopmode

.PHONY: default all submission draft quick refs clean

# Default is the arXiv build: named authors, no ICS or ACM metadata.
default: all

all:
	$(LATEX) main
	bibtex main
	$(LATEX) main
	$(LATEX) main

# The ICS '27 submission: anonymous review format, venue metadata.
submission:
	$(LATEX) "\def\icssubmission{}\input{main}"
	bibtex main
	$(LATEX) "\def\icssubmission{}\input{main}"
	$(LATEX) "\def\icssubmission{}\input{main}"

# Former name of the default build, kept for scripts that call it.
draft: all

quick:
	$(LATEX) main

refs:
	bibtex main

clean:
	-rm -rf main.aux main.bbl main.blg main.dvi main.log main.pdf main.ps main.out _minted* *~

# The ICS '27 paper in the anonymous review format, written to alloy-ics27-review.pdf.
review:
	$(LATEX) "\def\icssubmission{}\input{main}"
	bibtex main
	$(LATEX) "\def\icssubmission{}\input{main}"
	$(LATEX) "\def\icssubmission{}\input{main}"
	cp main.pdf alloy-ics27-review.pdf
