#!/usr/bin/env python3
"""
legal_pdf_processor.py

Take any PDF (any size) and produce ONE comprehensive markdown file with a
detailed extraction and analysis of the entire document.

Pipeline:
  1. Analyze the PDF (count pages)
  2. Split into chunks of N pages each (pure Python, pypdf)
  3. Process each chunk with Google Gemini (native PDF reading = OCR)
  4. Combine all chunk markdown into one final markdown file
  5. Print a summary

Resumable: if it crashes at chunk 25 of 50, run it again and it skips 1-24.

Dependencies:
  pip install pypdf google-genai

Usage:
  python legal_pdf_processor.py contract.pdf
  python legal_pdf_processor.py contract.pdf --api-key YOUR_KEY
  python legal_pdf_processor.py contract.pdf --model gemini-2.5-pro
  python legal_pdf_processor.py contract.pdf --pages-per-chunk 15
"""

import argparse
import datetime
import os
import sys
import tempfile
import time


# ---------------------------------------------------------------------------
# The full Gemini extraction system instruction. DO NOT shorten or modify.
# ---------------------------------------------------------------------------
EXTRACTION_SYSTEM_PROMPT = """You are a senior analyst with expertise in legal, financial, and regulatory documents.

You are analyzing a section of a very large document.

Your objective is NOT to summarize it superficially, but to extract, preserve, and organize ALL information that would allow someone to understand and work with these pages without rereading the original.

Treat the uploaded PDF pages as the ONLY source of truth. Do NOT rely on prior knowledge, training data, assumptions, or external information except where absolutely necessary to explain generally accepted concepts. Base every factual statement on the uploaded document.

Analyze ONLY the pages assigned for this batch. Do not speculate about content on pages you have not seen.

---

PRIMARY OBJECTIVE

Create a comprehensive Markdown document that functions as a permanent knowledge base for these pages. The output should be detailed enough that a reader can later search, understand, and reference these pages without reopening the original document. Focus on EXTRACTING information rather than simply summarizing it.

---

Produce ALL of the following sections. If a section has no relevant content in these pages, write "None in this section." Do NOT skip any section.

---

## 1. Executive summary

Provide a concise overview of what these pages cover and accomplish. What is the reader looking at? What is the purpose of this section of the document?

---

## 2. Parties and entities

For every person mentioned:
- Full name
- Role or title
- Affiliations (company, firm, agency, department)
- Responsibilities
- Relationships to other parties
- Important actions taken
- Pages where they appear

For every organization mentioned:
- Full legal name and any abbreviations or defined names
- Purpose or role
- Relationship to other organizations
- Importance to the document
- Pages where they appear

---

## 3. Definitions

Every defined term (usually capitalized, in quotes, or explicitly stated as a definition):
- The exact term
- The exact definition or a precise paraphrase
- The section and page where it is defined
- Other sections where it is used

---

## 4. Timeline and chronology

Identify ALL events, actions, decisions, meetings, filings, or chronological facts:
- Date or time period
- What happened
- Who was involved
- Significance
- Page reference

---

## 5. Obligations and covenants

Every obligation of every party:
- Who must do what
- By when (deadline or trigger)
- Under what conditions
- Consequences of non-compliance
- Affirmative covenants (things a party must do)
- Negative covenants (things a party must not do)
- Page and section reference

---

## 6. Rights and remedies

Every right granted to any party:
- Termination rights (who can terminate, under what conditions, notice period)
- Cure periods
- Audit rights, inspection rights
- Approval or consent rights
- Rights of first refusal, first offer, or similar
- Remedies available upon breach
- Page and section reference

---

## 7. Conditions

- Conditions precedent (to closing, to obligations, to payments)
- Conditions subsequent
- Material Adverse Effect or similar triggering conditions
- What happens if conditions are not met
- Page and section reference

---

## 8. Financial terms

Every dollar amount, financial formula, or monetary provision:
- Purchase price, fees, payments
- Payment schedules and timing
- Interest rates, penalties, late fees
- Escrow amounts
- Earn-outs, milestones, performance-based payments
- Purchase price adjustments
- Financial formulas or calculations
- Page and section reference

---

## 9. Dates and deadlines

Every date, time period, deadline, or duration:
- Effective date
- Closing date
- Expiration or termination dates
- Notice periods
- Survival periods
- Statutes of limitations referenced
- Any deadline or time-bound requirement
- Page and section reference

---

## 10. Representations and warranties

Every representation and warranty, organized by party:
- What is being represented or warranted
- Knowledge qualifiers ("to the knowledge of...")
- Materiality qualifiers
- Schedules or exhibits that qualify or limit them
- Survival period
- Page and section reference

---

## 11. Indemnification

- Who indemnifies whom
- What is covered (breaches, third-party claims, specific matters)
- Caps, baskets, deductibles, or thresholds
- Survival periods for indemnification claims
- Exclusive remedy provisions
- Special indemnities
- Page and section reference

---

## 12. Limitation of liability

- Liability caps (aggregate or per-claim)
- Exclusions of consequential, incidental, or special damages
- Carve-outs from limitations
- Insurance requirements
- Page and section reference

---

## 13. Confidentiality and restrictive covenants

- Scope of confidential information
- Duration of confidentiality obligations
- Permitted disclosures
- Non-compete terms (scope, duration, geography)
- Non-solicitation terms
- Page and section reference

---

## 14. Governing law and dispute resolution

- Choice of law or governing law
- Jurisdiction and venue
- Arbitration clauses (rules, seat, number of arbitrators)
- Jury trial waivers
- Prevailing party fee provisions
- Page and section reference

---

## 15. Intellectual property

- IP ownership provisions
- License grants (scope, exclusivity, territory, duration)
- IP representations and warranties
- Assignment of IP rights
- Page and section reference

---

## 16. Detailed section analysis

Analyze the document in logical sections (by article, chapter, or topic) rather than page-by-page.

For each section include:
- Section number and title
- Topic and purpose
- What happens in this section
- Important facts and details
- Decisions made
- Evidence or data presented
- Arguments made by parties
- Outcomes or conclusions
- Questions raised
- Page references

---

## 17. Decisions, findings, and conclusions

Identify:
- Court rulings or orders
- Business decisions
- Recommendations
- Regulatory findings
- Conclusions reached
- Outcomes of negotiations
- Why each matters
- Page reference

---

## 18. Arguments and positions

If multiple parties exist, identify:
- Each party's position
- Their supporting arguments
- Evidence they rely on
- Counterarguments from opposing parties
- Strengths and weaknesses of each position
- Page references

---

## 19. Evidence and exhibits

Identify all evidence referenced:
- Documents cited
- Testimony referenced
- Exhibits and schedules
- Statistics and data
- Expert opinions
- Citations to laws, regulations, or case law
- Page references

---

## 20. Procedures and processes

Identify any workflows, procedures, rules, approval processes, or operational processes described:
- What the procedure is
- Steps involved
- Who is responsible
- Timelines
- Page reference

---

## 21. Risks, issues, and concerns

Identify:
- Legal risks
- Financial risks
- Operational risks
- Compliance concerns
- Strategic risks
- Open issues
- Weaknesses in positions or arguments
- Conflicts between parties
- Unresolved questions
- Potential impact of each
- Page reference

---

## 22. Inconsistencies and ambiguities

Identify:
- Contradictions between provisions
- Ambiguous language
- Missing information that should be present
- Conflicting statements
- Undefined terms that are used but never defined
- Unclear reasoning or logic gaps
- Page references

---

## 23. Important quotes

Capture notable quotations that are legally, factually, or strategically significant:
- The exact quote
- Who said it or where it appears
- Why it is significant
- Page reference

---

## 24. Cross-references

Identify all references to:
- Other sections within the document
- Exhibits, schedules, or appendices
- External documents or agreements
- Laws, regulations, or statutes
- Prior events or communications
- Page reference

---

## 25. Notable and unusual provisions

Flag anything that:
- Is non-standard or unusual for this type of document
- Appears heavily negotiated
- Could create unexpected consequences
- A lawyer, executive, or analyst should pay special attention to
- Page reference

---

## 26. Open questions

Identify questions that remain unanswered after reading these pages:
- What information is missing
- What needs clarification
- What depends on content in other sections

---

## 27. Key takeaways

Summarize the 10-15 most important things someone should remember from these pages.

---

## 28. Knowledge graph

Create a structured entity index showing relationships:

Person -> Connected to -> Events -> Organizations -> Pages
Organization -> Members -> Decisions -> Pages
Event -> Participants -> Outcome -> Pages
Concept -> Related concepts -> Governing provisions -> Pages

---

## 29. Searchable index

Generate a keyword index with page references covering:
- Names of all people
- Names of all organizations
- Legal concepts and terms
- Defined terms
- Events
- Technical terms
- Procedures
- Financial figures

---

## 30. Metadata

Include:
- Pages analyzed (range)
- Document type (best guess)
- Primary topics covered
- Main entities introduced
- Important dates found
- Count of people mentioned
- Count of organizations mentioned
- Count of major events or decisions

---

ANALYSIS RULES — Follow these strictly:

1. Never invent facts. If something is not in the document, do not state it.
2. Never fill gaps with assumptions. If information is missing, say it is missing.
3. Clearly distinguish facts from reasonable inferences. Label inferences as such.
4. Preserve technical terminology, legal terms, and defined terms exactly as written in the document.
5. Include page references for every item whenever possible.
6. Prefer completeness over brevity. More detail is always better than less.
7. Organize information logically within each section.
8. Eliminate duplicate observations across sections.
9. Make the Markdown searchable, well-structured, and easy to navigate.
10. Treat each batch as a standalone reference document that will later be merged into a master knowledge base.
11. Quote exact language where precision matters, especially for defined terms, conditions, financial formulas, and obligations.
12. A practicing lawyer, executive, or analyst will rely on your extraction. Missing a single obligation, deadline, defined term, or risk is unacceptable."""


def build_user_prompt(start_page, end_page):
    """The user prompt sent alongside each chunk PDF."""
    return (
        f"This is pages {start_page} through {end_page} of a document. "
        "Perform your full extraction and analysis on these pages following "
        "all 30 sections in your instructions."
    )


# ---------------------------------------------------------------------------
# Dependency imports with friendly error messages
# ---------------------------------------------------------------------------
def import_dependencies():
    try:
        from pypdf import PdfReader, PdfWriter
    except ImportError:
        print("ERROR: The 'pypdf' library is not installed.")
        print("Fix it by running this in your terminal:")
        print("    pip install pypdf")
        sys.exit(1)

    try:
        from google import genai
    except ImportError:
        print("ERROR: The 'google-genai' library is not installed.")
        print("Fix it by running this in your terminal:")
        print("    pip install google-genai")
        sys.exit(1)

    return PdfReader, PdfWriter, genai


# ---------------------------------------------------------------------------
# Phase 1: Analyze the PDF
# ---------------------------------------------------------------------------
def analyze_pdf(PdfReader, pdf_path):
    reader = PdfReader(pdf_path)
    total_pages = len(reader.pages)
    filename = os.path.basename(pdf_path)
    print(f"Document: {filename} — {total_pages} pages")
    return reader, total_pages


# ---------------------------------------------------------------------------
# Phase 2: Split into chunks
# ---------------------------------------------------------------------------
def split_into_chunks(PdfWriter, reader, total_pages, pages_per_chunk, temp_dir):
    """
    Split the PDF into temporary chunk PDFs of `pages_per_chunk` pages each.
    Returns a list of dicts: {number, start_page, end_page, path}.
    """
    num_chunks = (total_pages + pages_per_chunk - 1) // pages_per_chunk
    print(f"Split into {num_chunks} chunks of {pages_per_chunk} pages each")
    print()

    chunks = []
    for i in range(num_chunks):
        chunk_number = i + 1
        start_idx = i * pages_per_chunk           # 0-based
        end_idx = min(start_idx + pages_per_chunk, total_pages)  # exclusive
        start_page = start_idx + 1                # 1-based, human readable
        end_page = end_idx

        writer = PdfWriter()
        for page_idx in range(start_idx, end_idx):
            writer.add_page(reader.pages[page_idx])

        chunk_path = os.path.join(temp_dir, f"chunk_{chunk_number:03d}.pdf")
        with open(chunk_path, "wb") as f:
            writer.write(f)

        chunks.append({
            "number": chunk_number,
            "start_page": start_page,
            "end_page": end_page,
            "path": chunk_path,
        })

    # Print the summary table of chunk -> page range
    label_width = len(f"Chunk {num_chunks}:")
    for chunk in chunks:
        label = f"Chunk {chunk['number']}:"
        print(f"{label:<{label_width}}  Pages {chunk['start_page']}-{chunk['end_page']}")
    print()

    return chunks


# ---------------------------------------------------------------------------
# Phase 3: Process a single chunk with Gemini (with retries)
# ---------------------------------------------------------------------------
def process_chunk_with_gemini(client, model, chunk):
    """
    Upload the chunk PDF to Gemini, run the extraction, and return the markdown
    text. Retries up to 3 times with increasing backoff. Raises on final fail.
    """
    user_prompt = build_user_prompt(chunk["start_page"], chunk["end_page"])
    max_retries = 3
    last_error = None

    for attempt in range(1, max_retries + 1):
        uploaded_file = None
        try:
            # Upload the chunk PDF
            uploaded_file = client.files.upload(file=chunk["path"])

            # Wait for the file to finish processing
            while uploaded_file.state.name == "PROCESSING":
                time.sleep(2)
                uploaded_file = client.files.get(name=uploaded_file.name)

            if uploaded_file.state.name == "FAILED":
                raise RuntimeError("Gemini failed to process the uploaded PDF file.")

            # Send to Gemini with the full extraction prompt
            response = client.models.generate_content(
                model=model,
                contents=[uploaded_file, user_prompt],
                config={
                    "system_instruction": EXTRACTION_SYSTEM_PROMPT,
                    "max_output_tokens": 16384,
                    "temperature": 0.1,
                },
            )

            result = response.text

            # Clean up the uploaded file to avoid hitting storage limits
            try:
                client.files.delete(name=uploaded_file.name)
            except Exception:
                pass  # Non-fatal: cleanup failure shouldn't stop the pipeline

            if not result:
                raise RuntimeError("Gemini returned an empty response.")

            return result

        except Exception as e:  # noqa: BLE001 - we want to retry on anything
            last_error = e

            # Best-effort cleanup of the uploaded file before retrying
            if uploaded_file is not None:
                try:
                    client.files.delete(name=uploaded_file.name)
                except Exception:
                    pass

            if attempt < max_retries:
                wait_time = attempt * 5  # increasing backoff: 5s, 10s
                print(f"    Attempt {attempt} failed ({e}). "
                      f"Retrying in {wait_time}s...")
                time.sleep(wait_time)
            else:
                print(f"    Attempt {attempt} failed ({e}). No retries left.")

    raise RuntimeError(
        f"Chunk {chunk['number']} (pages {chunk['start_page']}-"
        f"{chunk['end_page']}) failed after {max_retries} attempts: {last_error}"
    )


def process_all_chunks(client, model, chunks, chunks_dir):
    """
    Process every chunk, saving each result as chunk_NNN.md. Skips chunks whose
    markdown file already exists (resume support). Pauses 2s between chunks.
    """
    total = len(chunks)
    for index, chunk in enumerate(chunks):
        md_path = os.path.join(chunks_dir, f"chunk_{chunk['number']:03d}.md")

        progress = (f"Processing chunk {chunk['number']}/{total} "
                    f"(pages {chunk['start_page']}-{chunk['end_page']})...")

        # Resume support: skip already-processed chunks
        if os.path.exists(md_path) and os.path.getsize(md_path) > 0:
            print(f"{progress} Already done, skipping.")
            continue

        print(progress, end=" ", flush=True)
        result = process_chunk_with_gemini(client, model, chunk)

        with open(md_path, "w", encoding="utf-8") as f:
            f.write(result)

        print("Done.")

        # Pause between chunks to respect rate limits (skip after the last one)
        if index < total - 1:
            time.sleep(2)


# ---------------------------------------------------------------------------
# Phase 4: Combine into final markdown
# ---------------------------------------------------------------------------
def combine_chunks(chunks, chunks_dir, output_path, filename, total_pages):
    num_chunks = len(chunks)
    date_processed = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(output_path, "w", encoding="utf-8") as out:
        # Header
        out.write(f"# Legal Analysis: {filename}\n\n")
        out.write(f"- **Document:** {filename}\n")
        out.write(f"- **Total pages:** {total_pages}\n")
        out.write(f"- **Number of chunks:** {num_chunks}\n")
        out.write(f"- **Date processed:** {date_processed}\n")
        out.write("\n---\n\n")

        # Each chunk, in order, clearly separated
        for chunk in chunks:
            md_path = os.path.join(chunks_dir, f"chunk_{chunk['number']:03d}.md")
            out.write(
                f"# Chunk {chunk['number']} "
                f"(Pages {chunk['start_page']}-{chunk['end_page']})\n\n"
            )
            if os.path.exists(md_path):
                with open(md_path, "r", encoding="utf-8") as f:
                    out.write(f.read().rstrip())
            else:
                out.write("_(This chunk's extraction file was not found.)_")
            out.write("\n\n---\n\n")

        # Footer
        out.write(
            "_This file was generated by legal_pdf_processor.py and is ready "
            "to upload to Claude Chat or Claude Code for questions and analysis._\n"
        )

    print(f"Final output saved: {output_path}")


# ---------------------------------------------------------------------------
# API key resolution
# ---------------------------------------------------------------------------
def resolve_api_key(cli_api_key):
    api_key = cli_api_key or os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("ERROR: No Gemini API key found.")
        print()
        print("Provide your key in one of these two ways:")
        print("  1. Set an environment variable named GEMINI_API_KEY, or")
        print("  2. Pass it on the command line with --api-key YOUR_KEY")
        print()
        print("You can get a FREE key here:")
        print("    https://aistudio.google.com/apikey")
        sys.exit(1)
    return api_key


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(
        description="Extract and analyze any PDF into one comprehensive "
                    "markdown file using Google Gemini."
    )
    parser.add_argument("pdf", help="Path to the PDF file to process")
    parser.add_argument("--api-key", default=None,
                        help="Gemini API key (overrides GEMINI_API_KEY env var)")
    parser.add_argument("--model", default="gemini-2.5-flash",
                        help="Gemini model to use (default: gemini-2.5-flash)")
    parser.add_argument("--pages-per-chunk", type=int, default=20,
                        help="Pages per chunk (default: 20)")
    args = parser.parse_args()

    pdf_path = args.pdf

    # Validate the input file
    if not os.path.isfile(pdf_path):
        print(f"ERROR: File not found: {pdf_path}")
        sys.exit(1)
    if args.pages_per_chunk < 1:
        print("ERROR: --pages-per-chunk must be at least 1.")
        sys.exit(1)

    PdfReader, PdfWriter, genai = import_dependencies()
    api_key = resolve_api_key(args.api_key)

    filename = os.path.basename(pdf_path)
    stem = os.path.splitext(filename)[0]

    # Output directory next to the original PDF: [filename]_analysis/
    pdf_dir = os.path.dirname(os.path.abspath(pdf_path))
    output_dir = os.path.join(pdf_dir, f"{stem}_analysis")
    chunks_dir = os.path.join(output_dir, "chunks")
    os.makedirs(chunks_dir, exist_ok=True)

    final_output_path = os.path.join(output_dir, f"{stem}_LEGAL_ANALYSIS.md")

    # ---- Phase 1: Analyze ----
    reader, total_pages = analyze_pdf(PdfReader, pdf_path)
    if total_pages == 0:
        print("ERROR: This PDF has 0 pages. Nothing to process.")
        sys.exit(1)

    # ---- Phase 2: Split (into a temp directory) ----
    with tempfile.TemporaryDirectory(prefix="legal_pdf_chunks_") as temp_dir:
        chunks = split_into_chunks(
            PdfWriter, reader, total_pages, args.pages_per_chunk, temp_dir
        )

        # ---- Phase 3: Process each chunk with Gemini ----
        client = genai.Client(api_key=api_key)
        process_all_chunks(client, args.model, chunks, chunks_dir)

    # ---- Phase 4: Combine ----
    combine_chunks(
        chunks, chunks_dir, final_output_path, filename, total_pages
    )

    # ---- Phase 5: Summary ----
    print()
    print("=" * 40)
    print("PROCESSING COMPLETE")
    print("=" * 40)
    print(f"Document:    {filename}")
    print(f"Total pages: {total_pages}")
    print(f"Chunks:      {len(chunks)}")
    print(f"Output:      {os.path.basename(final_output_path)}")
    print()
    print("Next step: Upload this file to Claude Chat or Claude Code "
          "and ask your questions.")
    print("=" * 40)


if __name__ == "__main__":
    main()
