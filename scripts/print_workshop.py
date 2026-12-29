"""Make two A4 booklets for use where local HTML is restricted. Requires ReportLab."""

from argparse import ArgumentParser
from html import escape
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

from build_workshop import build, write_pages

W, H = A4
M = 40
WIDTH = W - M * 2
INK, TEAL, BLUE, AMBER, GREY = "#123144", "#00695c", "#24558a", "#845527", "#435e69"
RULE = "#a8bdc4"
GOOGLE = "https://github.com/GoogleCloudPlatform/devrel-demos/tree/686d74c467cdbb25cd57aed103c0d2f61d9f1f6a/agents/repo-walkthrough"
URL = "https://github.com/chris-page-gov/okf-gov-procurement/blob/"


def paragraph(c, text, y, x=M, width=WIDTH, size=11, ink=INK, font="Helvetica", markup=False):
    style = ParagraphStyle("line", fontName=font, fontSize=size, leading=size * 1.31, textColor=HexColor(ink))
    p = Paragraph((text if markup else escape(text)).replace("−", "-"), style)
    _, height = p.wrap(width, H)
    if c:
        p.drawOn(c, x, y - height)
    return y - height


def line(c, x, y, text, size=10, colour=INK, font="Helvetica-Bold", right=False):
    c.setFont(font, size)
    c.setFillColor(HexColor(colour))
    (c.drawRightString if right else c.drawString)(x, y, text)


def box(c, x, top, width, height, colour, radius=6):
    c.setFillColor(HexColor(colour))
    c.roundRect(x, top - height, width, height, radius, stroke=0, fill=1)


def link(label, url):
    return f'<link color="#005c81" href="{escape(url)}"><u>{escape(label)}</u></link>'


def frame(c, title, section, version, page):
    c.bookmarkPage(str(page))
    c.addOutlineEntry(title, str(page))
    box(c, 0, H, W, 49, INK, 0)
    line(c, M, H-30, "PROCUREMENT EVIDENCE    /    WARWICKSHIRE", 10, "#ffffff")
    line(c, W-M, H-30, section, 10, "#ffcf62", right=True)
    c.setStrokeColor(HexColor(RULE))
    c.line(M, 44, W-M, 44)
    line(c, M, 27, "Independent research exercise   /   27 December 2026   /   " + version, 9, GREY, "Helvetica")
    line(c, W-M, 27, f"{page + 1}   /   11", 9, GREY, right=True)


def introduction(c, data, key):
    title = "Facilitator key" if key else "Participant booklet"
    c.setTitle("Warwickshire procurement review | " + title)
    c.setAuthor("OKF+ procurement research project")
    frame(c, title, title, data["version"], 0)
    line(c, M, 758, "WARWICKSHIRE COUNTY COUNCIL    /    PRACTITIONER EXERCISE", 10, TEAL)
    line(c, M, 717, "Review the Gold answers" if key else "What do the records tell us?", 29, INK, "Times-Bold")
    intro = ("Keep this key with the facilitator until everyone has written their first answers. "
             "Read each original proposal aloud, then test our interpretation against the evidence. "
             "Ask what a colleague could get wrong if they followed the wording.") if key else (
             "A Gold answer is the proposed answer we are testing. Choose two or three cases you know. "
             "Allow about 20 minutes. Write what you would tell a colleague and what evidence you used "
             "before seeing any proposed answers.")
    y = paragraph(c, intro, 699, size=12)
    line(c, M, y-27, "Choose a route", 17, INK, "Times-Bold")
    y -= 42
    for i, (s, n) in enumerate(zip(data["walkthrough"], data["nodes"]), 1):
        if i % 2:
            box(c, M, y, WIDTH, 23, "#edf5f3", 3)
        line(c, M+8, y-15, f"{i:02}   {s['focusNode']}", 9, TEAL)
        line(c, M+96, y-15, s["title"], 10)
        line(c, W-M-43, y-15, n["role"], 9.5, GREY, "Helvetica", True)
        line(c, W-M-8, y-15, f"p {i+1}", 9, TEAL, right=True)
        c.linkRect("", str(i), (M, y-23, W-M, y), relative=0, thickness=0)
        y -= 23
    y -= 26
    line(c, M, y, "How to decide", 17, INK, "Times-Bold")
    y = paragraph(c, "Accept if usable unchanged. Revise if a correction would help. Reject if it could mislead. "
                   "Choose Unsure if a question needs more evidence or someone else’s advice. Give a reason, "
                   "a source and any replacement wording. Keep the first answer so we can compare.", y-11)
    y = paragraph(c, ("Record decisions by question and role. Count skipped and unsure cases separately. "
                      "Keep disagreements visible and refer unresolved points to the relevant owner. A vote cannot clear rights or establish compliance."
                      if key else "Mention your role if useful. Use only public information. Keep staff names, internal references and personal details out of your notes. Return completed pages to the facilitator privately."), y-10)
    line(c, M, y-25, "Evidence and credit", 14, INK, "Times-Bold")
    y = paragraph(c, "Source links open online. Cases reconstruct selected fields. No endorsement or WCC approval is implied. "
                  "Contains " + link("Warwickshire County Council payments for December 2025", "https://www.warwickshire.gov.uk/directory-record/8916/payments-to-suppliers-december-2025") +
                  ", selected, reformatted and aggregated under " + link("CC BY-SA 2.0 UK", "https://creativecommons.org/licenses/by-sa/2.0/uk/") +
                  ". The same licence applies to those adaptations. Contains public sector information licensed under the " +
                  link("Open Government Licence v3.0", "https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/") +
                  ", including the Find a Tender releases. Other sources retain their own terms. We checked the case structure with Google Cloud’s " +
                  link("Repo Walkthrough", GOOGLE) + ". Gold revision " + data["branch"][:7] + ".", y-36, size=9.6, ink=GREY, markup=True)
    if y < 49:
        raise ValueError("Introduction overflow")
    c.showPage()


def write_space(c, y, label, minimum):
    if y - 22 * minimum < 52:
        raise ValueError("Too little writing space")
    line(c, M, y, label, 11)
    c.setStrokeColor(HexColor(RULE))
    while y - 22 > 50:
        y -= 22
        c.line(M, y, W-M, y)


def casesheet(c, s, n):
    y = paragraph(c, n["snippet"], 708, size=12) - 13
    for j, (record, value, detail) in enumerate(s["rows"]):
        tone = [TEAL, BLUE, AMBER][j]
        ht = max(65, y - paragraph(None, detail, y, width=WIDTH-211, size=10.5) + 19)
        box(c, M, y, WIDTH, ht, ["#e5f4ef", "#edf3fb", "#fbf1e4"][j])
        c.setStrokeColor(HexColor(tone))
        c.setLineWidth(1.15)
        c.circle(M+21, y-ht/2, 11, stroke=1, fill=0)
        line(c, M+18, y-ht/2-3.5, str(j+1), 10, tone)
        line(c, M+42, y-ht/2+6, record, 9.5, tone)
        line(c, M+42, y-ht/2-15, value.replace("−", "-"), 15.5, INK, "Times-Bold")
        paragraph(c, detail, y-10, M+195, WIDTH-211, 10.5)
        y -= ht + 6
    height = y - paragraph(None, s["narration"], y, width=WIDTH-30, size=11.5, font="Helvetica-Bold") + 21
    box(c, M, y-3, WIDTH, height, INK)
    paragraph(c, s["narration"], y-13, M+15, WIDTH-30, 11.5, "#ffffff", "Helvetica-Bold")
    y = paragraph(c, "   •   ".join(link(*ref) for ref in s["refs"]), y-height-16, size=9.8, markup=True)
    y -= 24
    line(c, M, y, "Your first answer and the evidence you used", 11)
    c.setStrokeColor(HexColor(RULE))
    c.setLineWidth(.6)
    for _ in range(3):
        y -= 22
        c.line(M, y, W-M, y)
    line(c, M, y-26, "After the reveal", 11, TEAL)
    for i, label in enumerate(("Accept", "Revise", "Reject", "Unsure")):
        x = M + 135 + 95 * i
        c.setStrokeColor(HexColor(GREY))
        c.rect(x, y-26, 10, 10, stroke=1, fill=0)
        line(c, x+16, y-26, label, 10.5, INK, "Helvetica")
    write_space(c, y-50, "Reason, suggested correction or missing evidence", 2)


def keypage(c, s, data):
    g = s["gold"]
    y = paragraph(c, g["question"], 708, size=14, font="Helvetica-Bold") - 14
    ht = y - paragraph(None, g["gold_answer"], y, width=WIDTH-30, size=11.5) + 43
    box(c, M, y, WIDTH, ht, "#e5f4ef")
    line(c, M+15, y-20, "ORIGINAL GOLD ANSWER    /    PROPOSAL", 9, TEAL)
    paragraph(c, g["gold_answer"], y-30, M+15, WIDTH-30, 11.5)
    y = paragraph(c, link("Read the pinned Gold question, evidence and assumptions on GitHub", URL+data["branch"]+
                           "/docs/evaluation/gold-questions.json#L"+str(s["line"])), y-ht-8, size=10, markup=True)
    for title, detail in [("How we applied it", s["caseAnswer"]), ("Ask the group", s["challenge"])]:
        line(c, M, y-30, title, 16, INK, "Times-Bold")
        y = paragraph(c, detail, y-40, size=11.5)
    line(c, M, y-27, "Check the sources on the matching participant sheet", 10.5, TEAL)
    y = paragraph(c, "   •   ".join(link(*ref) for ref in s["refs"]), y-37, size=9.8, markup=True)
    write_space(c, y-30, "Record any disagreement, proposed wording, evidence and review owner", 2)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--pack", action="store_true", help="Rebuild both offline pages and create the two ZIPs")
    opts = parser.parse_args()
    opts.out.mkdir(parents=True, exist_ok=True)
    data = build()
    for key, title in [(False, "Participant booklet"), (True, "Facilitator key")]:
        c = Canvas(str(opts.out / (title+".pdf")), pagesize=A4, invariant=1)
        introduction(c, data, key)
        for s, n in zip(data["walkthrough"], data["nodes"]):
            frame(c, s["title"], title, data["version"], s["step"])
            line(c, M, 760, f"CASE {s['step']:02}    /    "+s["focusNode"], 10, TEAL)
            line(c, W-M, 760, n["role"], 10, GREY, right=True)
            line(c, M, 725, s["title"], 24, INK, "Times-Bold")
            if key:
                keypage(c, s, data)
            else:
                casesheet(c, s, n)
            c.showPage()
        c.save()
        print(title, "11 pages")
    if opts.pack:
        write_pages(opts.out)
        participant = ["Start here.html", "Participant booklet.pdf", "Read me.txt"]
        facilitator = participant + ["Compare reviews.html", "Facilitator key.pdf", "Facilitation.txt"]
        for filename, members in [("WCC-participants.zip", participant), ("WCC-practitioner-review.zip", facilitator)]:
            with ZipFile(opts.out / filename, "w") as archive:
                for member in members:
                    info = ZipInfo(member, date_time=(2026, 12, 27, 0, 0, 0))
                    info.external_attr = 0o100644 << 16
                    archive.writestr(info, (opts.out / member).read_bytes(), compress_type=ZIP_DEFLATED)
            print(filename, len(members), "files")


if __name__ == "__main__":
    main()
