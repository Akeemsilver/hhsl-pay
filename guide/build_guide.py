from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle, PageBreak, Flowable, Image as RLImage, NextPageTemplate, KeepTogether
from PIL import Image as PI

TEAL = colors.HexColor("#0f766e"); DARK = colors.HexColor("#14302d"); GREY = colors.HexColor("#5b6b69")
SOFT = colors.HexColor("#e7f3f1"); WARN = colors.HexColor("#fff4e0"); WARNB = colors.HexColor("#e0a030"); LINEC = colors.HexColor("#d5dde0")
import argparse, os, datetime
from io import BytesIO
HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("--out", default="HHSL-pay-app-mobile-guide.pdf")
ap.add_argument("--link", default="https://akeemsilver.github.io/hhsl-pay/")
ap.add_argument("--stamp", default=datetime.date.today().isoformat())
ARGS = ap.parse_args(); OUT = ARGS.out; LINK = ARGS.link if ARGS.link.endswith("/") else ARGS.link + "/"; STAMP = ARGS.stamp
GUIDE_FILE = "HHSL-pay-app-mobile-guide.pdf"
W, H = A4; CW = W - 40*mm
def lk(url, text=None): return f'<a href="{url}" color="#0f766e"><u>{text or url}</u></a>'
def go(anchor, text): return f'<a href="#{anchor}" color="#0f766e"><u>{text}</u></a>'

base = dict(fontName="Helvetica", textColor=DARK, leading=15, fontSize=10.5)
body = ParagraphStyle("body", **base, spaceAfter=5)
small = ParagraphStyle("small", **{**base, "fontSize": 9, "leading": 12.5, "textColor": GREY}, spaceAfter=3)
h1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=17, leading=21, textColor=TEAL, spaceBefore=12, spaceAfter=6, keepWithNext=1)
h2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=11.5, leading=15, textColor=DARK, spaceBefore=8, spaceAfter=3, keepWithNext=1)
step = ParagraphStyle("step", **base)
box = ParagraphStyle("box", **{**base, "fontSize": 10, "leading": 14.5}, spaceAfter=2)

class Num(Flowable):
    def __init__(self, n): super().__init__(); self.n = n; self.width = 9*mm; self.height = 8*mm
    def draw(self):
        c = self.canv; c.setFillColor(TEAL); c.circle(4*mm, 4*mm, 3.6*mm, fill=1, stroke=0)
        c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 10); c.drawCentredString(4*mm, 2.7*mm, str(self.n))

_PICS = {}
def pic(path, width_mm):
    """Pictures go into the PDF as JPEG (quality 72, 624 px wide): a fraction of the size of the PNG files, and still sharp on a phone."""
    w, h = PI.open(path).size
    if path not in _PICS:
        im = PI.open(path)
        if im.mode in ("RGBA", "LA", "P"):
            bg = PI.new("RGB", im.size, (255, 255, 255)); im = im.convert("RGBA"); bg.paste(im, mask=im.split()[-1]); im = bg
        if im.width > 624: im = im.resize((624, round(im.height * 624 / im.width)), PI.LANCZOS)
        buf = BytesIO(); im.convert("RGB").save(buf, "JPEG", quality=72, optimize=True, progressive=True); buf.seek(0)
        _PICS[path] = buf
    _PICS[path].seek(0)
    return RLImage(_PICS[path], width=width_mm*mm, height=width_mm*mm*h/w)

IMGW = 48
def steps(items):
    """items: (text, image path or None, width mm)"""
    rows = []; ts = [("VALIGN", (0,0), (-1,-1), "TOP"), ("TOPPADDING", (0,0), (-1,-1), 3), ("BOTTOMPADDING", (0,0), (-1,-1), 6), ("LEFTPADDING", (0,0), (-1,-1), 0), ("RIGHTPADDING", (1,0), (1,-1), 8)]
    for i, it in enumerate(items):
        t, img = it[0], it[1]; wmm = it[2] if len(it) > 2 else IMGW
        cell = pic(img, wmm) if img else ""
        rows.append([Num(i+1), Paragraph(t, step), cell])
        if img: ts.append(("BOX", (2,i), (2,i), 0.6, LINEC))
        ts.append(("LINEBELOW", (0,i), (-1,i), 0.3, colors.HexColor("#eef2f3")))
    t = Table(rows, colWidths=[11*mm, CW-11*mm-(IMGW+2)*mm, (IMGW+2)*mm], hAlign="LEFT")
    t.setStyle(TableStyle(ts)); return t

def callout(title, lines, bg=SOFT, edge=TEAL):
    cells = [Paragraph(f"<b>{title}</b>", box)] + [Paragraph(l, box) for l in lines]
    t = Table([[cells]], colWidths=[CW])
    t.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,-1), bg), ("LINEBEFORE", (0,0), (0,-1), 3, edge), ("LEFTPADDING", (0,0), (-1,-1), 10), ("RIGHTPADDING", (0,0), (-1,-1), 10), ("TOPPADDING", (0,0), (-1,-1), 8), ("BOTTOMPADDING", (0,0), (-1,-1), 8)]))
    return t

def page(c, doc):
    c.saveState(); c.setFillColor(GREY); c.setFont("Helvetica", 8.5)
    c.drawString(20*mm, 12*mm, "HHSL pay app: mobile guide  ·  created by Akeem Silverton"); c.drawRightString(W-20*mm, 12*mm, f"Page {doc.page}")
    c.linkURL(LINK, (W-90*mm, 9*mm, W-40*mm, 15*mm), relative=0)
    c.restoreState()
def first(c, doc):
    c.saveState(); c.setFillColor(TEAL); c.rect(0, H-46*mm, W, 46*mm, fill=1, stroke=0)
    c.drawImage(os.path.join(HERE, "assets", "logo.png"), 20*mm, H-37*mm, 25*mm, 25*mm, mask="auto")
    c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 24); c.drawString(50*mm, H-21*mm, "HHSL pay app: Mobile guide")
    c.setFont("Helvetica", 12); c.drawString(50*mm, H-29*mm, "Everything on your phone: install, load your rates, import your spreadsheet")
    c.setFont("Helvetica", 10.5); c.drawString(50*mm, H-37*mm, "Created by Akeem Silverton")
    c.restoreState(); page(c, doc)

doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm, topMargin=18*mm, bottomMargin=20*mm, title="HHSL pay app: mobile guide", author="Akeem Silverton")
fr1 = Frame(20*mm, 20*mm, CW, H-20*mm-52*mm, id="f1", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
fr = Frame(20*mm, 20*mm, CW, H-38*mm, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
doc.addPageTemplates([PageTemplate(id="first", frames=[fr1], onPage=first), PageTemplate(id="rest", frames=[fr], onPage=page)])

I = lambda n: os.path.join(HERE, "assets", "ill", n + ".png")
A = lambda n: os.path.join(HERE, "assets", "shots", n + ".png")
Bs = A
PLAY = "https://play.google.com/store/apps/details?id=com.google.android.apps.docs.editors.sheets"
APPSTORE = "https://apps.apple.com/app/google-sheets/id842849113"
s = [NextPageTemplate("rest")]
s.append(Paragraph("The HHSL pay app tracks the days you work, works out your gross pay, PAYE, NIS and net pay, and makes your payslips and the HHSL time sheet. <b>Everything stays on your own phone.</b> There is no account and no sign-in. This guide is for doing every step <b>on your phone</b>.", body))
toc = Table([[Paragraph(go("p1", "<b>1. Install the app</b>"), body), Paragraph(go("p2", "<b>2. Load your starter kit</b>"), body)],
             [Paragraph(go("p3", "<b>3. Bring in your spreadsheet</b>"), body), Paragraph(go("p4", "<b>4. How to add a day</b>"), body)],
             [Paragraph(go("p5", "<b>5. How to: sites, rates, settings</b>"), body), Paragraph(go("p6", "<b>6. Set it up your way</b>"), body)],
             [Paragraph(go("p7", "<b>7. Share the app</b>"), body), ""]], colWidths=[CW/2, CW/2])
toc.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,-1), SOFT), ("LEFTPADDING", (0,0), (-1,-1), 10), ("TOPPADDING", (0,0), (-1,-1), 4), ("BOTTOMPADDING", (0,0), (-1,-1), 0)]))
s.append(Paragraph(f"Guide updated {STAMP}", small)); s.append(Paragraph("<b>Tap a part to jump to it:</b>", small)); s.append(toc); s.append(Spacer(1, 6))
s.append(callout("The app link (tap it on your phone)", [f'<font size=12><b>{lk(LINK)}</b></font>', "Open it in <b>Chrome</b> (Android) or <b>Safari</b> (iPhone). The screens of the app are real pictures. The Chrome, Safari, WhatsApp and Google Sheets pictures are drawings: your phone's menus may be arranged a little differently, but the button names are the same."]))

s.append(Spacer(1, 6))
s.append(Paragraph("Before you start", h2))
s.append(Paragraph("You need these four things. Everything else is explained step by step.", body))
s.append(steps([
 ("<b>A smartphone</b> with a web browser: <b>Chrome</b> on Android, or <b>Safari</b> on iPhone.", None),
 ("<b>WhatsApp</b> on the same phone, to receive the starter kit file.", None),
 ("The <b>starter kit file</b> and <b>this guide</b>, sent to you by the person who gave you the app.", None),
 ("Only if you already keep your days in a spreadsheet: the <b>Google Sheets app</b>.", None)]))
s.append(PageBreak())
s.append(Paragraph('<a name="p1"/>Part 1. Install the app', h1))
s.append(Paragraph("Android (Chrome)", h2))
s.append(steps([
 (f"Tap this link: {lk(LINK, 'open the app')}. It must open in <b>Chrome</b>, not inside WhatsApp, Gmail or another app, and not in a private tab. If it opens inside another app, tap the three dots there and choose <b>Open in Chrome</b>, or copy the link and paste it into Chrome. If the app is opened in a browser that cannot install it (Firefox, a browser inside another app, or a small Chrome window from an email), the first screen shows <b>Open this in Chrome to install the app</b> with an <b>Open in Chrome</b> button and a <b>Copy link</b> button: tap <b>Open in Chrome</b>, or copy the link and paste it into Chrome.", None),
 ("Tap the <b>three dots</b> at the top right, then <b>Install app</b> (or <b>Add to Home screen</b>). The app's own <b>Install app</b> button on the Home screen does the same.", I("chrome-menu")),
 ("Tap <b>Install</b> (or <b>Add</b>, if Chrome says Add to Home screen). The app icon appears on your home screen.", I("chrome-install")),
 ("Open the app from this icon. It runs full screen like any other app.", os.path.join(HERE, "assets", "logo.png"), 24)]))
s.append(Paragraph("iPhone or iPad (Safari)", h2))
s.append(steps([
 (f"Tap this link: {lk(LINK, 'open the app')}. It must open in <b>Safari</b>. If it opens inside another app (WhatsApp, Mail), tap the compass or Share icon there and choose <b>Open in Safari</b>, or copy the link and paste it into Safari.", None),
 ("Tap the <b>Share</b> button (the square with an arrow pointing up). On an iPhone it is in the bar at the bottom of the screen (on an iPad, at the top). If you cannot see it, tap the <b>three dots</b> menu in Safari: Share is in there.", I("safari-share")),
 ("Scroll down the list and tap <b>Add to Home Screen</b> (tap <b>More</b> or scroll to the end of the list if you do not see it). Leave <b>Open as Web App</b> switched on if it is shown, then tap <b>Add</b> at the top right.", I("safari-add")),
 ("Open the app from the icon on your home screen, not from Safari.", os.path.join(HERE, "assets", "logo.png"), 24)]))
s.append(Paragraph("iPhone note: Safari can clear data for websites you have not opened in a while. Opening the app from its icon and making a backup now and then (Settings, Backup &amp; restore) keeps your days safe.", small))

s.append(Paragraph('<a name="p2"/>Part 2. Load your starter kit', h1))
s.append(Paragraph("The starter kit is a small file with everything that is set up: the sites with their pay rates and calendar colours, the NIS, PAYE and health surcharge rules, the payslip groups, the public holidays, and the time sheet settings and form, so you do not have to type any of it in. It has <b>no days, no pay and no personal information</b>. It is sent to you as a file, and not built into the app, because the rates belong to the company and the app itself is public.", body))
s.append(Paragraph("Get the file (in WhatsApp on your phone)", h2))
s.append(steps([
 ("Ask the person who sent you this guide to send you the <b>starter kit file</b> (it arrives as a PDF), called <b>HHSL-starter-kit-rates.pdf</b>, on WhatsApp.", None),
 ("Open the message in WhatsApp and <b>tap the file</b> to download it. A small download arrow shows until it is saved.", I("whatsapp")),
 ("<b>iPhone:</b> Tap the file to open it, then tap the <b>Share icon</b> (the square with an arrow, bottom left), then <b>Save to Files</b>, then <b>Save</b>. The app can only pick files saved in Files.", None)]))
s.append(Paragraph("Load it into the app", h2))
s.append(steps([
 ("Open the app from its icon. Type your <b>full name</b> (it is printed on your payslips and time sheets) and tap <b>Continue</b>.", A("a-welcome"), 50),
 ("On the next screen, tap <b>Choose starter kit file</b>.", A("a-kit"), 50),
 ("Pick <b>HHSL-starter-kit-rates.pdf</b> from your <b>Downloads</b> (or <b>WhatsApp, Documents</b>). On iPhone, pick it from Files.", I("picker")),
 ("That is it. Your sites and rates are in and the Home screen opens with a note at the top, <b>Starter kit loaded</b>, that says how many sites and payslip groups came in (tap <b>OK</b> to close it). If the file cannot be read, you stay on this screen and a note, <b>Starter kit not loaded</b>, says why. Nothing is changed, so you can pick the file again.", A("a-home"), 50)]))
s.append(Spacer(1, 3))
s.append(callout("File will not download or will not load?", [
 "Check that you have a signal, then tap the file in WhatsApp again, or ask for it to be sent again.",
 "<b>Sent by email?</b> Save the attachment to your phone first (Downloads on Android, Save to Files on iPhone) and pick that saved file. Do not open it in another PDF app and save it again, print it, or use Save as: that can remove the starter kit from the PDF, and the app then says <b>That PDF has lost the starter kit</b>. If that happens, ask the sender for the starter kit again, or for the <b>text file (.txt)</b> version: in the sender's app, <b>Settings, Share this app, Sending by email? Download the starter kit as a text file</b>. Email does not change a text file. Pick the .txt file the same way.",
 "WhatsApp does not download files by itself. Tap the file once, that is normal.",
 "<b>Install the app first, then load the starter kit.</b> A kit loaded in a browser tab is not carried over to the app on your home screen, which then opens empty. Always open the app from its home screen icon.",
 "<b>The app opened empty?</b> If it says <b>Your saved data is gone from this phone</b>, something on the phone removed it (a storage clean-up or a browser setting). Enter your name, then load the starter kit again, or restore your latest backup in Settings, Backup &amp; restore.",
 "<b>Could not read your data?</b> Your data is still there. Close the app completely and open it again, or tap <b>Try again</b>. If a red note says <b>Your last change could not be saved</b>, the phone is nearly full: free up space, then make the change again.",
 "The starter kit holds company pay rates. Only pass it to colleagues."], WARN, WARNB))

s.append(Paragraph('<a name="p3"/>Part 3. Bring in your spreadsheet (optional)', h1))
s.append(Paragraph(f"If you keep your days in the yearly salary spreadsheet (a tab for each month, January to December), or in a monthly one (a single calendar for one month), the app can read your days from it. You can import one file per month, one after another: the months you already have stay as they are. The app reads <b>Excel (.xlsx)</b> files, so a Google Sheet has to be saved as Excel first. You do this in the <b>Google Sheets app</b> on your phone: {lk(PLAY, 'get it on Android')} or {lk(APPSTORE, 'get it on iPhone')}.", body))
s.append(Paragraph("Step A. Save your Google Sheet as Excel (in the Google Sheets app)", h2))
s.append(steps([
 ("Open the sheet in the <b>Google Sheets app</b>. Tap the <b>three dots</b> at the top right, then <b>Share &amp; export</b>, then <b>Save as</b>, then <b>Microsoft Excel (.xlsx)</b>.", I("sheets-phone")),
 ("Choose to save it on your phone (Downloads). The file must end in <b>.xlsx</b>. A spreadsheet that is already an Excel file can skip Step A.", None)]))
s.append(Paragraph("Shortcuts (you can skip Step A with these)", h2))
s.append(steps([
 ("Tap <b>Choose yearly / monthly spreadsheet</b> (in Step B below). A sheet opens with three ways to bring the spreadsheet in: <b>Excel file on this phone</b> (the usual way, for a file you saved), <b>Excel file in Google Drive</b> and <b>Share from Sheets or Drive (Android)</b>.", A("a-source"), 50),
 ("<b>Excel file in Google Drive:</b> in the <b>Google Sheets</b> app, tap the three dots, <b>Share &amp; export</b>, <b>Save as</b>, <b>Microsoft Excel (.xlsx)</b>. That saves an Excel copy in your Drive, with nothing to download. Then in the app tap this option, and in the file picker tap the menu at the top left, then <b>Drive</b>, and pick the Excel file. (A Google Sheet that has not been saved as Excel stays greyed out: the phone's picker cannot read it.)", None),
 ("<b>Share it to the app (Android):</b> in the <b>Google Sheets</b> or <b>Drive</b> app, open your sheet, tap the three dots, <b>Share &amp; export</b>, <b>Send a copy</b>, choose <b>Excel</b>, then pick <b>HHSL pay</b> in the list of apps. The app opens on <b>Backup &amp; restore</b> with the preview ready, and tells you what it received. If <b>HHSL pay</b> is not in the list, or nothing happens, use one of the other two ways.", None)]))
s.append(Paragraph("Step B. Import it into the app", h2))
s.append(steps([
 ("In the app, tap the <b>gear</b> at the top right (Settings).", A("a-home"), 50),
 ("Scroll down and tap <b>Backup &amp; restore</b>.", A("a-settings"), 50),
 ("Under <b>Import from your yearly / monthly spreadsheet</b>, tap <b>Choose yearly / monthly spreadsheet</b>, then <b>Excel file on this phone</b>, and pick your .xlsx file from Downloads.", A("a-import"), 50),
 ("A <b>preview</b> shows your name, the year and how many days were found in each month. <b>Nothing changes until you confirm.</b> For each client name in the sheet, choose which of your <b>sites</b> it is, or <b>Skip these days</b>. Under that, a box counts what the file would do: <b>new</b> days, days <b>the same</b>, days <b>changed</b>, and days <b>only in the app</b>. Tap a line to see the days.", I("import-preview")),
 ("Pick one of the <b>three ways to import</b>. Each has its own short description: <b>Update</b> (the usual choice) adds new days and fixes the days that changed to match the file, and days that are only in the app stay. <b>Add only</b> adds new days and changes nothing you already logged. <b>Replace</b> clears the jobs in the months in the file, then adds the file's days, so days not in the file are removed (other months stay), and it asks you to confirm first.", None),
 ("Tap the green button (for example <b>Import (13 new, 1 updated)</b>), then open the Month tab to see your days. If it is not what you wanted, tap <b>Undo the last import</b> on the same screen and your days come back as they were.", None)]))
s.append(Paragraph("Only the days, hours, team lead and holiday flags are read. The app works out pay again from your rates, so check one month against your payslip the first time.", small))

s.append(Paragraph('<a name="p4"/>Part 4. How to add a day', h1))
s.append(Paragraph("A. Add a job to a day", h2))
s.append(steps([
 ("Tap <b>Month</b> at the bottom of the screen, then tap the date you worked.", A("a-calendar"), 50),
 ("Under the calendar, tap <b>Add job</b>. The day form opens.", A("e-daypanel"), 50),
 ("<b>Pick the site.</b> Tap the site box at the top. Type to search, or tap the site in the list.", A("e-picker"), 50),
 ("<b>Role or location.</b> Most sites have a <b>Role</b> list (for example Client medic, or Not applicable). A site set to <b>Type in a location</b> has a box instead: type where you worked, for example Dolphin platform. It goes in the <b>Client assigned</b> column of the time sheet. Tick <b>Team lead / instructor</b> or <b>Holiday / TAR</b> if they apply (they are this day only).", A("e-loc"), 50),
 ("<b>Time sheet switch.</b> Beside the Role box there is the switch <b>On time sheet</b>. Switch it on to put every day at that site on the time sheet. Under it a small line says what it covers. Switched on, it reads, for example, <b>On time sheet: all Atlantic days, not just this one</b>. With a role chosen (for example Client medic at PLNL) it covers only that role: <b>On time sheet: all PLNL Client medic days, not just this one</b>. Switched off, it reads <b>PLNL not on personal time sheet. Pay still counts.</b> So the days are still worked out and paid, they are just left off the time sheet you send to payroll. It is remembered from now on.", A("d-tick"), 50),
 ("The same switch <b>switched on</b>: the line under it now says that every day at that site is on the time sheet.", A("d-tick-on"), 50),
 ("<b>Hours.</b> A job on the time sheet always uses <b>start and end time</b>: tap a time, turn the AM/PM, hour and minute wheels (or type the time) and tap <b>Set</b>. The hours paid come from the times and cannot be typed. If you tap <b>Save</b> before both times are set, a warning asks you to add them first (other jobs are exempt). Other sites can use <b>Simple</b> (type the hours with the minus and plus buttons) or <b>Detailed</b> (start and end time).", A("b-time"), 50),
 ("Hourly sites with a lunch check ask if <b>lunch was paid</b>, or how much unpaid lunch comes off (30 minutes or 1 hour). A <b>fixed day rate</b> site has no lunch options.", A("e-hours"), 50),
 ("The line at the bottom shows the <b>pay for the day</b>. To log a second job on the same day, tap <b>Add another job</b>. Then tap <b>Save</b>. <b>Cancel</b> throws the changes away.", A("e-pay"), 50)]))
s.append(Paragraph("B. Add an other job (pickup, delivery)", h2))
s.append(steps([
 ("On the day form, tap <b>Add other job</b>. Type what it was (for example Airport pickup), or tap a quick suggestion. Start and end time and hours are optional. Until the amount is added the job shows in red: <b>Other</b> in red on the calendar and list, <b>unpaid</b> on the Home summary, and a red line under the calendar lists the dates (for example 3rd, 23rd). Add the <b>amount paid</b> once the company confirms it. Tap <b>Save</b>.", A("f-other"), 50),
 ("At the top of the job is the tick <b>Put other jobs on the time sheet</b>. It covers <b>all</b> other jobs, whatever they are called. Leave it ticked and every other job goes on the time sheet. The same switch is in Settings, Timesheet.", None)]))
s.append(Paragraph("C. Change or delete a day", h2))
s.append(steps([
 ("Tap the date on the Month tab or on Home. A sheet opens with the day's jobs. While you only look at a day, the page behind is not dimmed: tap another date and the sheet switches to that date (the tapped date has a yellow ring, and today has a blue one; the yellow ring is cleared when you switch to another tab or leave the app, so each visit starts with no date selected). A public holiday has its date in gold and a small circled <b>H</b> on its tile, and the same circled <b>H</b> beside the date in the Month tab's <b>List</b> (weekends keep their red date). When a day has more than one job, its tile shows the job that starts first, in that site's colour, with one small dot for each job. When you edit a day or a box asks a question, the page is dimmed. Tapping the page never closes a sheet: close it with the <b>X</b>, by sliding it down, or with the phone's Back button. Each job has <b>Edit</b> and <b>Delete</b>. Edit opens the same form: change it and tap <b>Save</b>. If you close the form with unsaved changes, the app asks first.", A("e-saved"), 50)]))
s.append(Paragraph("D. See the month and send the time sheet", h2))
s.append(steps([
 ("<b>Home</b> shows the month so far: gross, net, PAYE, days and paid hours, with each payslip group underneath (days, paid hours and its tax: PAYE, NIS and the health surcharge). This is shown for every month with pay, even with only one group. Every job that goes on the time sheet (the sites ticked for it, and other jobs) is counted on its own <b>Time sheet</b> line: its days, the hours of jobs paid by the hour (such as Client medic), and a small note with the pay counted there. <b>Fixed rate and other jobs add days and pay but no hours</b>, and the note says so. The pay and tax still belong to the group they came from, so PAYE, NIS and the surcharge are worked out from everything in that group. A day is counted once, so the lines add up to the Days and Paid hours at the top. Swipe the calendar left or right to change month. The <b>Month</b> tab shows the same month with the calendar (the month name and arrows stay at the top as you scroll, and changing the month keeps your place; each time you come back to the tab it opens on the current month) and, under its summary, two colour tables like the monthly sheet: <b>Gross and days</b> (for each site the gross, the days, and how many were weekdays and weekend or holiday days) and <b>Hours</b> (the hours worked and the paid hours, with overtime counted). A fixed day rate shows no hours. <b>Year</b> and <b>Charts</b> show the whole year. On the Year tab, <b>More details</b> opens a table for each payslip; while you scroll down inside an opened table its header stays under the title bar (tap it to close the table).", None),
 ("<b>Every button that saves or shares a file first asks you in a pop-up</b> (for example \"Download the timesheet?\"), and nothing is saved until you tap <b>Yes</b>. <b>Time sheet:</b> tap the download icon at the top of any screen and choose <b>Send to payroll</b>. A box shows the email that will be sent (payroll address, subject and message) and takes two steps. <b>1. Save time sheet:</b> on Android it goes straight to your Downloads (the time is added to the file name, so it never clashes with an earlier one); on iPhone a menu opens and you tap <b>Save to Files</b> (if you pick an email app in that menu instead, the file arrives attached with the subject and message, and the app has copied the address for you to paste). <b>2. Open your email app</b> (it only opens the email, it never saves the file, so a copy you already have is not saved again): on Android tap <b>Open email</b> and pick Gmail or Outlook; on iPhone tap the <b>Open email</b>, <b>Open Gmail</b> or <b>Open Outlook</b> icon. The email opens with the payroll address, subject and message already filled in: tap the paperclip, pick the time sheet from Downloads (iPhone: Files) and send. To send the time sheet with another app, such as WhatsApp, save it with step 1 and then attach it from Downloads (iPhone: Files). On iPhone, a link under the steps also shares the file straight into an email app, and then you paste the address, which the app copies for you.", Bs("b-download"), 50),
 ("<b>Payslips:</b> in the same screen, switch to <b>Payslip</b>. The eye icon lets you look at them first.", None),
 ("<b>Check against your payslip:</b> at the very bottom of the <b>Month</b> tab (use the arrows to open the month you were paid for), the box <b>Check against your payslip</b> is open with three boxes for each payslip group: <b>Actual net (what the bank paid)</b>, <b>Actual gross</b> and <b>Actual PAYE</b>. You do not need to fill them all in. Open your bank app, find what was paid into your account (the net) and type it in: the app works out the <b>PAYE that was taken</b> (gross, less NIS, less the surcharge, less your net), because NIS and the health surcharge are always right. The PAYE box turns grey and cannot be typed in. Or type the PAYE instead and the net is worked out (the net box turns grey). The two lock each other, because once one is known the other can only be one number. The gross can always be typed; a different gross changes the NIS and the surcharge too. The group names (for example your payslip groups) are in bold so you can see which payslip each box is for. A note under the boxes shows the PAYE or net pay and how much higher or lower it is than the app worked out. If the figures cannot add up (for example a net far above the gross), an orange note says so. Clear a box to go back to the calculated figure. The box only shows for a month that has pay logged.", A("h-check"), 50),
 ("<b>Hide money:</b> to blur every dollar figure (for example when someone is looking at your phone), tap the small <b>eye</b> circle beside the big gross amount on <b>Home</b>, or tap the eye icon at the top of any screen and choose <b>Hide money</b>. Every dollar figure in the app, on every page (Home, Month, Year, Charts, the day sheet, the payslip and the rates in Settings), turns blurry, and tapping a blurred figure does not show it. It is all or nothing: tap the eye again, or <b>Show money</b>, to see the figures. The setting is remembered on your phone. It only changes what is shown: files you download keep the real figures.", A("h-hide"), 50),
 ("<b>This guide, inside the app:</b> tap the eye icon at the top of any screen, then <b>Guide (PDF)</b>. The first time, a pop-up asks <b>Open the guide?</b> before it downloads (about 2.3 MB); tap <b>Yes, open it</b>. After that it is kept on your phone and opens straight away, and it is never downloaded on its own.", A("g-eye"), 50),
 ("The guide opens like your phone's own PDF reader. Pinch with two fingers (or tap + and −) to zoom, and scroll to read. <b>Download guide (PDF)</b> at the bottom saves it to your Downloads, and <b>Share</b> sends it to a colleague.", A("g-viewer"), 50)]))
s.append(Spacer(1, 3))
s.append(steps([("<b>The payroll pop-up</b> looks like this. <b>OK, send it now</b> opens the download sheet for that month. <b>Nothing to send</b> stops the reminder for the month, and <b>Later</b> hides it until you next open the app.", A("h-pay"), 50)]))
s.append(Spacer(1, 3))
s.append(callout("Payroll reminder: send your time sheet in time", ["Payroll closes on the <b>2nd of the next month</b>, and a time sheet that is not sent in time is not paid. So on the <b>last day of every month</b>, and again on the <b>1st and 2nd</b>, a pop-up appears when you open the app: <b>Send (month) to payroll</b>. Tap <b>OK, send it now</b> and the download sheet for that month opens, where you tap <b>Send to payroll</b> and follow the two steps. When you close the Send to payroll box after saving the time sheet or opening your email app, the app asks <b>Did you send the email to payroll?</b> Tap <b>Yes, sent</b> and it stops reminding you about that month. Tap <b>No, not yet</b> and it asks again next time. If none of your jobs need to be submitted, tap <b>Nothing to send</b> (or just ignore the message). <b>Later</b> hides the pop-up until you next open the app, and a box on Home stays until you answer. It also shows again at <b>8 a.m.</b> on the 1st and 2nd if the app is open then. The app cannot wake your phone by itself: it reminds you when you open it. If payroll closed and the month was never confirmed, Home shows a note once."]))
s.append(steps([("<b>Pay calculator:</b> at the very bottom of <b>Home</b>. Choose <b>4 weeks</b> or <b>5 weeks</b> (the Mondays in the month: NIS is paid for each Monday, and a 5 week month has a bigger health surcharge; it starts on the one this month has). Then type one figure into <b>Gross</b>, <b>Net (what the bank pays)</b> or <b>PAYE</b>. The other two boxes are filled in with the same NIS, PAYE and health surcharge rules the app uses for your pay. The summary underneath always shows <b>Gross, Net, PAYE, NIS</b> and <b>Health surcharge</b>, and <b>Total deductions</b> (the PAYE, NIS and surcharge added together), and it changes as you type. For example, type a net of 10000 to see which gross you need to take home that much. You can type in any of the three boxes; type in another box to start from that figure instead, or tap <b>Clear</b>. If no gross gives exactly that figure, a note says so. It is only a calculator: nothing is saved, and it follows the rules in <b>Settings, NIS &amp; tax</b>.", A("h-calc"), 50)]))
s.append(steps([("<b>Typing a figure:</b> the key at the bottom right of the keyboard is a <b>tick</b> in every box you type in. Tap the tick when you are done: the keyboard closes and the box is let go.", None, 50)]))
s.append(Spacer(1, 3))
s.append(steps([("<b>The backup line</b> at the bottom of <b>Home</b> shows when you last backed up. Tap <b>Back up</b> to open <b>Backup &amp; restore</b>. If your last backup is over six weeks old, or you have two weeks of days and never backed up, the line turns orange and <b>Back up</b> turns green so you do not miss it.", A("h-backup"), 50)]))
s.append(Spacer(1, 3))
s.append(callout("Back up now and then", ["Your days live only on your phone. If it is lost or its browser data is cleared, they are gone. Once a month, on the <b>last day of the month</b>, Home shows a <b>Time to back up</b> box (only when you have days logged and have not backed up that month). Tap <b>Back up now</b>, or <b>Remind me later</b> to be asked again on the last day of next month. You are never asked on a new phone straight away, and the app works without a backup. You can always go to <b>Settings, Backup &amp; restore</b> and save a backup file somewhere safe such as " + lk("https://drive.google.com/", "Google Drive") + "."]))

s.append(Paragraph('<a name="p5"/>Part 5. How to: sites, rates and settings', h1))
s.append(Paragraph("Everything below is in <b>Settings</b> (the gear at the top right of any screen). The list under <b>Your work</b> has: <b>Site locations &amp; rates</b>, <b>NIS &amp; tax</b>, <b>Payslips</b>, <b>Timesheet</b>, <b>Public holidays</b> and <b>Backup &amp; restore</b>.", ParagraphStyle("kw5", parent=body, keepWithNext=1)))
s.append(steps([("Tap <b>Site locations &amp; rates</b> to add sites and change pay rates. The others are explained at the end of this part.", A("c-hub"), 50)]))
s.append(Paragraph("A. Add a new location", h2))
s.append(steps([
 ("Open <b>Settings</b>, then <b>Site locations &amp; rates</b>. Tap <b>+ Add</b> at the top right, or the teal button <b>+ Add new location</b> at the bottom of the list. Either one opens its own page.", A("h-add"), 50),
 ("Under <b>Site name</b>, pick the <b>Calendar colour</b>. A colour with a <b>cross</b> through it is already used by another site, but you can still pick it. The first colour nobody uses is chosen for you.", A("h-color"), 50),
 ("Type the <b>site name</b>. Under <b>Group</b>, pick the payslip the site belongs to. A group is its own payslip: in Split tax mode it pays its own PAYE, NIS and health surcharge. To start a new payslip group, choose <b>New group</b>, type its name and the standard rate.", A("c-add"), 50),
 ("<b>Role box on the day form:</b> choose <b>Standard roles</b> (the day form shows the Role list, for example Client medic) or <b>Type in a location</b>. With a typed location, you type the place on each day (for example Dolphin platform) and it goes in the <b>Client assigned</b> column of the time sheet.", A("d-typed"), 50),
 ("<b>How the site is paid:</b> <b>Hourly</b> uses the group's hourly rates, the overtime pattern and the <b>lunch check</b> Yes or No. For hourly sites, the <b>Overtime hours</b> list offers ready-made patterns and <b>Custom (type the hours in)</b>: choose Custom and fill in how many hours of the day are paid at 1x, 1.5x, 2x and 3x for Weekday, Weekend and Holiday (type 1000 for no limit); <b>Add site</b> turns on once all three rows have some hours. <b>Fixed day rate</b> is for a site that pays one amount for the day (see B). A fixed day rate site never has a lunch check.", None),
 ("Tap <b>Add site</b> at the bottom of the page. Cancel closes the page without adding anything.", A("c-addbtn"), 50)]))
s.append(Paragraph("B. A fixed day rate site", h2))
s.append(steps([
 ("Choose <b>Fixed day rate</b>. Type the <b>fixed day rate</b> and, if it is different, the <b>team lead day rate</b>. Under <b>1x</b>, type the hours the fixed rate covers (for example 12). Leave it blank for a flat rate that pays the whole day, like HHSL Compound.", A("d-fixed"), 50),
 ("After the 1x hours you can set hours at <b>1.5x</b>, <b>2x</b> and <b>3x</b> (type 1000 for no limit) and the <b>hourly rate for the hours after 1x</b>.", None),
 ("<b>Weekend</b> and <b>Holiday / TAR</b> each have a <b>Same as weekday</b> tick. Untick it to give that day type its own fixed rate and its own hours.", A("d-weekend"), 50)]))
s.append(Paragraph("C. Change a rate", h2))
s.append(steps([
 ("In <b>Site locations &amp; rates</b>, tap the site to open it. Change the <b>Standard rate</b> or the <b>Team lead rate</b>.", A("c-rate"), 50),
 ("A bar appears at the bottom. Pick the date the new rate starts under <b>Take effect from</b>: today (earlier days keep their old rate), a future date, or <b>Apply to all days</b> to recalculate every day. Then tap <b>Save</b>.", A("c-effect"), 50),
 ("To change a whole group at once, use the group card above the site list: change the <b>Standard rate</b> and <b>Team lead rate</b> and tap <b>Change for all sites</b>. Tap <b>More...</b> to set the hours at 1x, 1.5x, 2x and 3x, to leave out sites that have their own rate (<b>Except</b>), and to pick the <b>Take effect from</b> date.", None),
 ("<b>Rate history:</b> at the bottom of the same page, tap <b>Rate history</b> to see every date a rate changed. Each date lists what changed, for example <b>standard rate $50 to $55</b>, so you can check that old pay was not touched: days before a date keep the rates they had. <b>Show the rates in force on</b> shows the rates for any day, and <b>Delete</b> removes a set of rates (those days then use the rates before it).", A("h-history"), 50)]))
s.append(Paragraph("D. Give a role its own pay", h2))
s.append(steps([
 ("Open the site. Under <b>Role rates</b>, type a role (for example Offshore) in <b>Add another role</b> and tap <b>Add role</b>. Give the role its own rate and, if needed, its own hours. Leave it blank to use the site's standard rate.", A("c-roles"), 50),
 ("When you add a job on the calendar, you pick the role under the site.", None)]))
s.append(Paragraph("E. Set the overtime hours", h2))
s.append(steps([
 ("Open the site and scroll to <b>Overtime hours</b>. Pick a <b>template</b>, or type the hours yourself: how many hours of the day are paid at 1x, 1.5x, 2x and 3x, for weekdays, weekends and holidays. Type 1000 for no limit.", A("c-hours"), 50),
 ("For a site that pays one amount a day, use <b>Fixed day rate</b> (see B) instead. Tap <b>Remove site</b> at the very bottom of a site to delete it.", None)]))
s.append(Paragraph("F. The other settings", h2))
s.append(steps([
 ("<b>Public holidays:</b> Settings, <b>Public holidays</b>. Holidays show in red on the calendar and new jobs on them are marked. Divali and Eid change every year, so add them with <b>Add a holiday</b>.", None),
 ("<b>NIS &amp; tax:</b> Settings, <b>NIS &amp; tax</b>. The NIS table, PAYE and health surcharge. A saved change starts on its <b>Take effect from</b> date; older months keep the rules in force on their date.", None),
 ("<b>Payslips:</b> Settings, <b>Payslips</b>. Choose <b>Split</b> (each payslip is taxed on its own) or <b>Combined</b> (everything is taxed once), and the payslip names. The same Split / Combined switch is on the Home screen, at the top right of the Month summary and the Year summary, and beside <b>View as table</b> under <b>Gross by payslip</b> on the Charts tab. It is one setting for the whole app: change it anywhere and every screen, including this one, follows and recalculates.", None),
 ("<b>Timesheet:</b> Settings, <b>Timesheet</b>. Your name, the HHSL time sheet form and which jobs go on it (see Part 6).", None),
 ("<b>Backup &amp; restore:</b> Settings, <b>Backup &amp; restore</b>. Save a backup file, restore one, or import from a spreadsheet (see Part 3).", None)]))

s.append(Paragraph('<a name="p6"/>Part 6. Set it up your way', h1))
s.append(steps([
 ("<b>Colour and lunch for each site:</b> Settings, <b>Site locations &amp; rates</b>, open a site. Pick its calendar colour. An opened site keeps its name under the top bar as you scroll; tap the name to fold it. For an hourly site, set <b>Job requires lunch check</b> to <b>No</b> if it has no lunch deduction, and the day form hides the lunch options. A fixed day rate site never has a lunch check.", Bs("b-site"), 50),
 ("<b>Which jobs go on your time sheet:</b> Settings, <b>Timesheet</b>. The sentence at the top reads out what is included. Tick <b>Client medic at every site</b> and <b>Other jobs</b> if you want all of them on the form.", A("f-top"), 50),
 ("Below that there is one row for each site. <b>Tick the site</b> to put every day at that site on the time sheet. Leave it unticked and open <b>Roles</b> to tick only certain roles (for example Client medic at PLNL). A ticked site shows <b>Shows as … · change</b>: tap it to change the text in the Client assigned column. Press <b>Save</b>.", A("f-sites"), 50)]))

s.append(Paragraph('<a name="p7"/>Part 7. Share the app with someone else', h1))
s.append(Paragraph("To give a colleague the app you send them <b>three things</b> on WhatsApp: <b>1. the app link</b>, <b>2. the starter kit file</b> and <b>3. this guide</b>. All three buttons are in one place in the app, and you do it all from your phone.", ParagraphStyle("kw", parent=body, keepWithNext=1)))
s.append(steps([
 ("Open <b>Settings</b> (the gear) and find <b>Share this app</b>. Tap it (or <b>More…</b>) to unfold it: the three buttons are inside. While it is open and you scroll, its title stays under the top bar; tap the title to fold it again. (The <b>Install on your phone</b> help at the top of Settings is hidden once the app is installed.)", A("a-share"), 50),
 ("<b>Send the link.</b> Tap <b>Share link</b>, pick <b>WhatsApp</b> and the person.", None),
 ("<b>Send the starter kit.</b> Tap <b>Share starter kit</b>, then <b>Yes, download and share</b>. The kit is sent as a <b>PDF</b> (HHSL-starter-kit-rates.pdf), because WhatsApp lets your colleague download a PDF but only shows a text file as text. The time is added to the saved file's name so it never clashes with an earlier copy.", Bs("b-share-ask"), 50),
 ("The share menu opens. Pick <b>WhatsApp</b> (or Gmail) and the same person, and send the file.", Bs("b-share-after"), 50),
 ("<b>Send this guide.</b> Tap <b>Share guide</b>, then <b>Yes, share</b>, and pick the same person. (<b>Download guide</b>, next to it, saves the guide to your Downloads instead.) The guide is built into the app, so it is always the latest one. It needs a signal the first time, because the app only downloads the guide after you say yes.", None)]))
s.append(Paragraph(f"This guide is also here, if you ever need to download it again: {lk(LINK + GUIDE_FILE, GUIDE_FILE)}", small))
s.append(Paragraph(f"Back to the top: {go('p1', 'Part 1')} · {go('p2', 'Part 2')} · {go('p3', 'Part 3')} · {go('p4', 'Part 4')} · {go('p5', 'Part 5')} · {go('p6', 'Part 6')} · {go('p7', 'Part 7')}", small))
doc.build(s)
