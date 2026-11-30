from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    KeepTogether,
    PageTemplate,
    PageBreak,
    Paragraph,
    Spacer,
)


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "output" / "pdf" / "cobol_rag_pipeline_questions.pdf"

NAVY = colors.black
BLUE = colors.black
PALE = colors.white
TEXT = colors.black
MUTED = colors.black
RULE = colors.black


def footer(canvas, doc):
    canvas.saveState()
    width, _ = A4
    canvas.setStrokeColor(RULE)
    canvas.setLineWidth(0.5)
    canvas.line(22 * mm, 15 * mm, width - 22 * mm, 15 * mm)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawRightString(width - 22 * mm, 10 * mm, f"Page {doc.page}")
    canvas.restoreState()


def bullet(text, styles):
    return Paragraph(f"<bullet>&bull;</bullet>{text}", styles["BulletCustom"])


def build():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            "TitleCustom",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=24,
            leading=29,
            alignment=TA_CENTER,
            textColor=NAVY,
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            "Subtitle",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=10.5,
            leading=15,
            alignment=TA_CENTER,
            textColor=MUTED,
            spaceAfter=22,
        )
    )
    styles.add(
        ParagraphStyle(
            "Question",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=14,
            leading=18,
            textColor=NAVY,
            borderColor=RULE,
            borderWidth=0,
            borderBottomWidth=0.7,
            borderPadding=(5, 0, 5, 0),
            spaceBefore=12,
            spaceAfter=9,
            keepWithNext=True,
        )
    )
    styles.add(
        ParagraphStyle(
            "BodyCustom",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=10,
            leading=15,
            textColor=TEXT,
            spaceAfter=7,
        )
    )
    styles.add(
        ParagraphStyle(
            "BulletCustom",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=9.7,
            leading=14,
            leftIndent=15,
            firstLineIndent=-8,
            bulletIndent=4,
            textColor=TEXT,
            spaceAfter=4,
        )
    )
    styles.add(
        ParagraphStyle(
            "Note",
            parent=styles["BodyText"],
            fontName="Helvetica-Oblique",
            fontSize=9.4,
            leading=14,
            leftIndent=9,
            rightIndent=9,
            borderColor=BLUE,
            borderWidth=0,
            borderLeftWidth=3,
            borderPadding=7,
            backColor=colors.white,
            textColor=TEXT,
            spaceBefore=5,
            spaceAfter=8,
        )
    )

    doc = BaseDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        rightMargin=22 * mm,
        leftMargin=22 * mm,
        topMargin=20 * mm,
        bottomMargin=22 * mm,
        title="Technical Questions and Answers",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="main")
    doc.addPageTemplates(PageTemplate(id="standard", frames=frame, onPage=footer))

    story = []

    sections = [
        (
            "1. Does the current pipeline include intents?",
            [
                "Yes. The pipeline has two routing levels:",
                [
                    "<b>General router:</b> classifies the question as GENERAL, CODE, or AMBIGUOUS and decides whether to enter the COBOL retrieval path.",
                    "<b>COBOL intent detector:</b> classifies code questions using predefined keywords and regular expressions.",
                ],
                "The COBOL intents include program summaries, external calls, variable dataflow, control flow, UI navigation, error paths, business rules, copybooks, datasets and tables, dead code, static values, comments, and dependencies.",
                "The intent controls retrieval priorities. A variable question prioritizes dataflow artifacts; a call question prioritizes call and parameter artifacts; and a PF-key question prioritizes CICS, screen-navigation, and control-flow evidence.",
            ],
        ),
        (
            "2. Can questions be rephrased and tested again?",
            [
                "Yes. Tests with different rephrasings produced good results when questions were written in clear, simple, and direct English. Semantic vector retrieval already provides some tolerance for wording changes.",
                "The current system may be less reliable with indirect expressions, complex sentences, or questions containing multiple intents because intent detection still relies mainly on keywords and regular expressions.",
                "To improve this, a semantic question-understanding layer can be added before retrieval:",
                [
                    "<b>Entity extraction:</b> identify and preserve exact names such as <font name='Courier'>PDCBVC</font>, <font name='Courier'>PD1VOCI-RETURN</font>, <font name='Courier'>BROWSE-FASE2</font>, and <font name='Courier'>DFHPF7</font>.",
                    "<b>Question normalization:</b> convert different wording into a standard request containing the program, entity, requested operation, and likely intent.",
                    "<b>Semantic intent classification:</b> use a constrained LLM or embedding classifier to select one or more existing intents instead of adding a rule for every phrasing.",
                    "<b>Hybrid retrieval:</b> use Chroma for semantic similarity, BM25 for exact identifiers, and metadata filters for the resolved program and entity.",
                    "<b>Evidence validation:</b> confirm that the retrieved records contain the requested entity and the required artifact types before generating an answer.",
                ],
                "For example, \"Where is PD1VOCI-RETURN set and checked?\", \"Which paragraphs modify and test PD1VOCI-RETURN?\", and \"How is the PD1VOCI return status handled?\" should all normalize to a <font name='Courier'>variable_dataflow</font> request for writes, reads, and conditions on the same variable. The LLM would interpret the question only; the answer would still come from indexed Hamza and Ermin evidence.",
            ],
        ),
        (
            "3. Are all Alberto's questions related to PDCBVC?",
            [
                "No. Alberto's questions are general COBOL-analysis questions and can be applied to almost any COBOL program. CICS programs are preferable because some questions concern screen navigation, PF keys, CICS calls, maps, and communication areas.",
                "<b>PDCBVC</b> was selected as the main demonstration program because it was safe to use and sufficiently representative. The pipeline was also tested on another COBOL file, and the results were broadly consistent with the PDCBVC results.",
            ],
        ),
        (
            "4. How many and which LLM models were tested?",
            [
                "Two answer-generation LLMs were tested through Ollama:",
                [
                    "<font name='Courier'>granite-code:8b-instruct</font>",
                    "<font name='Courier'>granite4.1:8b</font>",
                ],
                "The system also uses <font name='Courier'>mxbai-embed-large:latest</font> as the embedding model for semantic retrieval. It converts questions and evidence into vectors but does not generate answers.",
            ],
        ),
        (
            "5. What information is generated, and how is it stored?",
            [
                "The Hamza and Ermin analysis pipelines generate four main information families:",
                [
                    "<b>Metadata:</b> fields such as <font name='Courier'>program=PDCBVC</font>, <font name='Courier'>chunk_type=dataflow.variable</font>, <font name='Courier'>entity_key</font>, <font name='Courier'>intent_domain=variable_dataflow</font>, <font name='Courier'>source_system=mapa_hamza</font>, <font name='Courier'>parent_id</font>, and <font name='Courier'>evidence_path</font>.",
                    "<b>Code chunks:</b> paragraph logic for <font name='Courier'>PREP-RIGA</font>, the <font name='Courier'>PD1VOCI</font> call contract, workflows, CICS operations, PF7/PF8 screen behavior, pagination, error paths, and COBOL source sections.",
                    "<b>Business rules:</b> records such as <font name='Courier'>EIBAID = DFHPF7</font> leading to <font name='Courier'>BROWSE-FASE2-PF7</font>, or <font name='Courier'>PD1VOCI-RETURN = 'E'</font> leading to <font name='Courier'>ABEND00</font>.",
                    "<b>Dataflow artifacts:</b> records showing that <font name='Courier'>PD1VOCI-RETURN</font> is written in <font name='Courier'>LINK-PD1VOCI</font> and then checked for <font name='Courier'>'E'</font>; they also record reads, writes, literal assignments, controlling conditions, paragraphs, and source lines.",
                ],
                "The outputs are written as RAG JSONL records. Each record contains an identifier, program, artifact type, searchable text, and scalar metadata. Long text can be divided into 600-character parts while retaining a parent identifier.",
                "The <font name='Courier'>mxbai-embed-large:latest</font> model converts each text part into a vector. Chroma stores that vector together with the text, document ID, and metadata. Metadata can then restrict retrieval to <font name='Courier'>PDCBVC</font>, <font name='Courier'>PD1VOCI-RETURN</font>, or the <font name='Courier'>variable_dataflow</font> intent.",
                "BM25 separately matches exact terms such as <font name='Courier'>PD1VOCI-RETURN</font>, <font name='Courier'>DFHPF7</font>, and <font name='Courier'>PREP-RIGA</font>. Its results are combined with Chroma results and reranked before the evidence is sent to the answer model.",
            ],
        ),
    ]

    for section_index, (heading, content) in enumerate(sections):
        if section_index == 2:
            story.append(PageBreak())
        block = [Paragraph(heading, styles["Question"])]
        for item in content:
            if isinstance(item, list):
                block.append(Spacer(1, 3))
                block.extend(bullet(value, styles) for value in item)
                block.append(Spacer(1, 2))
            else:
                block.append(Paragraph(item, styles["BodyCustom"]))
        story.extend(block)

    doc.build(story)
    return OUTPUT


if __name__ == "__main__":
    print(build())
