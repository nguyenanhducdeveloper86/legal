#!/usr/bin/env python3
"""Generate the per-app privacy / terms / support pages served by GitHub Pages.

One entry per app in APPS; every claim here is checked against the app's
project.yml, Info.plist, PrivacyInfo.xcprivacy and store/metadata.md (see the
"facts" lists in each entry). Prices come from studio/aso/pricing.json — do not
invent them here; copy the four numbers from that file.

    python3 build.py            # writes <slug>/<page>/index.html for every page in the app
    python3 build.py --check    # fails if any slug lacks one of its pages or contact email

Served at https://nguyenanhducdeveloper86.github.io/legal/<slug>/<page>/
"""
from __future__ import annotations

import sys
from pathlib import Path

EMAIL = "support@xcape.build"
EULA = "https://www.apple.com/legal/internet-services/itunes/dev/stdeula/"
APPLE_PRIVACY = "https://www.apple.com/legal/privacy/"
REPORT_PROBLEM = "https://reportaproblem.apple.com"
GOOGLE_PARTNER = "https://policies.google.com/technologies/partner-sites"
FIREBASE_PRIVACY = "https://firebase.google.com/support/privacy"
REVENUECAT_PRIVACY = "https://www.revenuecat.com/privacy"
UPDATED = "18 December 2026"
# (folder, nav label) in the order every app page shows them.
PAGE_LABELS = (("privacy", "Privacy"), ("terms", "Terms"), ("support", "Support"))
ALL_PAGES = tuple(page for page, _ in PAGE_LABELS)
LANDING_LABELS = {"privacy": "Privacy policy", "terms": "Terms of use", "support": "Support"}

STYLE = (
    ':root{color-scheme:light dark}'
    'body{font:16px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",system-ui,sans-serif;'
    'max-width:46rem;margin:0 auto;padding:2.5rem 1.25rem 5rem}'
    'h1{font-size:1.9rem;margin:0 0 1rem}'
    'h2{font-size:1.25rem;margin:2.2rem 0 .6rem}'
    'h3{font-size:1.05rem;margin:1.6rem 0 .4rem}'
    'p,li{margin:0 0 .8rem}'
    'ul{padding-left:1.1rem}'
    'table{border-collapse:collapse;width:100%;margin:0 0 1rem}'
    'th,td{text-align:left;padding:.45rem .5rem;border-bottom:1px solid rgba(128,128,128,.35)}'
    'code{font-size:.9em}'
    'nav a{margin-right:1rem}'
    'a{color:#0b62d6}'
)

# ---------------------------------------------------------------- app facts
# analytics/crash/ads/tracking are the *linked* SDKs, not the shared Integrations
# source: every app ships Integrations/*.swift, but only these link the SDK.
APPS = [
    dict(
        slug="voltcalc", name="VoltCalc",
        purpose="VoltCalc does voltage drop, wire ampacity and conduit fill to the NEC, and cites the table next to every number.",
        local=[
            "Voltage drop from source voltage, load current, run length and conductor size, for single or three phase, copper or aluminum.",
            "Ampacity from NEC Table 310.16 at 60, 75 and 90 °C for AWG 14 to 1000 kcmil, with the 310.15(C)(1) adjustment when more than three current-carrying conductors share a raceway.",
            "Conduit fill percentage against the Chapter 9 Table 1 limits.",
            "A PDF record of a saved calculation, created on the device and shared only when you share it.",
        ],
        free="VoltCalc works without a purchase; Pro unlocks unlimited saved calculations and PDF job records.",
        prices=dict(weekly="$2.99", monthly="$6.99", yearly="$29.99", lifetime="$59.99"),
        analytics=False, crash=False, ads=False, tracking=False,
        disclaimer=(
            "<p><strong>Not professional advice.</strong> VoltCalc performs published NEC formulas and table lookups. "
            "It is not electrical design, is not a substitute for a licensed electrician or a stamped design, and "
            "does not replace your jurisdiction's adopted code book. Local amendments can change the requirements. "
            "Every result shows the formula and the table it came from so a qualified person can check it.</p>"
        ),
        faq=[
            ("A result looks wrong.",
             "Every calculation prints the formula and the NEC table it used. Check the inputs against the code edition "
             "your jurisdiction adopts. If a value still looks wrong, email us the app version, the inputs and the result "
             "shown — we treat those reports as bugs."),
            ("Does it work offline?",
             "Yes. All three calculations run on the phone; no network is used for them."),
            ("How do I keep a calculation?",
             "Save the record, then share or export its PDF from the record screen. The PDF stays on your device until you "
             "send it somewhere yourself."),
        ],
    ),
    dict(
        slug="dosecalc", name="DoseCalc",
        purpose="DoseCalc does IV drip rate, weight-based dose and dilution, and prints the formula and the substituted numbers next to every answer.",
        local=[
            "IV drip rate from volume, infusion time and drop factor (10, 15, 20 or 60 gtt/mL).",
            "Dose by weight from ordered mg/kg, patient weight in kilograms or pounds, and the concentration on the vial.",
            "Dilution, C1 × V1 = C2 × V2, solved for whichever term you leave blank.",
            "A one-page PDF record of a saved calculation, created on the device.",
        ],
        free="DoseCalc works without a purchase; Pro unlocks unlimited saved calculations and PDF records.",
        prices=dict(weekly="$2.99", monthly="$6.99", yearly="$29.99", lifetime="$59.99"),
        analytics=False, crash=False, ads=False, tracking=False,
        disclaimer=(
            "<p><strong>Not professional advice, and not a protocol.</strong> DoseCalc is an arithmetic aid. It does not "
            "replace your hospital's policies, a pharmacist's verification or clinical judgment, and it is not a dosing "
            "reference. Double-check every calculation before a dose is administered. Do not use it for neonates or "
            "infants unless you have verified the dose against a neonatal reference.</p>"
        ),
        faq=[
            ("A result looks wrong.",
             "Every result prints the formula and the numbers substituted into it. Recheck the units first — gtt/mL of the "
             "set in hand changes the drip rate. Email us the app version, the inputs and the result shown if it still "
             "looks wrong."),
            ("Does it work offline?",
             "Yes. All three calculations run on the phone."),
            ("Can I record what I calculated?",
             "Save the calculation and share it as a one-page PDF from the record screen."),
        ],
    ),
    dict(
        slug="ductcalc", name="DuctCalc",
        purpose="DuctCalc sizes ductwork from airflow and velocity: the round diameter, the matching rectangle, and a warning when velocity leaves the supply or return band.",
        local=[
            "Round diameter from CFM and fpm (A = CFM ÷ fpm, D = 12 × √(4A ÷ π)) in inches and millimetres.",
            "Rectangular equivalent for the same area at an aspect ratio from 1:1 to 4:1.",
            "Velocity warnings against 600–1200 fpm for supply and 1200–1600 fpm for return.",
            "CMF or m³/h in, fpm or m/s out, chosen in the app.",
            "A local job log of saved sizes, shared as text only when you share it.",
        ],
        free="DuctCalc works without a purchase; Pro unlocks unlimited saved duct sizes and the job log.",
        prices=dict(weekly="$2.99", monthly="$6.99", yearly="$29.99", lifetime="$59.99"),
        analytics=False, crash=False, ads=False, tracking=False,
        disclaimer=(
            "<p><strong>Not professional advice.</strong> DuctCalc is sizing only. It does not perform a Manual J load "
            "calculation, does not total fitting pressure drop and does not choose a friction rate. It is not a stamped "
            "Manual D design and is not a substitute for a licensed HVAC contractor. Velocity bands follow common ACCA "
            "Manual D practice; your jurisdiction and your engineer's specification govern.</p>"
        ),
        faq=[
            ("Why does it not tell me how much air a room needs?",
             "That is a load calculation (Manual J), which DuctCalc does not do. Enter the CFM from your own load calculation "
             "or equipment schedule."),
            ("A velocity warning fired.",
             "The band shown is 600–1200 fpm for supply and 1200–1600 fpm for return. A warning is information, not a "
             "verdict — the design specification wins."),
            ("How do I share a size?",
             "Save it to the job log, then share the log as text."),
        ],
    ),
    dict(
        slug="pdfsqueeze", name="PDFSqueeze",
        purpose="PDFSqueeze compresses a PDF to a size you choose, on the device, keeping the sharpest file that still fits.",
        local=[
            "Pick a target from 50 KB to 5 MB; each page is rendered at several scales and JPEG qualities and the biggest "
            "file that still fits the target is kept.",
            "Before and after size, percentage saved and page count on the result screen.",
            "The compressed file is handed to the iOS share sheet; you choose where it goes.",
            "Compression rasterises pages, so selectable text, links and form fields do not survive it.",
        ],
        free="Three compressions are free. Pro unlocks unlimited compressions at any target size.",
        prices=dict(weekly="$2.99", monthly="$4.99", yearly="$19.99", lifetime="$39.99"),
        analytics=False, crash=False, ads=False, tracking=False,
        disclaimer=None,
        faq=[
            ("My text is no longer selectable.",
             "Compression turns each page into an image — that is how the file gets smaller. Keep the original if you need a "
             "searchable document."),
            ("It says the target cannot be reached.",
             "Very small targets on long documents can drop below readable quality. Raise the target, or split the document "
             "and compress the pages you need to shrink."),
            ("Is anything uploaded?",
             "No. PDFSqueeze reads and writes only files you pick, and it works in airplane mode."),
        ],
    ),
    dict(
        slug="contactshelf", name="ContactShelf",
        purpose="ContactShelf exports your iPhone address book as CSV or vCard, with the columns you tick, without an account or an upload.",
        local=[
            "Choose fields (name, company, title, phone, email, postal address, birthday), preview the rows, then export.",
            "CSV with RFC 4180 quoting and UTF-8, so accented names and commas survive Excel, Numbers and Google Sheets.",
            "vCard 3.0 (.vcf) for Apple Contacts, Google Contacts and Outlook.",
            "Long address books are split into numbered files of 500 contacts.",
        ],
        free="The first 25 contacts of the address book export free. Pro exports the whole address book, in files of 500 contacts.",
        prices=dict(weekly="$1.99", monthly="$3.99", yearly="$14.99", lifetime="$24.99"),
        analytics=False, crash=False, ads=False, tracking=False,
        lines=[
            "<p><strong>Contacts permission is used on the device only.</strong> ContactShelf asks for read access to your "
            "contacts so it can build the CSV or vCard file. It reads them, writes the export to a file on the phone, and "
            "sends nothing anywhere. It never edits, creates or deletes a contact. Revoke the permission at any time in "
            "iOS Settings → Apps → ContactShelf → Contacts; the app then cannot read the address book and cannot export.</p>",
        ],
        disclaimer=None,
        faq=[
            ("Nothing exports.",
             "Check iOS Settings → Apps → ContactShelf → Contacts. Without read access the app has nothing to export. "
             "Full access is required; limited access shows only the contacts you selected."),
            ("Where does the exported file go?",
             "Wherever you send it from the share sheet — Files, Mail, AirDrop, another app. ContactShelf does not keep a "
             "copy on a server because there is no server."),
            ("Is this a backup?",
             "It is an export tool. Keep the exported file somewhere safe, and check an export before importing it into "
             "another address book."),
        ],
    ),
    dict(
        slug="permitprep", name="PermitPrep",
        purpose="PermitPrep is practice for the California learner's permit test: 150 hand-written questions, 40 per session, progress saved on the phone.",
        local=[
            "Sessions draw 40 questions from 150, each with four answers, one correct choice and a short explanation.",
            "Every answer is saved on the device, so a session resumes where you stopped.",
            "Ten handbook topics, from right-of-way and signs to BAC limits, sharing the road and licence penalties.",
            "Only the California set is available in this version; other states are marked as coming and are not sold as content.",
        ],
        free="One practice session a day is free. Pro removes the daily session limit for the content that is available; it does not add states or questions that this build does not contain.",
        prices=dict(weekly="$2.99", monthly="$6.99", yearly="$19.99", lifetime="$29.99"),
        analytics=False, crash=False, ads=False, tracking=False,
        disclaimer=(
            "<p><strong>Not affiliated with any DMV.</strong> PermitPrep is an independent study aid. It is not affiliated "
            "with, endorsed by, or connected to the California Department of Motor Vehicles or any other state agency. "
            "Questions are written from the published California Driver's Handbook; they are not the official exam, and a "
            "score in this app is not an official pass or fail. Always check the current handbook and your state's rules.</p>"
        ),
        faq=[
            ("Where are the other 49 states?",
             "Not in this version. The state picker shows them as unavailable, and no purchase unlocks them."),
            ("The daily session limit reset.",
             "One session per day is free. A Pro purchase removes the limit."),
            ("Are these the real exam questions?",
             "No. They are hand-written practice questions based on the published handbook, and the app says so."),
        ],
    ),
    dict(
        slug="lexi6k", name="Lexi6k",
        purpose="Lexi6k is 6,000 English vocabulary flashcards with spaced repetition and Vietnamese meanings, offline.",
        local=[
            "6,000 word cards in the app bundle, with meanings from an open CC BY-SA 4.0 dictionary; audio is the system voice.",
            "Spaced repetition schedules each card from your own answers.",
            "Progress and settings are stored on the phone.",
            "Free tier: set 1 (1,000 words) and 20 new words a day.",
        ],
        free="Set 1 (1,000 words) and 20 new words a day are free. Pro unlocks sets 1–6 (6,000 words) and 60 new words a day.",
        prices=dict(weekly="$2.99", monthly="$6.99", yearly="$29.99", lifetime="$49.99"),
        analytics=True, crash=True, ads=False, tracking=False,
        disclaimer=None,
        faq=[
            ("My purchase did not unlock the full word list.",
             "Open the unlock screen and tap Restore Purchases. Make sure the device is signed in with the same Apple "
             "Account that bought it."),
            ("Can I study offline?",
             "Yes. All 6,000 cards ship inside the app; no download and no account are needed."),
            ("Where do the Vietnamese meanings come from?",
             "An open dictionary published under CC BY-SA 4.0. The About screen names it."),
        ],
    ),
    dict(
        slug="quietqr", name="QuietQR",
        purpose="QuietQR generates QR codes for Wi-Fi, contacts, links, events and more, entirely on the phone.",
        local=[
            "Ten code types: Wi-Fi (WPA/WEP/open, hidden networks), vCard 3.0, MECARD, URL, text, email, SMS, phone, "
            "geo location and VEVENT.",
            "54 ready-made templates, editable after you pick one.",
            "Correct escaping of SSID and name characters; UTF-8, so Vietnamese diacritics survive a scan.",
            "Save the PNG to Photos, share it anywhere, and reopen past codes from a local history.",
        ],
        free="Five exports are free. Pro unlocks unlimited codes, all templates and the local history.",
        prices=dict(weekly="$1.99", monthly="$3.99", yearly="$14.99", lifetime="$24.99"),
        analytics=False, crash=False, ads=False, tracking=False,
        lines=[
            "<p><strong>Photos access is add-only.</strong> QuietQR asks for permission to add images to your photo library "
            "when you save a code. It cannot read, browse or modify the rest of your library, and nothing is uploaded.</p>",
            "<p><strong>No camera.</strong> QuietQR only creates codes. It does not scan codes and cannot read anyone else's "
            "code.</p>",
        ],
        disclaimer=None,
        faq=[
            ("A saved code is missing from Photos.",
             "Check iOS Settings → Apps → QuietQR → Photos. Add-only access is enough to save; without it, use the share "
             "sheet instead."),
            ("Does it scan QR codes?",
             "No. It is a generator. Use the iOS Camera app to scan."),
            ("Wi-Fi codes with a hidden network.",
             "Tick the hidden-network option in the Wi-Fi form; some scanners require it to join."),
        ],
    ),
    dict(
        slug="calmtiles", name="CalmTiles",
        purpose="CalmTiles is mahjong solitaire: 2,000 layouts generated on the device, unlimited undo, hints and shuffle, and no timer.",
        local=[
            "800 easy, 800 medium and 400 three-layer boards, each generated from a fixed seed and solvable by construction.",
            "Unlimited undo, a hint that follows a proven path to a cleared board, and a shuffle into a new solvable "
            "arrangement.",
            "Cleared levels and preferences stay on the phone.",
            "No timer and no accounts.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials; it does not add boards, and nothing else is promised.",
        prices=dict(removeads="$3.99"),
        subs=False,
        # project.yml declares FirebaseAnalytics/FirebaseCrashlytics in a second
        # "dependencies:" key, which YAML drops, and packages: lists only
        # google-mobile-ads — CalmTiles.xcodeproj has no Firebase reference, so
        # this build links AdMob only. Flip these two when the SDK is really linked.
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        faq=[
            ("How do I remove the ads?",
             "Buy the ad-free upgrade on the upgrade screen, then Restore Purchases on another device signed in with the same "
             "Apple Account. Ad-free does not add levels — every layout is already included."),
            ("A board looks impossible.",
             "Every board is solvable by construction. Undo as far back as you like, ask for a hint that follows a proven "
             "path, or shuffle the remaining tiles into a new solvable arrangement."),
            ("Can I turn off ad tracking?",
             "Yes. iOS Settings → Privacy & Security → Tracking. In the EEA and UK, Google's consent form appears before ads "
             "are requested the first time."),
        ],
    ),
    dict(
        slug="jigsawcalm", name="JigsawCalm",
        purpose="JigsawCalm is jigsaw puzzles: 40 photographs and 12 generated abstract scenes, three cuts each, progress saved per puzzle.",
        local=[
            "52 pictures — 40 photographs shipped in the app, 12 abstract scenes drawn on the device — and three cuts each "
            "(3×3, 4×4, 8×6).",
            "Pieces snap in when you get close; progress is saved per picture and per cut on the phone.",
            "Pictures and cuts are never downloaded; the game works in airplane mode.",
        ],
        free="The game is free with ads. Pro removes all ad formats; it does not add pictures or cuts, and nothing else is promised.",
        prices=dict(weekly="$0.99", monthly="$1.99", yearly="$9.99", lifetime="$14.99"),
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        faq=[
            ("How do I remove the ads?",
             "Buy the ad-free upgrade on the upgrade screen. On another device, sign in with the same Apple Account and tap "
             "Restore Purchases. Every picture and cut is already included either way."),
            ("My progress disappeared.",
             "Progress is per picture and per cut, stored on this phone. Deleting the app deletes it, and there is no cloud "
             "sync to restore it from."),
            ("Can I turn off ad tracking?",
             "Yes. iOS Settings → Privacy & Security → Tracking. In the EEA and UK, Google's consent form appears before ads "
             "are requested the first time."),
        ],
    ),
    dict(
        slug="quietsolitaire", name="QuietSolitaire",
        purpose="QuietSolitaire is FreeCell: numbered deals, unlimited undo and hints that name one legal move.",
        local=[
            "Numbered, seeded deals — the same number always restores the same 52 cards.",
            "Unlimited undo with no counter, and hints that name and highlight one legal move without playing it for you.",
            "No timer, no gambling, no chips, and no account.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials; undo and hints are free and stay free.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        faq=[
            ("How do I remove the ads?",
             "Buy the ad-free upgrade on the upgrade screen, then Restore Purchases on another device signed in with the "
             "same Apple Account."),
            ("Can I play a specific deal again?",
             "Yes. Every deal is seeded, so deal 1287 is the same 52 cards in the same order on any device."),
            ("Is undo limited?",
             "No. Undo is unlimited and is not part of any purchase."),
        ],
    ),
    dict(
        slug="sudokuquiet", name="SudokuQuiet",
        purpose="SudokuQuiet is sudoku with exactly one solution per puzzle and hints that name the technique instead of printing the answer.",
        local=[
            "Puzzles generated on the phone by backtracking, with cells removed only while the puzzle keeps a single "
            "solution.",
            "Hints name the technique — naked single, hidden single, locked candidates — and show why it works.",
            "Levels are set by the deduction the puzzle forces, not by the number of blank cells.",
            "Pencil marks and unlimited undo, on the phone only. A clock counts up if you want it; nothing expires and "
            "nothing fails you when it runs long.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials; hints, levels and undo are free and stay free.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        faq=[
            ("How do I remove the ads?",
             "Buy the ad-free upgrade on the upgrade screen, then Restore Purchases on another device signed in with the "
             "same Apple Account."),
            ("The hint does not give me a number.",
             "That is deliberate. A hint names the technique and the cells, so you find the number yourself."),
            ("Can I turn off ad tracking?",
             "Yes. iOS Settings → Privacy & Security → Tracking. In the EEA and UK, Google's consent form appears before ads "
             "are requested the first time."),
        ],
    ),
    dict(
        slug="fruitfizz", name="Fruit Fizz: Match Quest",
        purpose="Fruit Fizz is a soda-bar match-3: swap neighbouring fruits, clear the order and watch the glass fizz over.",
        local=[
            "Eight-by-eight boards of six fruit shapes; swap two neighbours to line up three or more and the matches "
            "clear, fruit falls and new fruit fills in.",
            "Four in a line leaves a row or column fizz, crossing lines leave a bomb, five in a line leaves a colour burst.",
            "200 levels, each measured by a practice bot and tuned until it sits in its own difficulty band; a breather "
            "every tenth level and a badge on every twenty-fifth.",
            "Goals are an order of one fruit, jelly tiles to clear or crates to drop to the floor. Each board has a move "
            "budget and no timer.",
            "The board is seeded, so the same moves always replay to the same board; when no swap is left the board "
            "shuffles instead of ending the round.",
            "Coins are earned by finishing levels and by the daily reward, and are spent on hints and undo pockets. "
            "Progress, coins and settings stay on the phone.",
        ],
        free=("The game is free with ads. Remove Ads is one payment that stops every ad format; the Starter Pack adds coins "
              "and undo pockets. No purchase unlocks a level — all 200 are already in the app."),
        prices=dict(removeads="$3.99", starter="$2.99",
                    coins_small="$1.99", coins_medium="$4.99", coins_large="$9.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads on the shop screen, then Restore Purchases on another device signed in with the same Apple "
             "Account. It stops ad requests for good; levels, coins and hints are unchanged otherwise."),
            ("A board feels impossible.",
             "Each board has a move budget measured by a bot, so it has been finished inside that budget. Undo as far "
             "back as you like, spend 30 coins on a hint, or take the optional video for one after your first win."),
            ("I ran out of moves.",
             "The lose sheet offers five more moves for coins, or a rewarded video. Nothing expires and you can replay "
             "the level as often as you like."),
            ("Can I turn off ad tracking?",
             "Yes. iOS Settings → Privacy & Security → Tracking. In the EEA and UK, Google's consent form appears before "
             "ads are requested the first time, and declining still leaves non-personalised ads."),
            ("Where is my progress?",
             "On this phone only. There is no account and no cloud sync, so deleting the app deletes progress and coins."),
        ],
    ),
    dict(
        slug="llamalatin", name="Llama Lines: Latin Square",
        purpose=("Llama Lines is a latin-square number puzzle: every row, every column and every chained group of cells "
                 "holds each number from 1 to N exactly once."),
        local=[
            "Grids from 4x4 to 7x7. A chain hops sideways, up and diagonally, so the regions are drawn leashes rather "
            "than square boxes.",
            "Every level is generated on the phone with exactly one solution; a clue is dropped only while the solver can "
            "still prove the answer is unique.",
            "Hints place or repair one digit from that solution, undo covers every move, and pencil notes stay in the "
            "round until you clear them.",
            "No countdown timer: each level has a move budget shown as moves remaining. Progress, coins and settings are "
            "stored on the phone only.",
        ],
        free=("The game is free with ads. Remove Ads is one payment that stops every ad format; the Starter Pack adds coins "
              "and hints. No purchase unlocks a level — levels past 200 are generated in the app."),
        prices=dict(removeads="$3.99", starter="$2.99",
                    coins_small="$1.99", coins_medium="$4.99", coins_large="$9.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads on the shop screen, then Restore Purchases on another device signed in with the same Apple "
             "Account. It stops ad requests for good; levels, coins and hints are unchanged otherwise."),
            ("What is a chain?",
             "A chain is one leash of N cells drawn across the grid. Those cells must also hold 1 to N once each, on top "
             "of the row and column rules."),
            ("Is it sudoku?",
             "No. Sudoku boxes are 3x3 squares; here a chain can bend and hop in eight directions, and the grid is 4x4 to "
             "7x7. The rule it shares with sudoku is the one about no repeats."),
            ("I ran out of moves.",
             "The lose sheet offers five more moves for coins, and you can replay the level as often as you like. "
             "Nothing expires."),
            ("Can I turn off ad tracking?",
             "Yes. iOS Settings → Privacy & Security → Tracking. In the EEA and UK, Google's consent form appears before "
             "ads are requested the first time, and declining still leaves non-personalised ads."),
            ("Where is my progress?",
             "On this phone only. There is no account and no cloud sync, so deleting the app deletes progress and coins."),
        ],
    ),
    dict(
        slug="noodleconnect", name="NoodleConnect",
        purpose="NoodleConnect is a number-link puzzle: 1,000 bowls of 5×5 to 7×7 where every meatball is joined to its twin "
                "and every level ships with exactly one solution.",
        local=[
            "1,000 levels, each generated on the device and checked by a solver to have exactly one solution before it is "
            "handed to a player.",
            "Three bowl sizes — 5×5, 6×6 and 7×7 — that grow as you finish levels.",
            "Drag from one meatball to its twin; noodles never cross and the bowl is full when every cell is covered.",
            "A hint that draws one whole noodle, unlimited undo, restart, and a pause that keeps the round you are in.",
            "Coins for finishing a level for the first time, spent on hints, undos and two extra noodle colours. No timer.",
        ],
        free="The game is free with ads. Every level, the hint and unlimited undo are free. The shop sells Remove Ads, a "
             "one-time Starter Pack (500 coins and 5 hints) and three coin packs; every purchase is a one-time payment, and "
             "nothing expires.",
        subs=False,
        prices=dict(removeads="$3.99", starter="$2.99", coins_small="$1.99", coins_medium="$4.99", coins_large="$9.99"),
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the shop, or the Starter Pack, which also removes forced ads. On another device signed in "
             "with the same Apple Account, tap Restore purchases."),
            ("A bowl looks like it has two answers.",
             "It does not: every level is generated on the phone and only kept when a solver finds one solution. If a "
             "second answer really works, send us the level number — we treat it as a bug."),
            ("Can I buy coins twice?",
             "Yes, coin packs repeat as often as you like. Remove Ads and the Starter Pack are one-time purchases and stay "
             "active for the life of the Apple Account that bought them."),
            ("Can I turn off ad tracking?",
             "Yes. iOS Settings → Privacy & Security → Tracking. In the EEA and UK, Google's consent form appears before ads "
             "are requested the first time."),
        ],
    ),
    dict(
        slug="boomgarden", name="Boom Garden: No-Guess Mines",
        purpose=("Boom Garden is a deduction puzzle: dig the soil, read the seed-packet numbers and plant a flower on every "
                 "mole trap you can prove is buried there. No garden ever needs a lucky click."),
        local=[
            "Boards run from 8x8 up to 14x18 with three hearts per garden. A trap costs one heart and plays a cartoon "
            "boing; the round ends after the third, and retrying the same garden is free.",
            "All 200 gardens are run through a solver before they ship — single-cell logic, the pair rule and the "
            "end-game trap count. A garden that could not be finished without guessing is thrown out.",
            "Pinch to zoom between 1x and 3.5x and drag to pan the wide plots, with a chip that snaps the board back.",
            "A first clear pays 15 to 25 coins depending on stars. One hint costs 30 coins, three undos cost 20, and the "
            "daily worm fund pays 25 to 200 coins. Three cosmetic neckerchiefs are bought with earned coins.",
            "Progress, coins and settings stay in this app's own storage on the phone, with no account and no sync.",
        ],
        free=("The game is free with ads. Remove Ads is one payment that stops every ad format; the Starter Pack adds 500 "
              "coins and 5 hints. No purchase unlocks a level — all 200 are already in the app."),
        prices=dict(removeads="$3.99", starter="$2.99",
                    coins_small="$1.99", coins_medium="$4.99", coins_large="$9.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in Moley's tool shed, then Restore Purchases on another device signed in with the same Apple "
             "Account. It stops ad requests for good; gardens, coins and hints are unchanged otherwise."),
            ("A garden feels like a coin flip.",
             "It is not: every garden is finished by a solver using only provable moves before it ships, so there is "
             "always a next move you can prove. Send the level number if you find one that needs a guess — we treat it "
             "as a bug and replace the garden."),
            ("I ran out of hearts.",
             "The lose screen offers five spare hearts and one undo for 20 coins, an optional video, or a free retry of "
             "the same garden. Nothing expires."),
            ("Can I turn off ad tracking?",
             "Yes. iOS Settings → Privacy & Security → Tracking. In the EEA and UK, Google's consent form appears before "
             "ads are requested the first time, and declining still leaves non-personalised ads."),
            ("Where is my progress?",
             "On this phone only. There is no account and no cloud sync, so deleting the app deletes progress and coins."),
        ],
    ),
    dict(
        slug="lamplab", name="Lamp Lab: Light Up Puzzle",
        purpose=("Lamp Lab is a lamp-placement logic puzzle: hang bulbs until every cell is lit, keep bulbs out of each "
                 "other's line of sight, and match the number on every wall."),
        local=[
            "Akari rules on boards from 7x7 to 10x10: a bulb lights its row and column until a wall stops the beam, a "
            "numbered wall wants exactly that many bulbs beside it, and two bulbs may never see each other.",
            "Each level is generated on the phone from its own number with a fixed seed, so level 37 is the same board "
            "on every launch and on any phone. The trail has no fixed end.",
            "A hint highlights one bulb of a proven solution, undo is unlimited and free, and a first clear pays coins.",
            "Progress, stars, coins and settings stay in this app's own storage on the phone, with no account and no sync.",
        ],
        free=("The game is free with ads. Remove Ads is one payment that stops every ad format; the Starter Pack adds 500 "
              "coins and 5 hints, and the three coin packs are optional. No purchase unlocks a level."),
        prices=dict(removeads="$3.99", starter="$2.99",
                    coins_small="$1.99", coins_medium="$4.99", coins_large="$9.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in Watts' supply bench, then Restore Purchases on another device signed in with the same "
             "Apple Account. It stops banner and interstitial requests for good; optional reward videos stay optional."),
            ("The board will not light up.",
             "Every level is solved by the app's own solver before the light is drawn, so a solvable answer always "
             "exists. Check the wall numbers first — a hidden number still applies — and tap Hint for one bulb that "
             "belongs. Send the level number if a board still looks impossible; we treat it as a bug."),
            ("Are any purchases recurring?",
             "No. Every purchase in this app is charged once, nothing renews, and the free game plays every "
             "level in the trail."),
            ("Can I turn off ad tracking?",
             "Yes. iOS Settings → Privacy & Security → Tracking. In the EEA and UK, Google's consent form appears before "
             "ads are requested the first time, and declining still leaves non-personalised ads."),
            ("Where is my progress?",
             "On this phone only. There is no account and no cloud sync, so deleting the app deletes progress and coins."),
        ],
    ),
    dict(
        slug="traffictantrum", name="Traffic Tantrum: Unblock",
        purpose=("Traffic Tantrum is a slide-the-traffic puzzle: nudge the toy cars along their own lanes until the "
                 "grumpy red car rolls out of the exit."),
        local=[
            "Tap or drag a car and it rolls as far as its lane allows. Vehicles only move along their own line, and the "
            "run ends when the hero car leaves the right edge of the yellow row.",
            "Every jam is built on the phone from the level number with a fixed seed, then solved by a breadth-first "
            "search that proves the shortest route, so level 37 is the same jam on every launch and on any phone. The "
            "trail has no fixed end.",
            "Stars follow the move count against that proven shortest route; each level has a move budget and no timer.",
            "A hint highlights one move of a proven solution, undo pockets are spent one at a time, a first clear pays "
            "coins and the map pays a daily bonus. Optional reward videos can pay a free hint, five extra moves or double "
            "a win.",
            "Progress, stars, coins and settings stay in this app's own storage on the phone, with no account and no sync.",
        ],
        free=("The game is free with ads. Remove Ads is one payment that stops every ad format; the Starter Pack adds 500 "
              "coins and 5 hints, and the three coin packs are optional. No purchase unlocks a level."),
        prices=dict(removeads="$3.99", starter="$2.99",
                    coins_small="$1.99", coins_medium="$4.99", coins_large="$9.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the shop, then Restore Purchases on another device signed in with the same Apple Account. "
             "It stops banner and interstitial requests for good; optional reward videos stay optional."),
            ("The jam looks impossible.",
             "Every jam is solved by the app's own solver before it is drawn, so a route always exists. Tap Hint for the "
             "next move of a proven one. If a level still looks stuck, send the level number; we treat it as a bug."),
            ("Are any purchases recurring?",
             "No. Every purchase in this app is charged once, nothing renews, and the free game plays every "
             "level in the trail."),
            ("Can I turn off ad tracking?",
             "Yes. iOS Settings → Privacy & Security → Tracking. In the EEA and UK, Google's consent form appears before "
             "ads are requested the first time, and declining still leaves non-personalised ads."),
            ("Where is my progress?",
             "On this phone only. There is no account and no cloud sync, so deleting the app deletes progress, stars and "
             "coins."),
        ],
    ),
    dict(
        slug="hamsterhaul", name="Hamster Haul",
        purpose=("Hamster Haul is a crate-pushing puzzle: nudge Biscuit the hamster around a snack warehouse until every "
                 "wooden crate sits on a glowing dot. Walking is free and only a push spends the move budget."),
        local=[
            "One to four crates in rooms from 6×6 to 9×9. The level you open is generated on the phone from its number "
            "and solved by the app's own search before it is drawn, so a route always exists and level 37 is the same "
            "warehouse on every launch. The trail has no fixed end.",
            "Stars follow the push count against the level's proven best. There is no timer, and every tenth level is "
            "pitched at the easy end of its band as a breather.",
            "A hint shows the next push of a proven route and undo steps back one push; both are paid from coins, and "
            "coins are earned for free as well.",
            "Finishing a level pays coins, the daily snack tin pays 25 to 200 coins across a seven-day streak, and coins "
            "also buy the mint and sunset hamster coats. Optional reward videos can pay a hint, double a win or double "
            "the daily reward.",
            "Progress, stars, coins and settings stay in this app's own storage on the phone, with no account and no "
            "sync.",
        ],
        free=("The game is free with ads. Remove Ads is one payment that stops every ad format; the Starter Pack adds 500 "
              "coins and 5 hints; the three coin packs are optional. No purchase unlocks a level."),
        prices=dict(removeads="$3.99", starter="$2.99",
                    coins_small="$1.99", coins_medium="$4.99", coins_large="$9.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the snack pantry, then Restore Purchases on another device signed in with the same Apple "
             "Account. It stops banner and interstitial requests for good; optional reward videos stay optional."),
            ("A crate is stuck in a corner.",
             "Undo steps back one push, and a hint shows the next push of the route the app proved before it drew the "
             "room. Nothing in this game needs a purchase to be cleared; if a level still looks stuck, send the level "
             "number and we treat it as a bug."),
            ("Are any purchases recurring?",
             "No. Every purchase in this app is charged once, nothing renews, and the free game plays every "
             "level in the trail."),
            ("Can I turn off ad tracking?",
             "Yes. iOS Settings → Privacy & Security → Tracking. In the EEA and UK, Google's consent form appears before "
             "ads are requested the first time, and declining still leaves non-personalised ads."),
            ("Where is my progress?",
             "On this phone only. There is no account and no cloud sync, so deleting the app deletes progress, stars and "
             "coins."),
        ],
    ),
    dict(
        slug="pixelpickle", name="Pixel Pickle: Nonograms",
        purpose=("Pixel Pickle is a nonogram (picross) puzzle: every row and column carries a list of clue numbers, and "
                 "filling exactly those runs draws the hidden picture. The game's own line solver decides every cell of "
                 "a puzzle before it is shown, so a board can always be finished without guessing."),
        local=[
            "Boards grow from 5×5 warm-ups to full 15×15 pictures: 5×5 for levels 1–20, 10×10 for 21–200, 10×15 for "
            "201–600 and 15×15 from 601. The trail has no fixed end — each level is generated on the phone from its "
            "number, so level 201 is the same picture on every launch.",
            "Tap to fill a pixel, drag to paint a row, and switch to X notes to mark the cells you have proven empty. "
            "Clue numbers fade once their row or column is finished.",
            "A hint fills one cell that your own notes already prove, and undo steps back one pixel; both are paid from "
            "coins, and coins are earned for free as well.",
            "Challenge mode ends a round after three pixels that contradict the picture; Relax mode removes that limit "
            "and lets you work the same puzzles without pressure.",
            "Finishing a picture pays coins, the daily reward adds more, and coins also buy the mint and sunset skins. A "
            "reward video can continue a round that ran out in challenge mode.",
            "Progress, coins, skins and settings stay in this app's own storage on the phone, with no account and no "
            "sync.",
        ],
        free=("The game is free with ads. Remove Ads is one payment that stops banner and interstitial ads; the Starter "
              "Pack adds coins and hints; the three coin packs are optional. No purchase unlocks a level."),
        prices=dict(removeads="$3.99", starter="$2.99",
                    coins_small="$1.99", coins_medium="$4.99", coins_large="$9.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the shop, then Restore Purchases on another device signed in with the same Apple Account. "
             "It stops banner and interstitial requests for good; the optional reward video stays optional."),
            ("I am stuck on a puzzle.",
             "You never have to guess: mark the cells you have proven empty with X notes and re-read the clues — a row or "
             "column with one long run plus an X or two usually collapses. A hint fills a single cell your own notes "
             "already prove, so it never reveals the picture for you."),
            ("Are any purchases recurring?",
             "No. Every purchase in this app is charged once, nothing renews, and the free game plays every "
             "level in the trail."),
            ("Can I turn off ad tracking?",
             "Yes. iOS Settings → Privacy & Security → Tracking. In the EEA and UK, Google's consent form appears before "
             "ads are requested the first time, and declining still leaves non-personalised ads."),
            ("Where is my progress?",
             "On this phone only. There is no account and no cloud sync, so deleting the app deletes progress, coins and "
             "skins."),
        ],
    ),
    dict(
        slug="monstermath", name="Monster Math: Cage Sums",
        purpose=("Monster Math is a cage-sums number puzzle: every cage must reach its corner number with addition, "
                 "subtraction, multiplication or division, and every row and column holds 1 to N exactly once. A level is "
                 "kept only when the counting solver finds exactly one solution."),
        local=[
            "Grids run from 3×3 up to 7×7. Each level is generated on the phone from its own number, so level 40 is the "
            "same puzzle on every launch, and the trail keeps producing new levels as you climb.",
            "Cages carry a target and an operator: + and × anywhere, − and ÷ only between two cells. Single-cell cages "
            "ship filled in, so each cage is a real clue.",
            "Difficulty is the hardest rule a puzzle actually needs — naked single, cage combinations, hidden single, "
            "naked pair. A level that would need trial and error is regenerated or simplified before you see it.",
            "A hint names the technique that applies and points at the cell it decides; undo steps the board back a move. "
            "One hint costs a hint token, or 30 coins.",
            "The first clear of a level pays coins depending on your stars; the seven-day snack tin adds more. Coins buy "
            "hints, three undos and the two extra Chomper skins.",
            "Progress, coins, skins and settings stay in this app's own storage on the phone, with no account and no sync.",
        ],
        free=("The game is free with ads. Remove Ads ($3.99) is a one-time payment that stops banner and interstitial ads; "
              "Unlock All Levels ($4.99) is a one-time payment that opens every level; the Starter Pack adds 500 coins and "
              "5 hints; and the three coin packs are optional."),
        prices=dict(removeads="$3.99", unlock="$4.99", starter="$2.99",
                    coins_small="$1.99", coins_medium="$4.99", coins_large="$9.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in Chomper's cave shop, then Restore purchases on another device signed in with the same "
             "Apple Account. It stops banner and interstitial requests; the optional reward video stays optional."),
            ("A cage looks like it has two answers.",
             "It does not: a cage merge is kept only if the counting solver still finds exactly one solution, and the "
             "test suite replays generated levels to a win. If a grid genuinely has a second answer, send the level "
             "number — we treat it as a bug."),
            ("Are any purchases recurring?",
             "No. Remove Ads, Unlock All Levels, the Starter Pack and the coin packs are all one-time purchases, and nothing renews."),
            ("Can I turn off ad tracking?",
             "Yes. iOS Settings → Privacy & Security → Tracking. In the EEA and UK, Google's consent form appears before "
             "ads are requested the first time, and declining still leaves non-personalised ads."),
            ("Where is my progress?",
             "On this phone only. There is no account and no cloud sync, so deleting the app deletes progress, coins and "
             "skins."),
        ],
    ),
    dict(
        slug="jellysort", name="Jelly Sort: Color Jars",
        purpose=("Jelly Sort is a colour-pour puzzle: tap a jar to lift it, tap another to pour, and the whole top colour "
                 "moves at once. A level is cleared when every jar is either empty or full of a single colour."),
        local=[
            "1000 levels, each generated on the phone from its own number and checked by the app's own search before it is "
            "drawn, so a level is solvable and level 240 is the same puzzle on every launch and after every relaunch.",
            "Early levels use three colours; the board grows to seven to nine and then ten to twelve colours, with two spare "
            "jars for most levels and one spare jar on every fifth level once the big boards start.",
            "Each level carries a pour budget, set from the shortest solution the solver proved plus a margin. Running out "
            "of pours ends the round; restarting the level is always free.",
            "Every jelly colour also draws a small symbol, so a jar can be read without relying on colour alone.",
            "A hint highlights the next pour of a route the solver agrees with: one hint token, or 30 coins. Undo steps the "
            "board back one pour and the wallet starts with three of them.",
            "Coins pay for hints, three undos (20 coins), five more pours (20 coins) and one extra empty jar (40 coins), and "
            "buy the mint and sunset jar looks. Coins are earned by clearing a level, by the seven-day daily wobble and by "
            "optional reward videos.",
            "Progress, stars, coins, skins and the current round stay in this app's own storage on the phone, with no "
            "account and no sync.",
        ],
        free=("The game is free with ads. Remove Ads is one payment that stops banner and interstitial ads; the Starter "
              "Pack adds coins and hints; the three coin packs are optional. No purchase unlocks a level."),
        prices=dict(removeads="$3.99", starter="$2.99",
                    coins_small="$1.99", coins_medium="$4.99", coins_large="$9.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in Wobble's shop, then Restore purchases on another device signed in with the same Apple "
             "Account. It stops banner and interstitial requests and stops the ad code asking for tracking permission. "
             "The optional reward videos remain optional and are never shown unless you tap one."),
            ("A jar looks stuck.",
             "Pouring only moves the whole top colour onto an empty jar or onto the same colour. If nothing can move, Undo "
             "steps back a pour, and one extra empty jar can be bought for coins or earned from an optional reward video. "
             "Clearing a level never needs a purchase: restart is free."),
            ("I ran out of pours.",
             "The budget is the shortest solution the solver proved plus a margin. Restarting is free, and five more pours "
             "can be added for coins."),
            ("Are any purchases recurring?",
             "No. Remove Ads, the Starter Pack and the coin packs are all one-time purchases, and nothing renews."),
            ("Can I turn off ad tracking?",
             "Yes. iOS Settings → Privacy & Security → Tracking. In the EEA and UK, Google's consent form appears before "
             "ads are requested the first time, and declining still leaves non-personalised ads."),
            ("Where is my progress?",
             "On this phone only. There is no account and no cloud sync, so deleting the app deletes progress, coins and "
             "the jar looks you bought with coins."),
        ],
    ),
    dict(
        slug="catpet", name="catPet",
        purpose=("catPet keeps a record of your cat on your iPhone: the weight you enter at each weigh-in, the points you "
                 "record and the settings you choose, all stored on the device."),
        local=[
            "Weigh-ins you enter, with the date, so the change over time stays visible.",
            "The points you record in the app.",
            "The app's own settings, including whether sound is on.",
            "All of it stays in the app's own storage on the phone, with no account and no sync.",
        ],
        email="support@xcape.build",
        updated="23 November 2026",
        support_intro=("catPet is a small iPhone app for keeping a record of your cat: the weight you enter at each "
                       "weigh-in, the points you record and the settings you choose. Everything is kept on the device, "
                       "so most fixes happen on your phone rather than on a server."),
        pages=("privacy", "support"),
        purchases=False,
        export=False,
        analytics=False, crash=False, ads=False, tracking=False,
        lines=[
            "<p><strong>No server and no analytics.</strong> This version of catPet has no backend, no analytics SDK, no "
            "advertising SDK and no in-app purchases. Nothing you enter or do is sent to us or to anyone else.</p>",
            "<p>If a later version adds advertising or in-app purchases, this page will be updated before that version is "
            "released.</p>",
        ],
        disclaimer=None,
        faq=[
            ("I lost my data.",
             "Everything is stored only on this iPhone. There is no account, no cloud backup and no restore service, so "
             "we cannot recover records for you. Deleting the app deletes its data, and reinstalling starts empty."),
            ("My cat is losing weight. What does the app say?",
             "catPet only stores the weights and points you enter; it does not diagnose anything and does not give "
             "veterinary advice. A trend is arithmetic on your own entries. If a cat is losing weight, ask a "
             "veterinarian."),
            ("How do I turn the sound off?",
             "Open the app's settings and turn sound off. The choice is kept on this device; there is no account to "
             "change it on."),
        ],
    ),
    dict(
        slug="cryptogramquote", name="Cryptogram Quote Puzzle",
        purpose="Cryptogram Quote Puzzle lets you decode English public-domain quotes by solving a letter substitution cipher.",
        local=[
            "300 quotes in Easy, Medium and Hard, bundled with the app.",
            "Guesses entered on the QWERTY keyboard fill every position with the same coded letter.",
            "A deduction hint reveals one letter and explains a pattern, such as a contraction or a one-letter word.",
            "The daily quote is picked from the bundled library using the date on your phone.",
            "Letter guesses and progress in the main game and daily puzzle are saved on the phone.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the shop. If you reinstall or switch phones, tap Restore Purchases in the shop while "
             "signed in with the same Apple Account. Optional reward videos remain available."),
            ("What does a hint show?",
             "A hint reveals one letter and explains a clue, such as a common letter pattern or a contraction."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking. In the EEA and UK, use Google's consent form to "
             "choose whether to allow personalised ads. If you decline, you can still see non-personalised ads."),
            ("Where is my progress?",
             "On this phone only. There is no game account and no cloud sync."),
        ],
    ),
    dict(
        slug="logicgrid", name="Logic Grid",
        purpose="Logic Grid is a deduction puzzle where you use written clues to match items across categories.",
        local=[
            "300 puzzles in Easy, Medium and Hard, with three or four categories and four or five items per category.",
            "Mark a match with a check or rule out a pair with a cross. Automatic cross marks can be turned off.",
            "Hints point to one grid cell at a time and explain the clue or deduction behind the mark.",
            "The daily puzzle comes from the bundled library and is picked using the date on your phone.",
            "Completed puzzles, grid marks and the automatic cross mark setting are saved on the phone.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the shop. If you reinstall or switch phones, tap Restore Purchases in the shop while "
             "signed in with the same Apple Account. Optional reward videos remain available."),
            ("Why did crosses appear after I marked a match?",
             "Automatic cross marks rule out the other matches in that row and column. You can turn them off."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking. In the EEA and UK, use Google's consent form to "
             "choose whether to allow personalised ads. If you decline, you can still see non-personalised ads."),
            ("Where is my progress?",
             "On this phone only. There is no game account and no cloud sync."),
        ],
    ),
    dict(
        slug="tenpair", name="Ten Pair",
        purpose="Ten Pair is a number puzzle where you clear a board by pairing equal numbers or numbers that add up to ten.",
        local=[
            "300 nine-column boards in three difficulty tiers, with three, four or five starting rows.",
            "Pairs clear along an open row, column, diagonal or a path that wraps in reading order.",
            "A free hint points to a legal pair or tells you when you can add more numbers.",
            "Add Row copies the remaining numbers to the end of the board, up to five times per board.",
            "The daily board is picked on the phone by date, and your current main and daily boards are saved on the phone.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the shop. If you reinstall or switch phones, tap Restore Purchases in the shop while "
             "signed in with the same Apple Account."),
            ("Why won't these two numbers pair?",
             "They must match or add up to ten, and no uncleared number can block the path. Tap Hint to check for a legal pair."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking. In the EEA and UK, use Google's consent form to "
             "choose whether to allow personalised ads. If you decline, you can still see non-personalised ads."),
            ("Where is my progress?",
             "On this phone only. There is no game account and no cloud sync."),
        ],
    ),
    dict(
        slug="wordsearch", name="Word Search: Pure Calm Grid",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose="Word Search: Pure Calm Grid lets you find hidden words by tracing them across, up, down or diagonally in themed letter grids.",
        local=[
            "300 themed grids from 8×8 to 12×12 in Easy, Medium and Hard, plus 30 offline daily puzzles from the app bundle.",
            "Drag along a word from either end to mark it found.",
            "The word list stays visible, and the free hint highlights the next word in the list and its starting letter.",
            "The game saves how many puzzles you complete at each difficulty on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account."),
            ("What does a hint show?",
             "The free hint highlights a word in the list and its starting letter."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Word Search: Pure Calm Grid. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?",
             "On this phone only. There is no game account and no cloud sync."),
            ("Can I play offline?",
             "Yes. All 300 grids and daily puzzles work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="pure2048", name="Pure 2048",
        purpose="Pure 2048 is a number puzzle where you slide and merge equal tiles to reach a target.",
        local=[
            "Swipe or tap a direction to slide the board. Equal tiles merge, and each tile can merge once per move.",
            "Classic play uses a 4×4 or 5×5 board and aims for a 2048 tile.",
            "The app bundles 300 challenges across three difficulty levels and a rotating daily puzzle that works offline.",
            "Undo is free, and challenges have no timer or move limit.",
            "The app saves your active board's move history and completed challenges on your phone.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app's Settings. After reinstalling or switching devices, tap Restore Purchases there "
             "while signed in with the same Apple Account. Optional reward videos remain available."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking. In the EEA and UK, Google's consent form lets "
             "you decline personalised ads. If you decline, you can still see non-personalised ads."),
            ("Where is my progress?",
             "Your progress stays on this device. There is no game account or cloud sync."),
            ("What does the opening tip show?",
             "After losing a challenge, you can choose to watch a reward video for the first swipe to try on a fresh board."),
        ],
    ),
    dict(
        slug="pureblock", name="Pure Block",
        purpose="Pure Block is a puzzle game where you place shapes on an 8×8 or 10×10 board to clear full rows and columns.",
        local=[
            "The pieces come in trays of three and have fixed orientations. Place all three to reveal the next tray.",
            "After each placement, all completed rows and columns clear together.",
            "The app bundles 300 challenges across three difficulties and a rotating daily 8×8 puzzle. To solve a board, "
            "place every piece and clear every starting target.",
            "In Endless, choose an 8×8 or 10×10 board and play until no piece in the tray fits. Draws are independent of score.",
            "The app saves your challenge progress and hint balance on your phone.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the Shop. After reinstalling or switching devices, tap Restore Purchases there while "
             "signed in with the same Apple Account. Optional reward videos remain available."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking. In the EEA and UK, Google's consent form lets "
             "you decline personalised ads. If you decline, you can still see non-personalised ads."),
            ("Where is my progress?",
             "Your progress stays on this device. There is no game account or cloud sync."),
            ("Can I play offline?",
             "Yes. Challenges, the daily puzzle and Endless all run on your phone. The optional hint video needs a connection."),
        ],
    ),
    dict(
        slug="wordconnect", name="Word Connect",
        purpose="Word Connect is a crossword puzzle where you swipe a letter wheel to fill a clean grid.",
        local=[
            "Swipe from one letter to another around the wheel to spell a word; a word the pips allow but the grid does "
            "not need counts as a bonus word and still goes on your found list.",
            "The app bundles 300 grids from 8×8 to 12×12 across Easy, Medium and Hard, plus a rotating daily puzzle. "
            "Each board is a clean crossword: every placed word is a real word with a short definition, and every board "
            "places one word that uses all the wheel letters.",
            "The first hint on each puzzle is free and offline. Further hints come from the hint balance or an optional "
            "rewarded video.",
            "Letters and found words live on your phone; there is no dictionary download and no game account.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the shop. If you reinstall or switch phones, tap Restore Purchases there while signed in "
             "with the same Apple Account. Optional reward videos remain available."),
            ("What is a bonus word?",
             "Any other word the wheel can spell that the grid does not place. Swiping one is never wrong and it is kept "
             "on the board's found list, but it does not fill a cell."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking. In the EEA and UK, use Google's consent form to "
             "choose whether to allow personalised ads. If you decline, you can still see non-personalised ads."),
            ("Where is my progress?",
             "On this phone only. There is no game account and no cloud sync."),
            ("Can I play offline?",
             "Yes. Every grid, its words, their definitions and the daily puzzle are in the app, so no connection is "
             "needed. Only ads and the optional reward video need one."),
        ],
    ),
    dict(
        slug="purebackgammon", name="Pure Backgammon",
        purpose="Pure Backgammon is a puzzle game where you find the best move in a set backgammon position.",
        local=[
            "300 positions across three themes: hit a blot, enter from the bar and build a prime, and bear off. Each one "
            "is scored on its theme, so the app can show which move is best and why until you reach the target.",
            "Standard rules: one die per step, a double is four steps, a bar checker enters first, two or more opponent "
            "checkers block a point, and a play must use as many dice as it can.",
            "A rotating daily challenge uses dice dealt from a published seed. The app shows the hash before the round "
            "and the seed after it, so the dice can be checked with sha256 and cannot depend on your score.",
            "Your solved counts and the daily streak are stored on your phone. There is no game account.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the shop. If you reinstall or switch phones, tap Restore Purchases there while signed in "
             "with the same Apple Account. Optional reward videos remain available."),
            ("How are the daily dice fair?",
             "The app publishes a hash of the day's seed before the round and reveals the seed after it. Every die comes "
             "from that seed alone, so anyone can recompute the whole day's dice with sha256 and confirm they did not "
             "depend on a score."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking. In the EEA and UK, use Google's consent form to "
             "choose whether to allow personalised ads. If you decline, you can still see non-personalised ads."),
            ("Where is my progress?",
             "On this phone only. There is no game account and no cloud sync."),
            ("Can I play offline?",
             "Yes. All 300 positions, the scoring rules and the daily dice are in the app. Only ads and the optional "
             "reward video need a connection."),
        ],
    ),
    dict(
        slug="wordloom", name="Word Loom",
        purpose="Word Loom is a word-grouping puzzle: sixteen words hide four groups of four that share a theme.",
        local=[
            "Sixteen English words split into four groups of four by a shared theme; find every group to solve the board.",
            "Four wrong guesses lose the board.",
            "The app bundles 30 grids, and a new grid is chosen each day from the date. Grids from earlier days stay "
            "replayable.",
            "There is no account and no sign-in, and your progress is saved on the phone.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99) stops banners and interstitials and "
             "unlocks no extra content.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases there while signed in "
             "with the same Apple Account. It only stops ads; every grid stays available either way."),
            ("How does the daily grid work?",
             "Each day the app picks a grid from the date, so everyone playing that day gets the same words. Grids from "
             "earlier days can be replayed."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking. In the EEA and UK, use Google's consent form to "
             "choose whether to allow personalised ads. If you decline, you can still see non-personalised ads."),
            ("Where is my progress?",
             "On this phone only. There is no account and no cloud sync."),
        ],
    ),
    dict(
        slug="pureyatzy", name="Pure Yatzy",
        purpose="Pure Yatzy is a five-dice scorecard game where you choose which dice to hold and which category to score.",
        local=[
            "A classic Yatzy scorecard with 13 scoring boxes.",
            "300 score-target challenges and 30 daily challenges.",
            "A 35-point upper bonus when the Ones through Sixes boxes total at least 63.",
            "Up to three rolls per turn, with fair dice rolls determined by the game's seed.",
            "Your current scorecard and progress are saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Yatzy. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?",
             "Your scorecard and progress are saved on your device. The game has no account or cloud sync."),
            ("Can I play offline?",
             "Yes. The score-target and daily challenges work offline. Buying or restoring Remove Ads requires an internet connection."),
        ],
    ),
    dict(
        slug="puredominoes", name="Pure Dominoes",
        purpose="Pure Dominoes is a single-player domino game with Draw, Block and All Fives puzzles.",
        local=[
            "300 puzzles across Draw, Block and All Fives.",
            "30 daily puzzles that work offline.",
            "Domino tiles are 44 points high on the board and 72 points high in your hand.",
            "Your progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account. You can still choose to watch a rewarded video after a win when one is available."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Dominoes. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?",
             "Your puzzle progress is saved on your device. The game has no account or cloud sync."),
            ("Can I play offline?",
             "Yes. Puzzles and daily puzzles work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="pureeuchre", name="Pure Euchre",
        purpose="Pure Euchre is a four-seat, 24-card Euchre game where you and a computer partner play against two computer opponents.",
        local=[
            "Full hands of 24-card Euchre: order up or name trump, the dealer's discard, going alone, and a game to 10 points.",
            "A computer partner that does not waste trump on a trick you are already winning.",
            "300 practice drills and an offline daily deal whose commitment is shown before the hand and whose seed is revealed after it.",
            "An unfinished game and your progress are saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account. You can still choose to watch a rewarded video for a hint."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Euchre. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your unfinished game and progress are saved on your device. The game has no account or cloud sync."),
            ("Can I play offline?", "Yes. Games, practice drills and the daily deal work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="purefarkle", name="Pure Farkle",
        purpose="Pure Farkle is a six-dice Farkle game where you race a computer opponent to 10,000 points.",
        local=[
            "Six-dice Farkle scoring with Hot Dice, a 500-point entry threshold and a 1,000-point penalty for three Farkles in a row.",
            "A computer opponent that plays by the same rules.",
            "300 bank-or-roll practice drills and daily dice computed on your device from the date.",
            "Your progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account. You can still choose to watch a rewarded video for a hint."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Farkle. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your progress is saved on your device. The game has no account or cloud sync."),
            ("Can I play offline?", "Yes. Games, practice drills and the daily dice work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="purehearts", name="Pure Hearts",
        purpose="Pure Hearts is a four-player Hearts card game played against three computer players.",
        local=[
            "Standard Hearts: pass three cards, follow suit, hearts must be broken before they are led, and the game ends at 100 points.",
            "Shoot the Moon: a player who takes every heart and the queen of spades adds 26 to each other player.",
            "300 practice drills and an offline daily deal whose commitment is shown before the hand and whose seed is revealed after it.",
            "Your progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account. You can still choose to watch a rewarded video for a hint."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Hearts. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your progress is saved on your device. The game has no account or cloud sync."),
            ("Can I play offline?", "Yes. Games, practice drills and the daily deal work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="purekakuro", name="Pure Kakuro",
        purpose="Pure Kakuro is a number-crossword puzzle game where each run of cells must add up to its clue without repeating a digit.",
        local=[
            "300 Kakuro puzzles: 100 easy, 100 medium and 100 hard.",
            "A daily puzzle chosen on your device from the date.",
            "Undo, Check and three free hints per puzzle.",
            "Your puzzle progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account. You can still choose to watch a rewarded video for a hint."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Kakuro. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your puzzle progress is saved on your device. The game has no account or cloud sync."),
            ("Can I play offline?", "Yes. Puzzles and the daily puzzle work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="pureludo", name="Pure Ludo",
        purpose="Pure Ludo is a classic Ludo board game played against one or three computer opponents, with fair dice and Ludo puzzles.",
        local=[
            "Matches against one or three computer opponents, with four pieces per colour.",
            "Fair dice: the app shows a commitment before the first roll and reveals the seed after the game, so every roll can be checked.",
            "300 puzzles (race to finish, capture and avoid capture) and a daily puzzle chosen on your device from the date.",
            "Your progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account. You can still choose to watch a rewarded video for a hint."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Ludo. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your progress is saved on your device. The game has no account or cloud sync."),
            ("Can I play offline?", "Yes. Matches, puzzles and the daily puzzle work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="purecheckers", name="Pure Checkers",
        purpose="Pure Checkers is American checkers (English draughts), played as tactical puzzles, a daily board or a full game against the computer.",
        local=[
            "300 puzzles: 100 easy, 100 medium and 100 hard. Each is solved by playing the one best line from the position shown.",
            "Daily boards from January 1, 2027, chosen on your device from the date, with a commitment hash shown while you play and the seed revealed on the result screen.",
            "Forced Jump ON or OFF on the board before the first move, and on the 30 comparison puzzles that ship a best move for both rulesets.",
            "Undo, Restart and Hint on the board, and games against four free computer levels.",
            "The app saves which puzzles you have solved, any full-move hints you earned and whether the tracking prompt was already answered on your phone.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app's Shop. If you reinstall or switch phones, tap Restore purchases in the Shop while "
             "signed in with the same Apple Account. You can still choose to watch a rewarded video for a full-move hint."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Checkers. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?",
             "Your solved puzzles and earned hints are saved on your device. The game has no account or cloud sync."),
            ("Can I play offline?",
             "Yes. Puzzles, daily boards and games against the computer work offline. Ads and buying or restoring Remove Ads "
             "require an internet connection."),
            ("Why can I not change Forced Jump?",
             "The ruleset changes which moves are legal, so the toggle is only available before your first move. "
             "Puzzles that ship a single optimal line keep their own setting; the 30 comparison puzzles ship a best move for "
             "both settings, so there the toggle stays available."),
        ],
    ),
    dict(
        slug="purechesstactics", name="Pure Chess Tactics",
        purpose="Pure Chess Tactics is a chess puzzle app with forced-mate tactics, each with exactly one winning first move.",
        local=[
            "300 puzzles: 100 mate-in-1, 100 mate-in-2 and 100 mate-in-3.",
            "A daily puzzle chosen on your device from the date.",
            "Tap or drag to move, with undo, reset and three free hints per puzzle.",
            "Your puzzle progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account. You can still choose to watch a rewarded video for a hint."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Chess Tactics. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your puzzle progress is saved on your device. The app has no account or cloud sync."),
            ("Can I play offline?", "Yes. Puzzles and the daily puzzle work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="purefleetgrid", name="Pure Fleet Grid",
        purpose="Pure Fleet Grid is a logic puzzle game where you locate a hidden fleet of five ships on a 10x10 grid.",
        local=[
            "150 build puzzles: place the fleet from the row totals, column totals and a few clue squares.",
            "150 best-shot puzzles: pick the square most likely to hold a ship from a record of hits and misses.",
            "A daily puzzle chosen on your device from the date, with Undo, Check and free hints.",
            "Your puzzle progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account. You can still choose to watch a rewarded video for a hint."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Fleet Grid. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your puzzle progress is saved on your device. The game has no account or cloud sync."),
            ("Can I play offline?", "Yes. Puzzles and the daily puzzle work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="purereversi", name="Pure Reversi",
        purpose="Pure Reversi is an 8x8 disc-flipping board game played against the computer, with endgame drills.",
        local=[
            "Games against the computer at Easy, Medium or Hard, all free.",
            "300 offline endgame drills: find the one best move, or predict the final score under perfect play.",
            "A daily puzzle chosen on your device from the date.",
            "Your progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account. You can still choose to watch a rewarded video for a hint."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Reversi. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your progress is saved on your device. The game has no account or cloud sync."),
            ("Can I play offline?", "Yes. Games, drills and the daily puzzle work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="purespades", name="Pure Spades",
        purpose="Pure Spades is a partnership Spades card game where you and a computer partner play against two computer opponents.",
        local=[
            "Classic partnership Spades with Nil bids, bags and a 100-point penalty for every 10 bags, in a match to 300.",
            "A computer partner that never over-trumps a trick you are already winning and covers you when you bid Nil.",
            "300 practice drills and a fair daily deal whose commitment is shown first and whose seed is revealed after.",
            "Your progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account. You can still choose to watch a rewarded video for a hint."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Spades. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your progress is saved on your device. The game has no account or cloud sync."),
            ("Can I play offline?", "Yes. Matches, practice drills and the daily deal work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="pureginrummy", name="Pure Gin Rummy",
        purpose="Pure Gin Rummy is a two-player Gin Rummy card game played against a computer opponent, with discard drills.",
        local=[
            "Hands against a computer opponent at Easy, Medium or Hard, all free.",
            "300 offline discard drills that show how each choice changes your deadwood.",
            "Daily deals from January 1, 2027, with a commitment shown before the hand and the seed revealed when you finish.",
            "Your progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account. You can still choose to watch a rewarded video for a hint."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Gin Rummy. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your progress is saved on your device. The game has no account or cloud sync."),
            ("Can I play offline?", "Yes. Hands, drills and daily deals work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="purexiangqi", name="Pure Xiangqi",
        purpose="Pure Xiangqi is an offline Xiangqi (Chinese chess) checkmate puzzle app where every position has a single verified winning first move.",
        local=[
            "300 checkmate puzzles on a 10×9 board: 100 mate-in-1, 100 mate-in-2 and 100 mate-in-3.",
            "30 daily puzzles starting December 15, 2026 (UTC), chosen deterministically on your device from the date.",
            "Full Xiangqi rules: palace-bound generals and advisors, river-bound elephants, blocked horse legs, cannon screens, river-crossing soldiers and no facing generals.",
            "Your puzzle progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account. You can still choose to watch a rewarded video for a hint."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Xiangqi. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your puzzle progress is saved on your device. The app has no account or cloud sync."),
            ("Can I play offline?", "Yes. All 300 puzzles and the daily puzzles work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="puregotactics", name="Pure Go Tactics",
        purpose="Pure Go Tactics is an offline Go tsumego puzzle app on 7×7 to 9×9 boards where every position has one verified winning first move.",
        local=[
            "300 tsumego puzzles across three tiers: 100 easy (7×7, 1–2 moves), 100 medium (7×7–8×8, 3–4 moves) and 100 hard (9×9, 5–6 moves).",
            "Covers capture, atari, ladder, snapback and net tactics with liberties and simple ko rules.",
            "30 daily puzzles starting December 15, 2026 (UTC), chosen deterministically on your device from the date.",
            "Your puzzle progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account. You can still choose to watch a rewarded video for a hint."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Go Tactics. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your puzzle progress is saved on your device. The app has no account or cloud sync."),
            ("Can I play offline?", "Yes. All 300 puzzles and the daily puzzles work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="starbattlequeens", name="Star Battle Queens",
        purpose="Star Battle Queens is an offline logic grid puzzle where you place crowns by row, column and region with no two crowns touching.",
        local=[
            "300 logic-verified grids across five difficulty tiers (60 per tier), from 7×7 to 10×10, with 1-crown and 2-crown puzzles.",
            "Every grid has a unique solution solvable by pure logic: one or two crowns per row, column and colored region, never adjacent orthogonally or diagonally.",
            "Daily grids derived offline on your device from the date.",
            "Your puzzle progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=True,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account. You can still choose to watch a rewarded video for a hint."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Star Battle Queens. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your puzzle progress is saved on your device. The app has no account or cloud sync."),
            ("Can I play offline?", "Yes. All 300 grids and daily grids work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="purecribbage", name="Pure Cribbage",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose="Pure Cribbage is an offline two-player Cribbage card game and discard tactics trainer with verifiable fair deals.",
        local=[
            "Standard 52-card Cribbage deals with SHA-256 commit-reveal before play so the deck and cut card are locked in advance.",
            "300 verified discard puzzles across three tiers (100 Easy, 100 Medium and 100 Hard), evaluated across all 46 possible cut cards.",
            "30 offline daily puzzles starting December 18, 2026 (UTC), chosen deterministically on your device from the date.",
            "Your progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Cribbage. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your progress is saved on your device. The game has no account or cloud sync."),
            ("Can I play offline?", "Yes. All 300 discard puzzles, fair deals and daily puzzles work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="purecanasta", name="Pure Canasta",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose="Pure Canasta is an offline four-player partnership Canasta card game and tactical meld trainer with verifiable fair deals.",
        local=[
            "Standard 108-card deck (two 52-card decks plus four jokers) with SHA-256 commit-reveal fair deals before each hand.",
            "Classic partnership Canasta rules: team initial meld minimums (15, 50, 90 and 120), Red 3 bonuses, natural and mixed Canastas, and frozen discard piles.",
            "300 tactical meld puzzles (100 Easy, 100 Medium and 100 Hard) plus 30 offline daily puzzles starting December 18, 2026 (UTC).",
            "Your progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Canasta. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your progress is saved on your device. The game has no account or cloud sync."),
            ("Can I play offline?", "Yes. All 300 tactical puzzles, hands and daily puzzles work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="purefourinarow", name="Pure Four-in-a-Row",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose="Pure Four-in-a-Row is an offline gravity strategy puzzle where you drop discs into a 7×6 grid to line up four in a row.",
        local=[
            "300 verified forced-win puzzles across three tiers: 100 Easy (win in 2), 100 Medium (win in 3) and 100 Hard (win in 4).",
            "Classic 7-column, 6-row vertical gravity rules where every puzzle has one unique winning column.",
            "30 offline daily puzzles starting December 18, 2026 (UTC), chosen deterministically on your device from the date.",
            "Your puzzle progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Four-in-a-Row. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your puzzle progress is saved on your device. The app has no account or cloud sync."),
            ("Can I play offline?", "Yes. All 300 puzzles and daily puzzles work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="purepinochle", name="Pure Pinochle",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose="Pure Pinochle is an offline partnership Pinochle card game and meld tactics app played with a 48-card double deck.",
        local=[
            "Standard 48-card Pinochle deck (two copies of 9 through Ace in all four suits) with SHA-256 commit-reveal fair deals.",
            "Exact three-class meld scoring without double-counting cards in the same class, plus partner 3-card passing drills.",
            "300 verified puzzles (100 Easy, 100 Medium and 100 Hard) and 30 offline daily puzzles starting December 18, 2026 (UTC).",
            "Your progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Pinochle. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your progress is saved on your device. The game has no account or cloud sync."),
            ("Can I play offline?", "Yes. All 300 puzzles, deals and daily puzzles work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="purenumbersums", name="Pure Number Sums",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose="Pure Number Sums is an offline logic puzzle where you keep or erase digits on a grid so every row, column and colored region matches its target sum.",
        local=[
            "300 uniquely solvable boards across three tiers: 100 Easy (5×5 grids, 5 regions), 100 Medium (6×6 grids, 6 regions) and 100 Hard (7×7 grids, 7 regions).",
            "Every grid is verified to have exactly one valid solution solvable by logic without guessing.",
            "30 offline daily puzzles starting December 18, 2026 (UTC), chosen deterministically on your device from the date.",
            "Your puzzle progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Number Sums. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your puzzle progress is saved on your device. The app has no account or cloud sync."),
            ("Can I play offline?", "Yes. All 300 grids and daily puzzles work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="puredotsandboxes", name="Pure Dots & Boxes",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose="Pure Dots & Boxes is an offline strategy puzzle app focused on chain control and double-cross endgames in classic Dots & Boxes.",
        local=[
            "300 exact endgame puzzles across three tiers: 100 Easy (3×3 grids), 100 Medium (3×3 double-cross tactics) and 100 Hard (4×3 multi-chain endgames).",
            "Every puzzle is solved to the end of the game and verified to have one unique winning edge.",
            "30 offline daily puzzles starting December 18, 2026 (UTC), chosen deterministically on your device from the date.",
            "Your puzzle progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Dots & Boxes. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your puzzle progress is saved on your device. The app has no account or cloud sync."),
            ("Can I play offline?", "Yes. All 300 puzzles and daily puzzles work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="purespidersolitaire", name="Pure Spider Solitaire",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose="Pure Spider Solitaire is an offline two-deck Spider Solitaire card game where you build descending suited sequences from King to Ace.",
        local=[
            "300 winnable-verified deals split evenly across 1-suit (100), 2-suit (100) and 4-suit (100) modes, all free and offline.",
            "Classic 104-card rules with 10 tableau columns, 5 ten-card stock deals and automatic clearing of completed King-to-Ace suited runs.",
            "30 offline daily deals starting December 18, 2026 (UTC), chosen deterministically on your device from the date.",
            "Your game progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Spider Solitaire. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your game progress is saved on your device. The app has no account or cloud sync."),
            ("Can I play offline?", "Yes. All 300 winnable deals and daily deals work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="pureoneline", name="Pure One-Line Stroke",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose="Pure One-Line Stroke is an offline Eulerian path puzzle where you trace every edge of a connected graph in one continuous stroke without repeating an edge.",
        local=[
            "300 verified graph puzzles across three tiers: 100 Easy (5–7 nodes with standard edges), 100 Medium (7–9 nodes adding one-way edges) and 100 Hard (8–11 nodes with one-way and double-pass edges).",
            "Well-spaced node layouts verified for exact single-stroke completion.",
            "30 offline daily puzzles starting December 18, 2026 (UTC), chosen deterministically on your device from the date.",
            "Your puzzle progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure One-Line Stroke. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your puzzle progress is saved on your device. The app has no account or cloud sync."),
            ("Can I play offline?", "Yes. All 300 graph puzzles and daily puzzles work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="pureminicrossword", name="Pure Mini Crossword",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose="Pure Mini Crossword is an offline 5×5 daily crossword puzzle app with clean English clues and interlocking Across and Down words.",
        local=[
            "300 verified 5×5 crossword grids across three tiers: 100 Easy (4–6 black squares), 100 Medium (2–4 black squares) and 100 Hard (0–2 black squares with dense 5-letter crossings).",
            "Common 3-to-5-letter English words with standard crossword numbering and no repeated words inside a grid.",
            "30 offline daily puzzles starting December 18, 2026 (UTC), chosen deterministically on your device from the date.",
            "Your puzzle progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Mini Crossword. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your puzzle progress is saved on your device. The app has no account or cloud sync."),
            ("Can I play offline?", "Yes. All 300 mini crosswords and daily puzzles work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="purepipeloop", name="Pure Pipe Loop",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose="Pure Pipe Loop is an offline tile-rotation puzzle where you rotate pipe segments on a grid until every endpoint connects into a single leak-free circuit.",
        local=[
            "300 uniquely solvable boards across three tiers: 100 Easy (4×4 grids), 100 Medium (5×5 grids) and 100 Hard (6×6 grids).",
            "Every board is verified by an exact solver to have one unique connected solution with zero open ends.",
            "30 offline daily puzzles starting December 18, 2026 (UTC), chosen deterministically on your device from the date.",
            "Your puzzle progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Pipe Loop. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your puzzle progress is saved on your device. The app has no account or cloud sync."),
            ("Can I play offline?", "Yes. All 300 puzzles and daily puzzles work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="purecrossmath", name="Pure Crossmath",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose="Pure Crossmath is an offline arithmetic grid puzzle where you place number tiles into intersecting addition, subtraction, multiplication and division equations.",
        local=[
            "300 uniquely solvable boards across three tiers: 100 Easy (4 equations with + and −), 100 Medium (6 equations adding ×) and 100 Hard (8 equations with +, −, × and exact integer ÷).",
            "Every board is verified by an exact solver to have one valid tile placement with whole-number arithmetic.",
            "30 offline daily puzzles starting December 18, 2026 (UTC), chosen deterministically on your device from the date.",
            "Your puzzle progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Crossmath. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your puzzle progress is saved on your device. The app has no account or cloud sync."),
            ("Can I play offline?", "Yes. All 300 boards and daily puzzles work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="puremancala", name="Pure Mancala",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose="Pure Mancala is an offline Kalah 6-6 Mancala stone-sowing board game and exact endgame puzzle app on a 12-pit, 2-store board.",
        local=[
            "Classic 48-stone Kalah rules with extra turns on store landings and opposite-pit captures.",
            "300 verified endgame puzzles across three tiers (100 Easy, 100 Medium and 100 Hard), solved to the finish with one unique winning pit.",
            "30 offline daily puzzles starting December 18, 2026 (UTC), chosen deterministically on your device from the date.",
            "Your puzzle progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Mancala. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your puzzle progress is saved on your device. The app has no account or cloud sync."),
            ("Can I play offline?", "Yes. All 300 endgame puzzles and daily puzzles work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="purecodebreaker", name="Pure Codebreaker",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose="Pure Codebreaker is an offline color-code deduction puzzle where you identify a hidden sequence of pegs from exact-position and color-only feedback clues.",
        local=[
            "300 uniquely deducible puzzles across three tiers: 100 Easy (4 pegs, 6 colors, no repeats), 100 Medium (4 pegs, 6 colors, with repeats) and 100 Hard (5 pegs, 8 colors, with repeats).",
            "Every puzzle's feedback rows narrow the hidden sequence down to exactly one valid code.",
            "30 offline daily puzzles starting December 18, 2026 (UTC), chosen deterministically on your device from the date.",
            "Your puzzle progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Codebreaker. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your puzzle progress is saved on your device. The app has no account or cloud sync."),
            ("Can I play offline?", "Yes. All 300 puzzles and daily puzzles work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="purehexclear", name="Pure Hex Clear",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose="Pure Hex Clear is an offline directional hexagon tile-clearing puzzle where you tap unblocked tiles in order to clear the entire board.",
        local=[
            "300 deadlock-free hexagonal boards across three tiers: 100 Easy (12–17 tiles), 100 Medium (19–27 tiles) and 100 Hard (28–37 tiles with tight openings).",
            "Every board is verified to be cycle-free and completely clearable with clean, easy-to-tap hex cells.",
            "30 offline daily puzzles starting December 18, 2026 (UTC), chosen deterministically on your device from the date.",
            "Your puzzle progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Hex Clear. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your puzzle progress is saved on your device. The app has no account or cloud sync."),
            ("Can I play offline?", "Yes. All 300 hex boards and daily puzzles work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="pureshikaku", name="Pure Shikaku",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose="Pure Shikaku is an offline rectangle-partition logic puzzle where you divide a grid into non-overlapping rectangles matching each clue's area.",
        local=[
            "300 uniquely solvable boards across three tiers: 100 Easy (5×5 grids), 100 Medium (7×7 grids) and 100 Hard (9×9 grids).",
            "Every board is verified by an exact-cover solver to have one unique valid rectangle partition.",
            "30 offline daily puzzles starting December 18, 2026 (UTC), chosen deterministically on your device from the date.",
            "Your puzzle progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Shikaku. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your puzzle progress is saved on your device. The app has no account or cloud sync."),
            ("Can I play offline?", "Yes. All 300 boards and daily puzzles work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="purepolyominofit", name="Pure Polyomino Fit",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose="Pure Polyomino Fit is an offline shape-covering puzzle where you arrange a fixed set of polyomino pieces to fill a target board with no gaps or overlaps.",
        local=[
            "300 exact-cover puzzles across three tiers: 100 Easy (4–5 pieces, 14–20 cells), 100 Medium (6–7 pieces, 25–33 cells) and 100 Hard (8–9 pieces including pentominoes, 36–45 cells).",
            "Fixed-orientation pieces built for quick one-finger placement, with every puzzle verified to have one unique solution.",
            "30 offline daily puzzles starting December 18, 2026 (UTC), chosen deterministically on your device from the date.",
            "Your puzzle progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Polyomino Fit. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your puzzle progress is saved on your device. The app has no account or cloud sync."),
            ("Can I play offline?", "Yes. All 300 puzzles and daily puzzles work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="purecalcudoku", name="Pure Calcudoku",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose="Pure Calcudoku is an offline math-cage logic puzzle where you fill an N×N grid with digits 1 through N without row or column repeats while satisfying every arithmetic cage.",
        local=[
            "300 uniquely solvable boards across three tiers: 100 Easy (4×4 grids with + and −), 100 Medium (5×5 grids adding ×) and 100 Hard (6×6 grids using +, −, × and ÷).",
            "Every board is verified by an exact solver to have one unique solution.",
            "30 offline daily puzzles starting December 18, 2026 (UTC), chosen deterministically on your device from the date.",
            "Your puzzle progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Calcudoku. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your puzzle progress is saved on your device. The app has no account or cloud sync."),
            ("Can I play offline?", "Yes. All 300 puzzles and daily puzzles work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="purerollpath", name="Pure Roll Path",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose="Pure Roll Path is an offline 4×4 sliding-track puzzle where you slide track tiles into an open slot to connect a continuous rolling path from start to goal.",
        local=[
            "300 verified 4×4 sliding-track boards across three tiers: 100 Easy (3–5 optimal slides), 100 Medium (6–8 optimal slides) and 100 Hard (9–12 optimal slides).",
            "Every puzzle's par move count is proven shortest by exact breadth-first search.",
            "30 offline daily puzzles starting December 18, 2026 (UTC), chosen deterministically on your device from the date.",
            "Your puzzle progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Roll Path. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your puzzle progress is saved on your device. The app has no account or cloud sync."),
            ("Can I play offline?", "Yes. All 300 puzzles and daily puzzles work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="purefutoshiki", name="Pure Futoshiki",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose="Pure Futoshiki is an offline inequality grid puzzle where you fill an N×N board with digits 1 through N without row or column repeats while obeying every inequality sign.",
        local=[
            "300 uniquely solvable boards across three tiers: 100 Easy (4×4 grids), 100 Medium (5×5 grids) and 100 Hard (6×6 grids with multi-step inequality chains).",
            "Every board is verified by an exact solver to have one unique solution with clean, minimal clues.",
            "30 offline daily puzzles starting December 18, 2026 (UTC), chosen deterministically on your device from the date.",
            "Your puzzle progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Futoshiki. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your puzzle progress is saved on your device. The app has no account or cloud sync."),
            ("Can I play offline?", "Yes. All 300 boards and daily puzzles work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="purewordtiles", name="Pure Word Tiles",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose="Pure Word Tiles is an offline letter-tile crossword board puzzle where you play scored letter tiles from a 7-tile rack onto a 15×15 bonus grid.",
        local=[
            "Classic 15×15 tile board with double-letter, triple-letter, double-word and triple-word bonus squares plus a +50 bonus for using all seven tiles.",
            "300 verified best-play puzzles (100 Easy, 100 Medium and 100 Hard) using a clean offline English word list where every board has one unique top-scoring move.",
            "30 offline daily puzzles starting December 18, 2026 (UTC), chosen deterministically on your device from the date.",
            "Your puzzle progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Word Tiles. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your puzzle progress is saved on your device. The app has no account or cloud sync."),
            ("Can I play offline?", "Yes. All 300 puzzles, the English dictionary and daily puzzles work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="purewordladder", name="Pure Word Ladder",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose="Pure Word Ladder is an offline word-morph puzzle where you turn a starting English word into a target word by changing one letter per step in the fewest possible moves.",
        local=[
            "300 verified shortest-path word ladders across three tiers: 100 Easy (3-letter words, 3–4 steps), 100 Medium (4-letter words, 4–5 steps) and 100 Hard (5-letter words, 5–7 steps).",
            "Built on a clean offline dictionary of common English words with mathematically proven shortest step counts.",
            "30 offline daily puzzles starting December 18, 2026 (UTC), chosen deterministically on your device from the date.",
            "Your puzzle progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Word Ladder. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your puzzle progress is saved on your device. The app has no account or cloud sync."),
            ("Can I play offline?", "Yes. All 300 word ladders and daily puzzles work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="puretentsandtrees", name="Pure Tents & Trees",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose="Pure Tents & Trees is an offline logic grid puzzle where you place one tent beside each tree to match row and column counts while keeping tents separated on all eight sides.",
        local=[
            "300 uniquely solvable boards across three tiers: 100 Easy (6×6 grids), 100 Medium (8×8 grids) and 100 Hard (10×10 grids).",
            "Every grid is verified for exact one-to-one tree-to-tent pairing and no adjacent tents, orthogonally or diagonally.",
            "30 offline daily puzzles starting December 18, 2026 (UTC), chosen deterministically on your device from the date.",
            "Your puzzle progress is saved on your device.",
        ],
        free="The game is free with ads. A one-time Remove Ads purchase ($3.99 in the US) stops banners and interstitials.",
        prices=dict(removeads="$3.99"),
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the app. If you reinstall or switch phones, tap Restore Purchases in the app while "
             "signed in with the same Apple Account."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Pure Tents & Trees. "
             "In the EEA and UK, Google's consent form lets you decline personalized ads. "
             "You can still see ads without personalization."),
            ("Where is my progress saved?", "Your puzzle progress is saved on your device. The app has no account or cloud sync."),
            ("Can I play offline?", "Yes. All 300 grids and daily puzzles work offline. Ads and buying or restoring Remove Ads require an internet connection."),
        ],
    ),
    dict(
        slug="onehandkeys", name="OneHand Keys",
        updated="18 December 2026",
        purpose=(
            "OneHand Keys is a 100% offline one-handed iOS keyboard for Vietnamese Telex and clean English typing, "
            "with no Full Access required and no keystroke collection."
        ),
        local=[
            "Responsive one-handed layout that docks to the left or right edge on portrait iPhones with a side rail "
            "for one-tap side switching or full-width expansion, and half-screen docking on wide displays.",
            "Built-in Vietnamese Telex diacritics engine in VI mode and unmodified English typing in EN mode.",
            "Shift, Caps Lock, a 123 numbers and symbols pad, and a globe key for switching keyboards.",
            "Companion app with a setup guide, live layout preview, and an offline typing scratchpad.",
            "Runs entirely on your device with RequestsOpenAccess set to false — the keyboard extension has no "
            "network access and never logs, stores, shares, or uploads anything you type.",
        ],
        upfront_price="$2.99",
        purchases=False,
        subs=False,
        export=False,
        analytics=False, crash=False, ads=False, tracking=False,
        lines=[
            "<p><strong>No Full Access (<code>RequestsOpenAccess = false</code>).</strong> OneHand Keys does not "
            "request or use Full Access in iOS Settings. iOS isolates keyboard extensions without Full Access so "
            "the keyboard cannot access the network, cannot send data outside its sandbox, and cannot transmit "
            "keystrokes anywhere. Nothing you type is ever logged, recorded, shared, or uploaded.</p>",
            "<p><strong>100% offline, zero tracking, zero ads.</strong> OneHand Keys has no backend server, no "
            "analytics SDK, no crash reporting SDK, no advertising SDK, and no in-app purchases.</p>",
        ],
        disclaimer=None,
        faq=[
            ("How do I enable OneHand Keys?",
             "Open iOS Settings → General → Keyboard → Keyboards → Add New Keyboard… and choose OneHand Keys. "
             "You do not need to enable Allow Full Access — the keyboard works completely offline without it. "
             "Tap the globe key in any app to switch to OneHand Keys."),
            ("Does OneHand Keys require Full Access or collect what I type?",
             "No. RequestsOpenAccess is false in the keyboard extension, so iOS never grants it network access. "
             "OneHand Keys cannot and does not log, store, or transmit your keystrokes."),
            ("How do I switch between Vietnamese Telex and English?",
             "Tap the VI / EN key on the bottom row of the keyboard. VI mode applies Vietnamese Telex diacritics; "
             "EN mode types plain English without Telex changes."),
            ("How do I switch between left-handed, right-handed, and full width?",
             "Tap the side-rail arrows on the keyboard to dock it to the left or right edge, or expand to full width."),
            ("Are there any recurring fees or in-app purchases?",
             "No. OneHand Keys is a single one-time upfront App Store purchase ($2.99 US). There are no in-app "
             "purchases, no ads, and no recurring charges."),
            ("Can I redownload OneHand Keys on another iPhone?",
             "Yes. Sign in to the App Store with the same Apple Account you used to buy it and download it again "
             "at no extra charge."),
        ],
    ),
    dict(
        slug="ragdollsmashlab", name="Ragdoll Smash Lab",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose=(
            "Ragdoll Smash Lab is an offline 3D stickman physics sandbox where you launch, grab, and fling ragdoll "
            "stickmen through interactive lab props and 300 physics missions."
        ),
        local=[
            "3D ragdoll stickman physics with tap-to-launch impulses, grab-and-fling controls, and destructible crates.",
            "6 free physics toys included in sandbox mode plus 300 structured physics goals that work offline.",
            "Your mission progress, unlocked workshop presets, and settings are saved on your device.",
            "No game account, no sign-in, and no cloud sync.",
        ],
        free=(
            "The game is free with ads. Optional one-time non-consumable purchases include Remove Ads ($3.99), "
            "Toy Workshop ($4.99), and Starter Pack ($2.99). Every purchase is charged once and never renews."
        ),
        prices=dict(removeads="$3.99"),
        non_consumables=[
            ("Remove Ads", "One-time non-consumable purchase. Permanently stops banner and interstitial ads.", "$3.99"),
            ("Toy Workshop", "One-time non-consumable purchase. Permanently unlocks the full Toy Workshop lab set.", "$4.99"),
            ("Starter Pack", "One-time non-consumable purchase. Permanent starter bundle for your lab.", "$2.99"),
        ],
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the shop. If you reinstall or switch phones, tap Restore Purchases in the shop while "
             "signed in with the same Apple Account."),
            ("Are any purchases recurring?",
             "No. Remove Ads, Toy Workshop, and Starter Pack are all one-time non-consumable purchases. Nothing renews."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Ragdoll Smash Lab. "
             "In the EEA and UK, Google's consent form lets you decline personalised ads while still seeing non-personalised ads."),
            ("Where is my progress saved?",
             "On this device only. There is no game account or cloud sync, so deleting the app deletes local progress."),
            ("Can I play offline?",
             "Yes. Sandbox mode and all 300 physics missions work offline. Ads and buying or restoring purchases require an internet connection."),
        ],
    ),
    dict(
        slug="knockoutslap3d", name="Knockout Slap & Counter 3D",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose=(
            "Knockout Slap & Counter 3D is an offline 3D stickman timing game where you read the power meter, slip "
            "incoming strikes, counter back, and launch ragdoll rivals across the arena."
        ),
        local=[
            "Timing-based slap meter, slip-and-counter defense windows, and slow-motion 3D ragdoll knockouts.",
            "In-game 3D stickman customizer for headbands, gear, and styles.",
            "All stages and skill progression run locally on your device with no pay-to-win walls.",
            "Your match progress, customizations, and settings are saved on your phone with no account.",
        ],
        free=(
            "The game is free with ads. Optional one-time non-consumable purchases include Remove Ads ($3.99), "
            "3D Customizer Pack ($4.99), and Starter Pack ($2.99). Every purchase is charged once and never renews."
        ),
        prices=dict(removeads="$3.99"),
        non_consumables=[
            ("Remove Ads", "One-time non-consumable purchase. Permanently stops banner and interstitial ads.", "$3.99"),
            ("3D Customizer Pack", "One-time non-consumable purchase. Permanently unlocks the full 3D customizer collection.", "$4.99"),
            ("Starter Pack", "One-time non-consumable purchase. Permanent starter bundle for your fighter.", "$2.99"),
        ],
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the shop. If you reinstall or switch phones, tap Restore Purchases in the shop while "
             "signed in with the same Apple Account."),
            ("Are any purchases recurring?",
             "No. Remove Ads, 3D Customizer Pack, and Starter Pack are all one-time non-consumable purchases. Nothing renews."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Knockout Slap & Counter 3D. "
             "In the EEA and UK, Google's consent form lets you decline personalised ads while still seeing non-personalised ads."),
            ("Where is my progress saved?",
             "On this device only. There is no game account or cloud sync, so deleting the app deletes local progress."),
            ("Can I play offline?",
             "Yes. Matches and customization work offline. Ads and buying or restoring purchases require an internet connection."),
        ],
    ),
    dict(
        slug="rooftopbrawl3d", name="Rooftop Brawl 3D",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose=(
            "Rooftop Brawl 3D is an offline 3D stickman arena brawler where you punch, grab, and ring-out physics "
            "rivals across rooftops, barges, and spring towers."
        ),
        local=[
            "3D stickman ragdoll combat with punches, grabs, slow-motion knockouts, and domino ring-out combos.",
            "6 physics arenas and 300 offline stages with zero network locks.",
            "Your stage progress, unlocked fighters, and settings are saved locally on your device.",
            "No game account, no sign-in, and no cloud sync.",
        ],
        free=(
            "The game is free with ads. Optional one-time non-consumable purchases include Remove Ads ($3.99), "
            "Fighter Roster Pack ($4.99), and Starter Pack ($2.99). Every purchase is charged once and never renews."
        ),
        prices=dict(removeads="$3.99"),
        non_consumables=[
            ("Remove Ads", "One-time non-consumable purchase. Permanently stops banner and interstitial ads.", "$3.99"),
            ("Fighter Roster Pack", "One-time non-consumable purchase. Permanently unlocks the full Fighter Roster Pack.", "$4.99"),
            ("Starter Pack", "One-time non-consumable purchase. Permanent starter bundle for your brawler.", "$2.99"),
        ],
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the shop. If you reinstall or switch phones, tap Restore Purchases in the shop while "
             "signed in with the same Apple Account."),
            ("Are any purchases recurring?",
             "No. Remove Ads, Fighter Roster Pack, and Starter Pack are all one-time non-consumable purchases. Nothing renews."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Rooftop Brawl 3D. "
             "In the EEA and UK, Google's consent form lets you decline personalised ads while still seeing non-personalised ads."),
            ("Where is my progress saved?",
             "On this device only. There is no game account or cloud sync, so deleting the app deletes local progress."),
            ("Can I play offline?",
             "Yes. All 6 arenas and 300 stages work offline. Ads and buying or restoring purchases require an internet connection."),
        ],
    ),
    dict(
        slug="stickmancrash3d", name="Stickman Catapult Crash 3D",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose=(
            "Stickman Catapult Crash 3D is an offline 3D stickman stunt physics game where you pull, launch, and "
            "smash through 3D towers, vehicles, and spring traps with chain-reaction ragdoll physics."
        ),
        local=[
            "Pull-and-launch stunt mechanics with slow-motion peak impacts and chain-reaction 3D tower collapses.",
            "300 stunt courses plus 8 stunt vehicles and spring traps running locally on your device.",
            "Instant retry between runs with progress and garage unlocks saved on your phone.",
            "No game account, no sign-in, and no cloud sync.",
        ],
        free=(
            "The game is free with ads. Optional one-time non-consumable purchases include Remove Ads ($3.99), "
            "Stunt Garage ($4.99), and Starter Pack ($2.99). Every purchase is charged once and never renews."
        ),
        prices=dict(removeads="$3.99"),
        non_consumables=[
            ("Remove Ads", "One-time non-consumable purchase. Permanently stops banner and interstitial ads.", "$3.99"),
            ("Stunt Garage", "One-time non-consumable purchase. Permanently unlocks the full Stunt Garage vehicle set.", "$4.99"),
            ("Starter Pack", "One-time non-consumable purchase. Permanent starter bundle for your stunt runs.", "$2.99"),
        ],
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the shop. If you reinstall or switch phones, tap Restore Purchases in the shop while "
             "signed in with the same Apple Account."),
            ("Are any purchases recurring?",
             "No. Remove Ads, Stunt Garage, and Starter Pack are all one-time non-consumable purchases. Nothing renews."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Stickman Catapult Crash 3D. "
             "In the EEA and UK, Google's consent form lets you decline personalised ads while still seeing non-personalised ads."),
            ("Where is my progress saved?",
             "On this device only. There is no game account or cloud sync, so deleting the app deletes local progress."),
            ("Can I play offline?",
             "Yes. All 300 courses and stunt vehicles work offline. Ads and buying or restoring purchases require an internet connection."),
        ],
    ),
    dict(
        slug="stickmanweaponduel3d", name="Stickman Blade & Hammer 3D",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose=(
            "Stickman Blade & Hammer 3D is an offline 3D stickman weapon-duel game where you swing, clash, trigger "
            "active weapon skills, and disarm rivals across 300 physics arenas."
        ),
        local=[
            "Physics-driven 3D blade and hammer clashes with one-tap active weapon skills and slow-motion ragdoll knockouts.",
            "12 balanced 3D physics weapons earnable through gameplay and 300 offline duel arenas.",
            "Your arena progress, earned coins, unlocked weapons, and settings are saved on your device.",
            "No game account, no sign-in, and no cloud sync.",
        ],
        free=(
            "The game is free with ads. Optional one-time non-consumable purchases include Remove Ads ($3.99), "
            "Master Arsenal ($4.99), and Starter Pack ($2.99). Every purchase is charged once and never renews."
        ),
        prices=dict(removeads="$3.99"),
        non_consumables=[
            ("Remove Ads", "One-time non-consumable purchase. Permanently stops banner and interstitial ads.", "$3.99"),
            ("Master Arsenal", "One-time non-consumable purchase. Permanently unlocks the full Master Arsenal weapon set.", "$4.99"),
            ("Starter Pack", "One-time non-consumable purchase. Permanent starter bundle for your duelist.", "$2.99"),
        ],
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the shop. If you reinstall or switch phones, tap Restore Purchases in the shop while "
             "signed in with the same Apple Account."),
            ("Are any purchases recurring?",
             "No. Remove Ads, Master Arsenal, and Starter Pack are all one-time non-consumable purchases. Nothing renews."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Stickman Blade & Hammer 3D. "
             "In the EEA and UK, Google's consent form lets you decline personalised ads while still seeing non-personalised ads."),
            ("Where is my progress saved?",
             "On this device only. There is no game account or cloud sync, so deleting the app deletes local progress."),
            ("Can I play offline?",
             "Yes. All 300 arenas and weapon duels work offline. Ads and buying or restoring purchases require an internet connection."),
        ],
    ),
    dict(
        slug="stickmankungfu3d", name="Stickman Kung-Fu Parry 3D",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose=(
            "Stickman Kung-Fu Parry 3D is an offline 3D stickman martial-arts reflex game where you tap left and right "
            "to chain combos, land slow-motion parries, and kick projectiles back across 6 dojos."
        ),
        local=[
            "Two-side left-and-right martial-arts controls with slow-motion parries, spinning kicks, and projectile reflections.",
            "6 3D dojos and 300 fair combat waves designed around pure reflex timing.",
            "Your dojo progress, combo records, and settings are saved on your device.",
            "No game account, no sign-in, and no cloud sync.",
        ],
        free=(
            "The game is free with ads. Optional one-time non-consumable purchases include Remove Ads ($3.99), "
            "Grandmaster Dojo ($4.99), and Starter Pack ($2.99). Every purchase is charged once and never renews."
        ),
        prices=dict(removeads="$3.99"),
        non_consumables=[
            ("Remove Ads", "One-time non-consumable purchase. Permanently stops banner and interstitial ads.", "$3.99"),
            ("Grandmaster Dojo", "One-time non-consumable purchase. Permanently unlocks the full Grandmaster Dojo pack.", "$4.99"),
            ("Starter Pack", "One-time non-consumable purchase. Permanent starter bundle for your martial artist.", "$2.99"),
        ],
        subs=False,
        analytics=False, crash=False, ads=True, tracking=True, rewarded=False,
        disclaimer=None,
        export=False,
        faq=[
            ("How do I remove the ads?",
             "Buy Remove Ads in the shop. If you reinstall or switch phones, tap Restore Purchases in the shop while "
             "signed in with the same Apple Account."),
            ("Are any purchases recurring?",
             "No. Remove Ads, Grandmaster Dojo, and Starter Pack are all one-time non-consumable purchases. Nothing renews."),
            ("Can I turn off ad tracking?",
             "Yes. Open iOS Settings → Privacy & Security → Tracking and turn off tracking for Stickman Kung-Fu Parry 3D. "
             "In the EEA and UK, Google's consent form lets you decline personalised ads while still seeing non-personalised ads."),
            ("Where is my progress saved?",
             "On this device only. There is no game account or cloud sync, so deleting the app deletes local progress."),
            ("Can I play offline?",
             "Yes. All 6 dojos and 300 combat waves work offline. Ads and buying or restoring purchases require an internet connection."),
        ],
    ),
    dict(
        slug="cozyseats", name="Cozy Seats: Tiny Travelers",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose=(
            "Cozy Seats: Tiny Travelers is an offline 2D spatial seating logic puzzle where you place tiny travelers "
            "into seats so every guest's comfort and neighbor rules are satisfied."
        ),
        local=[
            "150 handcrafted seating puzzles across themed chapters, starting with a free 20-level Chapter 1.",
            "Drag and place travelers into trains, cafes, and lounges so every rule—quiet spots, window seats, and "
            "preferred companions—fits together with zero guesswork.",
            "Unlimited undo, restart, and built-in hints run entirely on your device with no timer and no ads.",
            "Your chapter progress, cleared levels, and settings stay on your device with no account and no cloud sync.",
        ],
        free=(
            "Chapter 1 (20 levels) is free to play with no ads. A single one-time non-consumable purchase, Full Unlock "
            "($3.99 in the US), permanently unlocks all remaining chapters and all 150 levels. Nothing renews."
        ),
        prices=dict(unlock="$3.99"),
        non_consumables=[
            ("Full Unlock", "One-time non-consumable purchase. Permanently unlocks all chapters and all 150 levels.", "$3.99"),
        ],
        subs=False,
        analytics=False, crash=False, ads=False, tracking=False,
        disclaimer=None,
        export=False,
        faq=[
            ("What is free and what does Full Unlock include?",
             "Chapter 1 (the first 20 levels) is completely free with no ads. Full Unlock ($3.99 in the US) is a "
             "single one-time purchase that permanently unlocks all remaining chapters and all 150 levels."),
            ("Are there any ads, tracking, or recurring charges?",
             "No. Cozy Seats: Tiny Travelers has zero ads, zero third-party ad or analytics SDKs, and zero recurring "
             "charges. Full Unlock is paid once and never renews."),
            ("How do I restore Full Unlock on a new phone?",
             "Open the unlock screen and tap Restore Purchases while signed in with the same Apple Account that made "
             "the purchase."),
            ("Where is my progress saved?",
             "On this device only. There is no account and no cloud sync, so deleting the app removes local progress."),
            ("Can I play offline?",
             "Yes. Every level, undo step, and hint works offline. An internet connection is only needed when buying "
             "or restoring Full Unlock through the App Store."),
        ],
    ),
    dict(
        slug="driftwoodisle", name="Driftwood Isle: Log Bridges",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose=(
            "Driftwood Isle: Log Bridges is an offline 2D island logic puzzle where you push and roll driftwood logs "
            "across sandy shores to build sturdy bridges between quiet islands."
        ),
        local=[
            "150 handcrafted island-crossing puzzles across themed chapters, starting with a free 20-level Chapter 1.",
            "Push, roll, and align driftwood logs over shallow water and reefs to chart a path to the next cove.",
            "Unlimited undo, quick reset, and calm step-by-step hints run locally on your device with no timer and no ads.",
            "Your chapter progress, cleared islands, and preferences stay on your device with no account and no cloud sync.",
        ],
        free=(
            "Chapter 1 (20 levels) is free to play with no ads. A single one-time non-consumable purchase, Full Unlock "
            "($3.99 in the US), permanently unlocks all remaining chapters and all 150 levels. Nothing renews."
        ),
        prices=dict(unlock="$3.99"),
        non_consumables=[
            ("Full Unlock", "One-time non-consumable purchase. Permanently unlocks all chapters and all 150 levels.", "$3.99"),
        ],
        subs=False,
        analytics=False, crash=False, ads=False, tracking=False,
        disclaimer=None,
        export=False,
        faq=[
            ("What is free and what does Full Unlock include?",
             "Chapter 1 (the first 20 levels) is completely free with no ads. Full Unlock ($3.99 in the US) is a "
             "single one-time purchase that permanently unlocks all remaining chapters and all 150 levels."),
            ("Are there any ads, tracking, or recurring charges?",
             "No. Driftwood Isle: Log Bridges has zero ads, zero third-party ad or analytics SDKs, and zero recurring "
             "charges. Full Unlock is paid once and never renews."),
            ("How do I restore Full Unlock on a new phone?",
             "Open the unlock screen and tap Restore Purchases while signed in with the same Apple Account that made "
             "the purchase."),
            ("Where is my progress saved?",
             "On this device only. There is no account and no cloud sync, so deleting the app removes local progress."),
            ("Can I play offline?",
             "Yes. Every island puzzle, undo step, and hint works offline. An internet connection is only needed when "
             "buying or restoring Full Unlock through the App Store."),
        ],
    ),
    dict(
        slug="fliprule", name="FlipRule: Light & Shadow Tiles",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose=(
            "FlipRule: Light & Shadow Tiles is an offline 2D tile-flipping logic puzzle where you toggle light and "
            "shadow tiles using clean local rules to bring every board into harmony."
        ),
        local=[
            "150 handcrafted light-and-shadow tile puzzles across themed chapters, starting with a free 20-level Chapter 1.",
            "Tap tiles to flip light and shadow states under clear pattern rules with deterministic solutions.",
            "Unlimited undo, instant restart, and built-in hints run locally on your device with no timer and no ads.",
            "Your chapter progress, cleared boards, and settings stay on your device with no account and no cloud sync.",
        ],
        free=(
            "Chapter 1 (20 levels) is free to play with no ads. A single one-time non-consumable purchase, Full Unlock "
            "($3.99 in the US), permanently unlocks all remaining chapters and all 150 levels. Nothing renews."
        ),
        prices=dict(unlock="$3.99"),
        non_consumables=[
            ("Full Unlock", "One-time non-consumable purchase. Permanently unlocks all chapters and all 150 levels.", "$3.99"),
        ],
        subs=False,
        analytics=False, crash=False, ads=False, tracking=False,
        disclaimer=None,
        export=False,
        faq=[
            ("What is free and what does Full Unlock include?",
             "Chapter 1 (the first 20 levels) is completely free with no ads. Full Unlock ($3.99 in the US) is a "
             "single one-time purchase that permanently unlocks all remaining chapters and all 150 levels."),
            ("Are there any ads, tracking, or recurring charges?",
             "No. FlipRule: Light & Shadow Tiles has zero ads, zero third-party ad or analytics SDKs, and zero recurring "
             "charges. Full Unlock is paid once and never renews."),
            ("How do I restore Full Unlock on a new phone?",
             "Open the unlock screen and tap Restore Purchases while signed in with the same Apple Account that made "
             "the purchase."),
            ("Where is my progress saved?",
             "On this device only. There is no account and no cloud sync, so deleting the app removes local progress."),
            ("Can I play offline?",
             "Yes. Every tile board, undo step, and hint works offline. An internet connection is only needed when "
             "buying or restoring Full Unlock through the App Store."),
        ],
    ),
    dict(
        slug="teahouseclues", name="Teahouse Clues: Cozy Rooms",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose=(
            "Teahouse Clues: Cozy Rooms is an offline 2D cozy room puzzle where you explore sunlit hand-drawn rooms, "
            "inspect mechanical curios, and unlock warm wooden doors through fair logic."
        ),
        local=[
            "150 handcrafted sunlit cozy rooms across six themed chapters, starting with a free 20-room Chapter 1.",
            "Inspect teapots, brass keys, dials, scales, sliding bolts, and postcard grids to solve each room with "
            "clear visual clues and zero guesswork.",
            "Unlimited undo, instant room reset, and gentle step-by-step hints run locally on your device with no timer "
            "and completely ad-free play.",
            "Your chapter progress, unlocked rooms, and settings stay on your device with no account and no cloud sync.",
        ],
        free=(
            "Chapter 1 (20 sunlit cozy rooms) is free to play and completely ad-free. An optional one-time "
            "non-consumable purchase, Full Unlock ($3.99 in the US), permanently unlocks all remaining chapters and "
            "all 150 rooms. Nothing renews."
        ),
        prices=dict(unlock="$3.99"),
        non_consumables=[
            ("Full Unlock", "One-time non-consumable purchase. Permanently unlocks all chapters and all 150 rooms.", "$3.99"),
        ],
        subs=False,
        analytics=False, crash=False, ads=False, tracking=False,
        disclaimer=None,
        export=False,
        faq=[
            ("What is free and what does Full Unlock include?",
             "Chapter 1 (the first 20 sunlit cozy rooms) is completely free and ad-free. Full Unlock ($3.99 in the US) "
             "is an optional one-time purchase that permanently unlocks all remaining chapters and all 150 rooms."),
            ("Are there any third-party banners, analytics SDKs, or recurring charges?",
             "No. Teahouse Clues: Cozy Rooms is completely ad-free, includes zero third-party advertising or analytics "
             "SDKs, and has zero recurring charges. Full Unlock is paid once and never renews."),
            ("How do I restore Full Unlock on a new phone?",
             "Open the unlock screen and tap Restore Purchases while signed in with the same Apple Account that made "
             "the purchase."),
            ("Where is my progress saved?",
             "On this device only. There is no account and no cloud sync, so deleting the app removes local progress."),
            ("Can I play offline?",
             "Yes. Every room, undo step, and hint works offline. An internet connection is only needed when buying or "
             "restoring Full Unlock through the App Store."),
        ],
    ),
    dict(
        slug="mirrordusk", name="Mirror Dusk: Twin Paths",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose=(
            "Mirror Dusk: Twin Paths is an offline 2D dual-polarity mirror puzzle where you guide twin spirits in "
            "unison across woodblock boards using polarity prisms and anchor stones."
        ),
        local=[
            "150 handcrafted dual-polarity mirror puzzles across themed chapters, starting with a free 20-level Chapter 1.",
            "Swipe once to move both spirits under mirror, parallel, or rotated rules, flipping tile polarity through "
            "amber prisms to reach both dusk gates together.",
            "Unlimited undo, quick restart, and built-in hints run locally on your device with no timer and completely "
            "ad-free play.",
            "Your chapter progress, cleared levels, and settings stay on your device with no account and no cloud sync.",
        ],
        free=(
            "Chapter 1 (20 dual-polarity mirror puzzles) is free to play and completely ad-free. An optional one-time "
            "non-consumable purchase, Full Unlock ($3.99 in the US), permanently unlocks all remaining chapters and "
            "all 150 levels. Nothing renews."
        ),
        prices=dict(unlock="$3.99"),
        non_consumables=[
            ("Full Unlock", "One-time non-consumable purchase. Permanently unlocks all chapters and all 150 levels.", "$3.99"),
        ],
        subs=False,
        analytics=False, crash=False, ads=False, tracking=False,
        disclaimer=None,
        export=False,
        faq=[
            ("What is free and what does Full Unlock include?",
             "Chapter 1 (the first 20 dual-polarity mirror puzzles) is completely free and ad-free. Full Unlock ($3.99 "
             "in the US) is an optional one-time purchase that permanently unlocks all remaining chapters and all 150 levels."),
            ("Are there any third-party banners, analytics SDKs, or recurring charges?",
             "No. Mirror Dusk: Twin Paths is completely ad-free, includes zero third-party advertising or analytics "
             "SDKs, and has zero recurring charges. Full Unlock is paid once and never renews."),
            ("How do I restore Full Unlock on a new phone?",
             "Open the unlock screen and tap Restore Purchases while signed in with the same Apple Account that made "
             "the purchase."),
            ("Where is my progress saved?",
             "On this device only. There is no account and no cloud sync, so deleting the app removes local progress."),
            ("Can I play offline?",
             "Yes. Every mirror puzzle, undo step, and hint works offline. An internet connection is only needed when "
             "buying or restoring Full Unlock through the App Store."),
        ],
    ),
    dict(
        slug="sunnystickers", name="Sunny Stickers: Pop & Play",
        kids=True,
        purpose="Sunny Stickers: Pop & Play is an offline Made for Kids (4+) 2D interactive sticker storybook where little hands place illustrated stickers into cozy scenes, discover playful Pair Reactions, and build a local My Sticker Album.",
        local=[
            "60 handcrafted cozy Story Scenes across sunny farms, ocean coves, bakeries, forest camps, picnic parks, and backyards, starting with 12 Free Starter Story Scenes.",
            "120 illustrated 2D stickers with tactile bounce, gentle sparkle feedback, and silly Pair Reactions when friendly characters meet.",
            "A local My Sticker Album stored strictly on your device — completely offline with no account, no cloud sync, and no external links accessible to children.",
            "Built for Apple Guideline 1.3 Kids & Family (4+): zero ads, zero AdMob, zero third-party analytics or tracking SDKs, and an adult Parental Gate protecting purchases and parent links.",
        ],
        free=(
            "12 Free Starter Story Scenes are completely free to play with zero ads and zero tracking. An optional "
            "one-time non-consumable purchase, Full Album Unlock ($3.99 in the US), is protected behind an adult "
            "Parental Gate and permanently unlocks all 60 Story Scenes and all 120 stickers. Nothing renews."
        ),
        prices=dict(unlock="$3.99"),
        non_consumables=[
            ("Full Album Unlock", "One-time non-consumable purchase behind an adult Parental Gate. Permanently unlocks all 60 Story Scenes and all 120 stickers.", "$3.99"),
        ],
        refund_unit="scenes",
        subs=False,
        analytics=False, crash=False, ads=False, tracking=False,
        disclaimer=None,
        export=False,
        faq=[
            ("What is free and what does Full Album Unlock include?",
             "12 Free Starter Story Scenes are completely free and ad-free. Full Album Unlock ($3.99 in the US) is an "
             "optional one-time purchase behind an adult Parental Gate that permanently unlocks all 60 Story Scenes "
             "and all 120 stickers."),
            ("Is this app safe for young children (Apple Guideline 1.3)?",
             "Yes. Sunny Stickers: Pop & Play is designed for Kids & Family (ages 4+) with zero data collected, zero "
             "ads, zero AdMob, zero third-party analytics or tracking SDKs, and no social or external links outside the "
             "adult Parental Gate."),
            ("How does the Parental Gate work?",
             "Before opening the Parent Sheet for Full Album Unlock, Restore Purchases, or external legal/support "
             "links, an adult must solve a simple on-screen verification prompt so children cannot accidentally buy "
             "anything or leave the app."),
            ("How do I restore Full Album Unlock on a new device?",
             "Pass the Parental Gate to open the Parent Sheet and tap Restore Purchases while signed in with the same "
             "Apple Account that made the purchase."),
            ("Where is My Sticker Album saved, and does it work offline?",
             "Everything — all Story Scenes, stickers, Pair Reactions, and your My Sticker Album — runs 100% offline "
             "and is saved locally on your device only. An internet connection is only needed when an adult buys or "
             "restores Full Album Unlock through the App Store."),
        ],
    ),
    dict(
        slug="picnicpals", name="Picnic Pals: Forest Guard",
        kids=True,
        purpose="Picnic Pals: Forest Guard is an offline Made for Kids (4+) 2D garden lane-strategy game where six friendly woodland animal pals protect picnic cakes across sunlit meadows with gentle Cozy or Normal play speeds.",
        local=[
            "80 colorful garden stages across sunlit meadows, starting with 20 Free Starter garden stages.",
            "Six cheerful woodland animal pals with Cozy speed (0.75x) and Normal speed (1.0x) toggles and non-violent, playful giggle retreats.",
            "All stage progress and preferences stay strictly offline on your device with no account, no cloud sync, and no external links accessible to children.",
            "Built for Apple Guideline 1.3 Kids & Family (4+): zero ads, zero AdMob, zero third-party analytics or tracking SDKs, and an adult Parental Gate protecting purchases and parent links.",
        ],
        free=(
            "20 Free Starter garden stages are completely free to play with zero ads and zero tracking. An optional "
            "one-time non-consumable purchase, Full Adventure Unlock ($3.99 in the US), is protected behind an adult "
            "Parental Gate and permanently unlocks all 80 garden stages. Nothing renews."
        ),
        prices=dict(unlock="$3.99"),
        non_consumables=[
            ("Full Adventure Unlock", "One-time non-consumable purchase behind an adult Parental Gate. Permanently unlocks all 80 garden stages.", "$3.99"),
        ],
        refund_unit="stages",
        subs=False,
        analytics=False, crash=False, ads=False, tracking=False,
        disclaimer=None,
        export=False,
        faq=[
            ("What is free and what does Full Adventure Unlock include?",
             "20 Free Starter garden stages are completely free and ad-free. Full Adventure Unlock ($3.99 in the US) "
             "is an optional one-time purchase behind an adult Parental Gate that permanently unlocks all 80 garden "
             "stages."),
            ("Is this app safe for young children (Apple Guideline 1.3)?",
             "Yes. Picnic Pals: Forest Guard is designed for Kids & Family (ages 4+) with zero data collected, zero "
             "ads, zero AdMob, zero third-party analytics or tracking SDKs, non-violent gameplay, and no external "
             "links outside the adult Parental Gate."),
            ("How does the Parental Gate work?",
             "Before opening the Parent Sheet for Full Adventure Unlock, Restore Purchases, or external legal/support "
             "links, an adult must solve a simple on-screen verification prompt so children cannot accidentally buy "
             "anything or leave the app."),
            ("How do I restore Full Adventure Unlock on a new device?",
             "Pass the Parental Gate to open the Parent Sheet and tap Restore Purchases while signed in with the same "
             "Apple Account that made the purchase."),
            ("Can my child play offline, and where is progress saved?",
             "Yes. All garden stages, Cozy/Normal speed modes, and progress saves run 100% offline and stay locally "
             "on your device only. An internet connection is only needed when an adult buys or restores Full "
             "Adventure Unlock through the App Store."),
        ],
    ),
    dict(
        slug="mochidrop", name="Mochi Drop: Cozy Bowl",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose=(
            "Mochi Drop: Cozy Bowl (Bundle ID: com.xcapeai.game.mochidrop) is a 100% offline 2D wagashi physics "
            "merge puzzle game where you drop handcrafted mochi treats into a carved hinoki wood bowl, trigger "
            "pentatonic merge chains, and play completely ad-free."
        ),
        local=[
            "100 handcrafted levels across 5 sunlit teahouse chapters, starting with a Free Starter Chapter 1 (20 Warm Tea Counter levels) completely free with zero ads.",
            "11 expressive illustrated wagashi treats, soft physics merging inside a carved hinoki bowl, Gentle Shake nudges, 30 deterministic Daily Bowls, and Endless Cozy Bowl mode.",
            "100% offline gameplay with zero ads, zero AdMob, zero App Tracking Transparency (ATT) prompts, zero analytics SDKs, zero tracking, and App Privacy declared as Data Not Collected.",
            "Your chapter progress, best scores, Daily Bowl clears, and audio or haptics settings stay locally on your device with no account and no cloud sync.",
        ],
        lines=[
            "<p><strong>Data Not Collected (100% offline).</strong> Mochi Drop: Cozy Bowl contains zero ads, zero "
            "AdMob or third-party advertising SDKs, zero App Tracking Transparency (ATT) requests, zero analytics "
            "or crash-reporting SDKs, and zero cross-app tracking. Gameplay runs entirely offline on your device.</p>",
        ],
        free=(
            "Free Starter: Chapter 1 (20 Warm Tea Counter levels) is free to play with zero ads. One optional "
            "one-time non-consumable In-App Purchase, Full Unlock — Full Cozy Bakery "
            "(<code>com.xcapeai.game.mochidrop.full</code>, $3.99 in the US), permanently unlocks Chapters 2–5 "
            "(80 additional levels), all 30 Daily Bowls, and Endless Cozy Bowl. Nothing renews and there are no "
            "recurring charges."
        ),
        prices=dict(unlock="$3.99"),
        non_consumables=[
            (
                "Full Unlock — Full Cozy Bakery (<code>com.xcapeai.game.mochidrop.full</code>)",
                "One-time non-consumable purchase. Permanently unlocks Chapters 2–5 (80 more levels), all 30 Daily Bowls, and Endless Cozy Bowl.",
                "$3.99",
            ),
        ],
        subs=False,
        analytics=False, crash=False, ads=False, tracking=False,
        disclaimer=None,
        export=False,
        faq=[
            ("What is free and what does Full Unlock include?",
             "Chapter 1 (the first 20 Warm Tea Counter levels) is completely free with zero ads. Full Unlock — Full "
             "Cozy Bakery (com.xcapeai.game.mochidrop.full, $3.99 in the US) is a single one-time non-consumable "
             "purchase that permanently unlocks Chapters 2–5 (80 more levels), all 30 Daily Bowls, and Endless Cozy Bowl."),
            ("Are there any ads, tracking, analytics, or recurring fees?",
             "No. Mochi Drop: Cozy Bowl is 100% offline with zero ads, zero AdMob, zero ATT tracking, zero analytics "
             "SDKs, Data Not Collected, and zero recurring fees. Full Unlock is paid once and never renews."),
            ("How do I restore Full Unlock on a new device?",
             "Open Settings or the Unlock sheet and tap Restore Purchases while signed in with the same Apple "
             "Account that made the purchase."),
            ("Where is my progress saved?",
             "Locally on this device only. There is no account and no cloud sync, so deleting the app removes local "
             "progress and best scores."),
            ("Can I play offline?",
             "Yes. Every chapter level, Daily Bowl, and Endless Cozy Bowl runs 100% offline. An internet connection "
             "is only needed when buying or restoring Full Unlock through the App Store."),
        ],
    ),
    dict(
        slug="brewpack", name="Brew Pack: Tray Sort",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose=(
            "Brew Pack: Tray Sort (Bundle ID: com.xcapeai.game.brewpack) is a 100% offline 2D cafe tray-sorting "
            "puzzle game where you arrange warm drinks and pastries into wooden carrier trays, complete order chains, "
            "and play completely ad-free."
        ),
        local=[
            "Handcrafted cafe tray-sorting puzzles across themed chapters, starting with a Free Starter Chapter 1 completely free with zero ads.",
            "Tactile wooden carrier trays, color-matched beverage orders, satisfying pack chains, and relaxed offline gameplay with no energy gates.",
            "100% offline gameplay with zero ads, zero AdMob, zero App Tracking Transparency (ATT) prompts, zero analytics SDKs, zero tracking, and App Privacy declared as Data Not Collected.",
            "Your chapter progress, best scores, cleared orders, and audio or haptics settings stay locally on your device with no account and no cloud sync.",
        ],
        lines=[
            "<p><strong>Data Not Collected (100% offline).</strong> Brew Pack: Tray Sort contains zero ads, zero "
            "AdMob or third-party advertising SDKs, zero App Tracking Transparency (ATT) requests, zero analytics "
            "or crash-reporting SDKs, and zero cross-app tracking. Gameplay runs entirely offline on your device.</p>",
        ],
        free=(
            "Free Starter: Chapter 1 is free to play with zero ads. One optional one-time non-consumable In-App "
            "Purchase, Full Unlock (<code>com.xcapeai.game.brewpack.full</code>, $3.99 in the US), permanently "
            "unlocks all remaining chapters and full game content. Nothing renews and there are no recurring charges."
        ),
        prices=dict(unlock="$3.99"),
        non_consumables=[
            (
                "Full Unlock (<code>com.xcapeai.game.brewpack.full</code>)",
                "One-time non-consumable purchase. Permanently unlocks all remaining chapters and full game content.",
                "$3.99",
            ),
        ],
        subs=False,
        analytics=False, crash=False, ads=False, tracking=False,
        disclaimer=None,
        export=False,
        faq=[
            ("What is free and what does Full Unlock include?",
             "Chapter 1 is completely free with zero ads. Full Unlock (com.xcapeai.game.brewpack.full, $3.99 in the "
             "US) is a single one-time non-consumable purchase that permanently unlocks all remaining chapters and "
             "full game content."),
            ("Are there any ads, tracking, analytics, or recurring fees?",
             "No. Brew Pack: Tray Sort is 100% offline with zero ads, zero AdMob, zero ATT tracking, zero analytics "
             "SDKs, Data Not Collected, and zero recurring fees. Full Unlock is paid once and never renews."),
            ("How do I restore Full Unlock on a new device?",
             "Open Settings or the Unlock sheet and tap Restore Purchases while signed in with the same Apple "
             "Account that made the purchase."),
            ("Where is my progress saved?",
             "Locally on this device only. There is no account and no cloud sync, so deleting the app removes local "
             "progress and best scores."),
            ("Can I play offline?",
             "Yes. Every chapter and tray-sorting puzzle runs 100% offline. An internet connection is only needed "
             "when buying or restoring Full Unlock through the App Store."),
        ],
    ),
    dict(
        slug="pocketpack", name="Pocket Pack: Dice & Relics",
        email="support@xcape.build",
        updated="18 December 2026",
        purpose=(
            "Pocket Pack: Dice & Relics (Bundle ID: com.xcapeai.game.pocketpack) is a 100% offline 2D tactical "
            "dice-and-relic puzzle game where you organize relics inside your travel pack, assign dice rolls to "
            "trigger synergy chains, and play completely ad-free."
        ),
        local=[
            "Handcrafted dice-and-relic challenges across themed chapters, starting with a Free Starter Chapter 1 completely free with zero ads.",
            "Tactical travel pack arrangement, custom dice placement, relic synergy chains, and offline play with no energy gates.",
            "100% offline gameplay with zero ads, zero AdMob, zero App Tracking Transparency (ATT) prompts, zero analytics SDKs, zero tracking, and App Privacy declared as Data Not Collected.",
            "Your chapter progress, unlocked relics, best runs, and audio or haptics settings stay locally on your device with no account and no cloud sync.",
        ],
        lines=[
            "<p><strong>Data Not Collected (100% offline).</strong> Pocket Pack: Dice &amp; Relics contains zero ads, "
            "zero AdMob or third-party advertising SDKs, zero App Tracking Transparency (ATT) requests, zero analytics "
            "or crash-reporting SDKs, and zero cross-app tracking. Gameplay runs entirely offline on your device.</p>",
        ],
        free=(
            "Free Starter: Chapter 1 is free to play with zero ads. One optional one-time non-consumable In-App "
            "Purchase, Full Unlock (<code>com.xcapeai.game.pocketpack.full</code>, $3.99 in the US), permanently "
            "unlocks all remaining chapters and full game content. Nothing renews and there are no recurring charges."
        ),
        prices=dict(unlock="$3.99"),
        non_consumables=[
            (
                "Full Unlock (<code>com.xcapeai.game.pocketpack.full</code>)",
                "One-time non-consumable purchase. Permanently unlocks all remaining chapters and full game content.",
                "$3.99",
            ),
        ],
        subs=False,
        analytics=False, crash=False, ads=False, tracking=False,
        disclaimer=None,
        export=False,
        faq=[
            ("What is free and what does Full Unlock include?",
             "Chapter 1 is completely free with zero ads. Full Unlock (com.xcapeai.game.pocketpack.full, $3.99 in "
             "the US) is a single one-time non-consumable purchase that permanently unlocks all remaining chapters "
             "and full game content."),
            ("Are there any ads, tracking, analytics, or recurring fees?",
             "No. Pocket Pack: Dice & Relics is 100% offline with zero ads, zero AdMob, zero ATT tracking, zero "
             "analytics SDKs, Data Not Collected, and zero recurring fees. Full Unlock is paid once and never renews."),
            ("How do I restore Full Unlock on a new device?",
             "Open Settings or the Unlock sheet and tap Restore Purchases while signed in with the same Apple "
             "Account that made the purchase."),
            ("Where is my progress saved?",
             "Locally on this device only. There is no account and no cloud sync, so deleting the app removes local "
             "progress and best runs."),
            ("Can I play offline?",
             "Yes. Every chapter, pack layout, and dice-and-relic run works 100% offline. An internet connection is "
             "only needed when buying or restoring Full Unlock through the App Store."),
        ],
    ),
    dict(
        slug="sunburstpin", name="Sunburst Pin: Endless Ricochet",
        email="support@xcape.build",
        updated="19 December 2026",
        purpose=(
            "Sunburst Pin: Endless Ricochet (Bundle ID: com.xcapeai.game.sunburstpin) is a 100% offline 2D "
            "endless pin-ricochet arcade game where you launch sunlit orbs across handcrafted pin boards, "
            "chain ricochet combos, and play completely ad-free."
        ),
        local=[
            "Free Endless ricochet mode included out of the box with zero ads, zero energy gates, and unlimited offline runs.",
            "Tactile pin-board physics, combo multipliers, and optional Full Unlock content including Orb Loadouts, Daily Modes, Custom Boards, and 2x Turbo speed.",
            "100% offline gameplay with zero ads, zero AdMob, zero App Tracking Transparency (ATT) prompts, zero analytics SDKs, zero tracking, and App Privacy declared as Data Not Collected.",
            "Your high scores, unlocked loadouts, custom boards, daily mode records, and audio or haptics settings stay locally on your device with no account and no cloud sync.",
        ],
        lines=[
            "<p><strong>Data Not Collected (100% offline).</strong> Sunburst Pin: Endless Ricochet contains zero ads, "
            "zero AdMob or third-party advertising SDKs, zero App Tracking Transparency (ATT) requests, zero analytics "
            "or crash-reporting SDKs, and zero cross-app tracking. Gameplay runs entirely offline on your device.</p>",
        ],
        free=(
            "Free Endless: the core Endless Ricochet mode is completely free to play with zero ads. One optional "
            "one-time non-consumable In-App Purchase, Full Unlock "
            "(<code>com.xcapeai.game.sunburstpin.full</code>, $3.99 in the US), permanently unlocks Orb Loadouts, "
            "Daily Modes, Custom Boards, and 2x Turbo. Nothing renews and there are no recurring charges."
        ),
        prices=dict(unlock="$3.99"),
        non_consumables=[
            (
                "Full Unlock (<code>com.xcapeai.game.sunburstpin.full</code>)",
                "One-time non-consumable purchase. Permanently unlocks Orb Loadouts, Daily Modes, Custom Boards, and 2x Turbo.",
                "$3.99",
            ),
        ],
        refund_unit="modes and loadouts",
        subs=False,
        analytics=False, crash=False, ads=False, tracking=False,
        disclaimer=None,
        export=False,
        faq=[
            ("What is free and what does Full Unlock include?",
             "The core Endless Ricochet mode is completely free to play with zero ads. Full Unlock "
             "(com.xcapeai.game.sunburstpin.full, $3.99 in the US) is a single one-time non-consumable purchase "
             "that permanently unlocks Orb Loadouts, Daily Modes, Custom Boards, and 2x Turbo."),
            ("Are there any ads, tracking, analytics, or recurring fees?",
             "No. Sunburst Pin: Endless Ricochet is 100% offline with zero ads, zero AdMob, zero ATT tracking, "
             "zero analytics SDKs, Data Not Collected, and zero recurring fees. Full Unlock is paid once and never renews."),
            ("How do I restore Full Unlock on a new device?",
             "Open Settings or the Unlock sheet and tap Restore Purchases while signed in with the same Apple "
             "Account that made the purchase."),
            ("Where is my progress saved?",
             "Locally on this device only. There is no account and no cloud sync, so deleting the app removes local "
             "high scores, custom boards, and settings."),
            ("Can I play offline?",
             "Yes. Endless Ricochet, Orb Loadouts, Daily Modes, Custom Boards, and 2x Turbo all run 100% offline. "
             "An internet connection is only needed when buying or restoring Full Unlock through the App Store."),
        ],
    ),
    dict(
        slug="emberorbit", name="Ember Orbit: 1-Thumb Swarm",
        email="support@xcape.build",
        updated="19 December 2026",
        purpose=(
            "Ember Orbit: 1-Thumb Swarm (Bundle ID: com.xcapeai.game.emberorbit) is a 100% offline 2D "
            "portrait one-thumb action roguelite where you steer a lantern guardian, sweep orbiting ember blades "
            "through clockwork beetle waves, vacuum XP gems, and play completely ad-free."
        ),
        local=[
            "Free Endless core run included out of the box with zero ads, zero energy gates, and unlimited offline runs.",
            "Deterministic 60Hz one-thumb orbit combat, Relic upgrades, seamless Endless Overdrive, atomic Mid-Run Auto-Save, and optional Full Unlock content including Hero Loadouts, Endless Daily Modes, Arena Kits, and 2x Overdrive Speed.",
            "100% offline gameplay with zero ads, zero AdMob, zero App Tracking Transparency (ATT) prompts, zero analytics SDKs, zero tracking, and App Privacy declared as Data Not Collected.",
            "Your Mid-Run Auto-Save, best score, best wave, unlocked Hero Loadouts, Arena Kits, Endless Daily Mode records, and audio or haptics settings stay locally on your device with no account and no cloud sync.",
        ],
        lines=[
            "<p><strong>Data Not Collected (100% offline).</strong> Ember Orbit: 1-Thumb Swarm contains zero ads, "
            "zero AdMob or third-party advertising SDKs, zero App Tracking Transparency (ATT) requests, zero analytics "
            "or crash-reporting SDKs, and zero cross-app tracking. Gameplay runs entirely offline on your device.</p>",
        ],
        free=(
            "Free Endless: the core 5-wave courtyard run and Seamless Endless Overdrive are completely free to play "
            "with zero ads. One optional one-time non-consumable In-App Purchase, Full Unlock "
            "(<code>com.xcapeai.game.emberorbit.full</code>, $3.99 in the US), permanently unlocks Hero Loadouts, "
            "Endless Daily Modes, and Arena Kits. Nothing renews and there are no recurring charges."
        ),
        prices=dict(unlock="$3.99"),
        non_consumables=[
            (
                "Full Unlock (<code>com.xcapeai.game.emberorbit.full</code>)",
                "One-time non-consumable purchase. Permanently unlocks Hero Loadouts, Endless Daily Modes, and Arena Kits.",
                "$3.99",
            ),
        ],
        refund_unit="loadouts, daily modes, and arena kits",
        subs=False,
        analytics=False, crash=False, ads=False, tracking=False,
        disclaimer=None,
        export=False,
        faq=[
            ("What is free and what does Full Unlock include?",
             "The core Endless Swarm mode is completely free to play with zero ads. Full Unlock "
             "(com.xcapeai.game.emberorbit.full, $3.99 in the US) is a single one-time non-consumable purchase "
             "that permanently unlocks Hero Loadouts, Endless Daily Modes, and Arena Kits."),
            ("Are there any ads, tracking, analytics, or recurring fees?",
             "No. Ember Orbit: 1-Thumb Swarm is 100% offline with zero ads, zero AdMob, zero ATT tracking, "
             "zero analytics SDKs, Data Not Collected, and zero recurring fees. Full Unlock is paid once and never renews."),
            ("How does Mid-Run Auto-Save work?",
             "Your current wave, HP, score, and drafted Relics are saved locally on your device whenever you pause, "
             "clear a wave, level up, or switch apps, so you can resume right where you left off."),
            ("How do I restore Full Unlock on a new device?",
             "Open Settings or the Unlock sheet and tap Restore Purchases while signed in with the same Apple "
             "Account that made the purchase."),
            ("Where is my progress saved?",
             "Locally on this device only. There is no account and no cloud sync, so deleting the app removes local "
             "Mid-Run Auto-Save data, best scores, unlocked loadouts, and settings."),
            ("Can I play offline?",
             "Yes. Free Endless runs, Hero Loadouts, Endless Daily Modes, and Arena Kits all run 100% offline. "
             "An internet connection is only needed when buying or restoring Full Unlock through the App Store."),
        ],
    ),
    dict(
        slug="pawclaw", name="Paw & Claw: Critter Dungeon",
        email="support@xcape.build",
        updated="19 December 2026",
        purpose=(
            "Paw & Claw: Critter Dungeon (Bundle ID: com.xcapeai.game.pawclaw, Age Rating 4+) is a 100% offline "
            "portrait one-hand 2D claw-machine roguelike RPG where you aim a walnut-and-brass arcade claw, scoop "
            "chunky physical toys to battle dungeon bosses, climb Endless Ascension, and play completely ad-free."
        ),
        local=[
            "Free Endless core run included out of the box with zero ads, zero energy gates, and unlimited offline runs.",
            "Deterministic 60Hz 2D claw tank physics, 8 physical toys, 10 handcrafted dungeon floors plus Endless Ascension, atomic Mid-Run Auto-Save, and 24 offline-first Apple Game Center Achievements (1,000 points) & 3 Leaderboards.",
            "100% Play Offline gameplay with zero third-party ads, zero AdMob, zero App Tracking Transparency (ATT) prompts, zero analytics or tracking SDKs, and App Privacy declared as Data Not Collected.",
            "Your Mid-Run Auto-Save, high scores, toy collection, local achievement progress, unlocked Critter Heroes, and audio or haptics settings stay locally on your device. Optional Apple Game Center achievements and leaderboards sync silently through Apple's GKLocalPlayer only when you choose to sign in to Game Center and a network connection is available.",
        ],
        lines=[
            "<p><strong>Data Not Collected (100% Play Offline).</strong> Paw &amp; Claw: Critter Dungeon contains zero "
            "third-party ads, zero AdMob or advertising SDKs, zero App Tracking Transparency (ATT) requests, zero "
            "third-party analytics or crash-reporting SDKs, and zero cross-app tracking. Gameplay runs 100% offline on "
            "your device; optional Apple Game Center Achievements and Leaderboards are managed solely by Apple when "
            "you are signed in to Game Center.</p>",
        ],
        free=(
            "Free Endless: the core 10-floor Critter Dungeon run with Sir Barks and unlimited Endless Ascension are "
            "completely free to play with zero ads. One optional single one-time non-consumable In-App Purchase, "
            "Full Unlock (<code>com.xcapeai.game.pawclaw.full</code>, $3.99 in the US), permanently unlocks 3 "
            "additional Critter Heroes, 4 Starter Toy Tank Loadouts, Endless Ascension Modifiers, and Daily Claw Seed "
            "Mode. Paid once — permanent unlock."
        ),
        prices=dict(unlock="$3.99"),
        non_consumables=[
            (
                "Full Unlock (<code>com.xcapeai.game.pawclaw.full</code>)",
                "Single one-time non-consumable purchase. Permanently unlocks 3 additional Critter Heroes, 4 Starter Toy Tank Loadouts, Endless Ascension Modifiers, and Daily Claw Seed Mode.",
                "$3.99",
            ),
        ],
        refund_unit="critter heroes, toy loadouts, and daily claw seed mode",
        subs=False,
        analytics=False, crash=False, ads=False, tracking=False,
        disclaimer=None,
        export=False,
        faq=[
            ("What is free and what does Full Unlock include?",
             "The core 10-floor dungeon run with Sir Barks and unlimited Endless Ascension are completely free to play "
             "with zero ads. Full Unlock (com.xcapeai.game.pawclaw.full, $3.99 in the US) is a single one-time "
             "non-consumable purchase that permanently unlocks 3 additional Critter Heroes, 4 Starter Toy Tank "
             "Loadouts, Endless Ascension Modifiers, and Daily Claw Seed Mode."),
            ("Are there any ads, third-party tracking, or ongoing fees?",
             "No. Paw & Claw: Critter Dungeon is 100% Play Offline (rated 4+) with zero third-party ads, zero AdMob, "
             "zero ATT tracking, zero third-party analytics SDKs, and App Privacy declared as Data Not Collected. "
             "Full Unlock is a single one-time purchase paid once."),
            ("How do Apple Game Center Achievements and Leaderboards work offline?",
             "All 24 achievements (1,000 points) and 3 leaderboards are tracked locally on your device first so you "
             "can earn them in airplane mode. If you are signed in to Apple Game Center, queued unlocks sync silently "
             "through Apple's GameKit the next time your device is online."),
            ("How does Mid-Run Auto-Save work?",
             "Your current floor, HP, claw tank toys, deck, and score are saved atomically on your device after every "
             "claw drop and floor clear, so you can close the app and resume right where you left off."),
            ("How do I restore Full Unlock on a new device?",
             "Open Settings or the Full Unlock sheet and tap Restore Purchases while signed in with the same Apple "
             "Account that made the original one-time purchase."),
            ("Can I play completely offline?",
             "Yes. Free Endless runs, all unlocked Critter Heroes, Toy Tank Loadouts, Daily Claw Seeds, and local "
             "achievement tracking work 100% offline. An internet connection is only needed when buying or restoring "
             "Full Unlock through the App Store or syncing optional Apple Game Center scores."),
        ],
    ),
    dict(
        slug="brawlpaws", name="Brawl Paws: Merge Squad",
        email="support@xcape.build",
        updated="19 December 2026",
        purpose=(
            "Brawl Paws: Merge Squad (Bundle ID: com.xcapeai.game.brawlpaws, Age Rating 4+) is a 100% offline "
            "portrait one-hand 2D critter merge auto-battle game where you summon storybook animal squads onto a "
            "warm 3x4 oak grid, merge identical critters up to Level 4 Apex forms, defend the Timber Castle Gate "
            "through 20 core waves and unlimited Endless Ascension, and play completely ad-free."
        ),
        local=[
            "Free Endless core run included out of the box with Commander Quack, zero ads, zero pay-to-win walls, zero stamina timers, and unlimited offline runs.",
            "Deterministic 3x4 oak merge grid with Merge-Pair Pity, 8 critter lineages evolving from Lv.1 to Lv.4 Apex, 20 handcrafted core waves plus infinite Endless Ascension, atomic Mid-Run Auto-Save, and 25 offline-first Apple Game Center Achievements (1,000 points) & 3 Leaderboards.",
            "100% Play Offline gameplay with zero third-party ads, zero AdMob, zero App Tracking Transparency (ATT) prompts, zero analytics or tracking SDKs, and App Privacy declared as Data Not Collected.",
            "Your Mid-Run Auto-Save, high scores, critter collection, local achievement progress, unlocked Critter Commanders, and audio or haptics settings stay locally on your device. Optional Apple Game Center achievements and leaderboards sync silently through Apple's GKLocalPlayer only when you choose to sign in to Game Center and a network connection is available.",
        ],
        lines=[
            "<p><strong>Data Not Collected (100% Play Offline).</strong> Brawl Paws: Merge Squad contains zero "
            "third-party ads, zero AdMob or advertising SDKs, zero App Tracking Transparency (ATT) requests, zero "
            "third-party analytics or crash-reporting SDKs, and zero cross-app tracking. Gameplay runs 100% offline on "
            "your device; optional Apple Game Center Achievements and Leaderboards are managed solely by Apple when "
            "you are signed in to Game Center.</p>",
        ],
        free=(
            "Free Endless: the core 20-wave Meadow defense run with Commander Quack and unlimited Endless Ascension "
            "are completely free to play with zero ads. One optional single one-time non-consumable In-App Purchase, "
            "Full Unlock (<code>com.xcapeai.game.brawlpaws.full</code>, $3.99 in the US), permanently unlocks all 4 "
            "Critter Commanders, Endless Boss Rush Mode, Daily Squad Seed Mode, and 2x Battle Speed. Paid once — "
            "permanent unlock."
        ),
        prices=dict(unlock="$3.99"),
        non_consumables=[
            (
                "Full Unlock (<code>com.xcapeai.game.brawlpaws.full</code>)",
                "Single one-time non-consumable purchase. Permanently unlocks all 4 Critter Commanders, Endless Boss Rush Mode, Daily Squad Seed Mode, and 2x Battle Speed.",
                "$3.99",
            ),
        ],
        refund_unit="critter commanders, endless boss rush mode, daily squad seed mode, and 2x battle speed",
        subs=False,
        analytics=False, crash=False, ads=False, tracking=False,
        disclaimer=None,
        export=False,
        faq=[
            ("What is free and what does Full Unlock include?",
             "The core 20-wave run with Commander Quack and unlimited Endless Ascension are completely free to play "
             "with zero ads. Full Unlock (com.xcapeai.game.brawlpaws.full, $3.99 in the US) is a single one-time "
             "non-consumable purchase that permanently unlocks all 4 Critter Commanders, Endless Boss Rush Mode, "
             "Daily Squad Seed Mode, and 2x Battle Speed."),
            ("Are there any ads, third-party tracking, or ongoing fees?",
             "No. Brawl Paws: Merge Squad is 100% Play Offline (rated 4+) with zero third-party ads, zero AdMob, "
             "zero ATT tracking, zero third-party analytics SDKs, and App Privacy declared as Data Not Collected. "
             "Full Unlock is a single one-time purchase paid once."),
            ("How do Apple Game Center Achievements and Leaderboards work offline?",
             "All 25 achievements (1,000 points) and 3 leaderboards are tracked locally on your device first so you "
             "can earn them in airplane mode. If you are signed in to Apple Game Center, queued unlocks sync silently "
             "through Apple's GameKit the next time your device is online."),
            ("How does Mid-Run Auto-Save work?",
             "Your current wave, Timber Castle Gate HP, 3x4 oak grid squad, Battle Gold, drafted perks, and score "
             "are saved atomically on your device after every wave and perk pick, so you can close the app and resume "
             "right where you left off."),
            ("How do I restore Full Unlock on a new device?",
             "Open Settings or the Full Unlock sheet and tap Restore Purchases while signed in with the same Apple "
             "Account that made the original one-time purchase."),
            ("Can I play completely offline?",
             "Yes. Free Endless runs, all unlocked Critter Commanders, Boss Rush, Daily Squad Seeds, 2x Battle Speed, "
             "and local achievement tracking work 100% offline. An internet connection is only needed when buying or "
             "restoring Full Unlock through the App Store or syncing optional Apple Game Center scores."),
        ],
    ),
]


def head(title: str) -> str:
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{title}</title><style>{STYLE}</style></head><body>'
    )


def pages(app: dict) -> tuple[str, ...]:
    """Every app ships all three pages; catPet has no purchases, so no terms page."""
    return app.get("pages", ALL_PAGES)


def nav(app: dict) -> str:
    base = f"/legal/{app['slug']}"
    links = "".join(
        f'<a href="{base}/{page}/">{label}</a>'
        for page, label in PAGE_LABELS if page in pages(app)
    )
    return f'<nav><a href="/legal/">All apps</a>{links}</nav>'


def tail(app: dict | None = None) -> str:
    mail = app.get("email", EMAIL) if app else EMAIL
    return (
        f'<p style="opacity:.6;margin-top:3rem">Contact: '
        f'<a href="mailto:{mail}">{mail}</a></p></body></html>\n'
    )


def ul(items: list[str]) -> str:
    return "<ul>\n" + "\n".join(f"<li>{item}</li>" for item in items) + "\n</ul>\n"


def faq_html(app: dict) -> str:
    out = []
    for question, answer in app["faq"]:
        out.append(f"<h3>{question}</h3>\n<p>{answer}</p>")
    return "\n".join(out) + "\n"


def privacy(app: dict) -> str:
    name, mail = app["name"], app.get("email", EMAIL)
    updated = app.get("updated", UPDATED)
    collect = [
        "No account, no sign-in, no profile. We never ask for your name, email address or phone number.",
        (
            "Zero personal data collected. Zero ads, zero AdMob, zero advertising identifiers, and zero third-party "
            "analytics, crash-reporting, or tracking SDKs are included in this app."
            if app.get("kids") else
            "No advertising identifier and no advertising SDK are used by this app."
            if not app["ads"] else
            "Advertising identifiers are used only through Google AdMob, as described under <em>Ads</em> below."
        ),
    ]
    if app["analytics"]:
        collect.append(
            "Usage analytics through Firebase Analytics (Google): which screens are opened, app version, device model, "
            "operating system version, language and an app-instance identifier. It is not linked to your name or account, "
            "because there is no account."
        )
    if app["crash"]:
        collect.append(
            "Crash reports through Firebase Crashlytics (Google): the stack trace, app version, device model and operating "
            "system version at the moment of a crash. Crash reports carry no name, email address or contact data."
        )
    if app.get("purchases", True):
        collect.append(
            "Purchases are verified by the App Store. We receive sales and proceeds reports from Apple in aggregate; we do "
            "not receive your name, address or payment details."
        )
    elif app.get("upfront_price"):
        collect.append(
            "No in-app purchases and no ads. The one-time upfront App Store purchase is processed by Apple; we receive "
            "aggregate sales reports only and never see your name, address or payment details."
        )
    collect.append("We do not sell your personal information, and we do not share it with data brokers.")

    body = [nav(app), f"<h1>{name} Privacy Policy</h1>",
            f'<p style="opacity:.6">Last updated {updated}. Applies to {name} for iPhone.</p>',
            "<h2>Short version</h2>",
            f"<p>{app['purpose']} There is no account. "
            + ("The app shows ads, and ads are the only reason it uses an advertising identifier." if app["ads"]
               else "Nothing you type, open or save is uploaded.")
            + "</p>",
            "<h2>What the app does on your device</h2>", ul(app["local"]),
            "<h2>What we collect</h2>", ul(collect)]
    body += app.get("lines", [])

    if app["ads"]:
        body.append("<h2>Ads</h2>")
        has_non_consumables = bool(app.get("non_consumables"))
        remove_ads_only = (not has_non_consumables) and (app["prices"].keys() == {"removeads"})
        if has_non_consumables:
            formats = "a banner and an occasional interstitial between rounds."
            if app.get("rewarded"):
                formats += " You can also choose to watch a rewarded video."
        elif remove_ads_only:
            formats = "a banner and an occasional interstitial after a finished puzzle."
            if app.get("rewarded"):
                formats += " You can also choose to watch a rewarded video."
        else:
            rewarded = (" and, only when you choose to watch one in exchange for a hint, a rewarded video"
                        if app.get("rewarded") else "")
            formats = f"a banner at the bottom of the game screen, an interstitial after a finished board{rewarded}."
        body.append(
            f"<p>Ads are supplied by Google AdMob: {formats} "
            "To select and measure those ads, Google may process a device advertising identifier, an IP-derived coarse "
            "location, device type, operating-system version and ad interaction events. We receive aggregate revenue "
            "reports, never personal information about you.</p>"
        )
        body.append(
            "<p><strong>Consent comes first.</strong> Before any ad is requested, the app runs Google's User Messaging "
            "Platform consent flow. In the EEA, UK and Switzerland that form lets you choose whether personalised ads may "
            "be based on your identifier; declining still serves non-personalised ads. On iOS you are also asked once, "
            "through Apple's App Tracking Transparency prompt, whether the app may track you across apps. You can change "
            "that at any time in iOS Settings → Privacy &amp; Security → Tracking, and read Google's practices at "
            f'<a href="{GOOGLE_PARTNER}">{GOOGLE_PARTNER}</a>.</p>'
        )
        if remove_ads_only or has_non_consumables:
            optional_video = " Optional rewarded videos remain available." if app.get("rewarded") else ""
            body.append(
                f"<p>Remove Ads stops banner and interstitial ad requests.{optional_video} "
                "Google retains data it has already collected under its own privacy policy.</p>"
            )
        else:
            body.append(
                "<p>Buying the ad-free upgrade stops ad requests being made by the app. It does not delete data Google has "
                "already collected.</p>"
            )

    if app["analytics"] or app["crash"]:
        body.append("<h2>Firebase</h2>")
        body.append(
            "<p>Analytics and crash reporting are provided by Google Firebase. Data is transmitted over TLS and retained "
            f'by Google under its terms: <a href="{FIREBASE_PRIVACY}">{FIREBASE_PRIVACY}</a>. Analytics collection is not '
            "linked to an identity, and the app has no way to identify you personally. If you would rather not send crash "
            "reports, iOS Settings → Privacy &amp; Security → Analytics &amp; Improvements → Share With App Developers "
            "turns off the system-level share; the app's own uploads stop when the network is unavailable, which is also "
            "how the app behaves in airplane mode.</p>"
        )

    if app.get("purchases", True):
        body.append("<h2>Purchases</h2>")
        parental_gate_note = (
            " All in-app purchases, Restore Purchases, and external links are strictly protected behind an adult "
            "Parental Gate in compliance with Apple App Store Review Guideline 1.3."
            if app.get("kids") else ""
        )
        body.append(
            "<p>Payment for any purchase is handled entirely by Apple through your Apple Account. We never see your card, "
            "your billing address or your Apple Account credentials. Apple tells the app whether an entitlement is active; "
            "the receipt stays on your device"
            + (" and, for a subscription, with Apple. " if app.get("subs", True) else ". ")
            + "Apple's handling of your data is "
            f'described at <a href="{APPLE_PRIVACY}">{APPLE_PRIVACY}</a>.{parental_gate_note}</p>'
        )

    if app["ads"] or app["analytics"] or app["crash"]:
        body.append("<h2>Network use</h2>")
        usage = []
        if app["ads"]:
            usage.append("requesting and displaying ads, and the consent form that precedes them;")
        if app["analytics"] or app["crash"]:
            usage.append("sending analytics events and crash reports to Google Firebase;")
        usage.append("checking an App Store purchase with Apple.")
        body.append("<p>The app uses the network only for:</p>" + ul(usage) +
                    "<p>Everything else it does happens on the phone, without a connection.</p>")

    body.append("<h2>Storage and deletion</h2>")
    body.append(
        "<p>Your data — the records, progress, history and settings this app keeps — is stored in the app's own "
        "container on the phone. It is not uploaded and there is no restore service. Deleting the app deletes it"
        + (", and any file you exported beforehand stays wherever you sent it.</p>"
           if app.get("export", True) else ".</p>")
    )
    body.append("<h2>Children</h2>")
    if app.get("kids"):
        body.append(
            "<p>This app is designed for children and families (ages 4+) in compliance with Apple App Store Review "
            "Guideline 1.3 (Kids Category), COPPA, and GDPR-K. We collect zero personal information from children or "
            "adults. The app contains zero ads, zero AdMob or advertising SDKs, zero third-party analytics or tracking "
            "SDKs, zero behavioral profiling, and zero social features. Every optional in-app purchase, Restore "
            "Purchases action, and external link is protected behind an adult Parental Gate. Parents or guardians "
            f'with questions may contact us anytime at <a href="mailto:{mail}">{mail}</a>.</p>'
        )
    else:
        body.append(
            "<p>This app is not directed at children under 13, and we do not knowingly collect personal information from "
            "anyone, including children.</p>"
        )
    body.append("<h2>Your rights</h2>")
    # Only an app that ships Google SDKs has Google-held data to write about; the
    # no-collection apps must not claim collection in the same paragraph.
    google_controller = (
        "For the advertising and analytics data described above, Google is the controller of that processing and its "
        "privacy pages explain how to exercise your rights there. "
        if app["ads"] or app["analytics"] or app["crash"] else ""
    )
    body.append(
        "<p>We hold no personal data that identifies you, so there is nothing on our side to export, correct or delete. "
        "Data on your device is under your control: change it in the app, or delete the app. "
        + google_controller
        + "If you have a question about this policy or a request under the GDPR, UK GDPR or "
        f'CCPA, write to <a href="mailto:{mail}">{mail}</a>.</p>'
    )
    body.append("<h2>Changes</h2>")
    body.append(
        "<p>If this policy changes, the new version appears at this address with a new date above. A change that matters "
        "will be noted in the app's release notes.</p>"
    )
    body.append("<h2>Contact</h2>")
    body.append(
        f'<p>Privacy questions: <a href="mailto:{mail}">{mail}</a>. '
        f'The publisher is an independent developer, and this address reaches the person who wrote the app.</p>'
    )
    return head(f"{name} Privacy Policy") + "\n".join(body) + "\n" + tail(app)


def purchase_terms(app: dict) -> list[str]:
    """Describe upfront pricing, subscription plans or the game's one-time purchases."""
    if app.get("upfront_price"):
        upfront = app["upfront_price"]
        return [
            "<h2>Price and billing</h2>",
            f"<p>{app['name']} is a single one-time upfront purchase on the App Store ({upfront} in the US; "
            "your local App Store storefront shows the exact price in your local currency before you confirm). "
            "There are no in-app purchases, no ads, and no recurring charges — nothing renews and there is "
            "nothing to cancel.</p>",
            "<table>\n<thead><tr><th>Purchase</th><th>What it is</th><th>Price</th></tr></thead>\n<tbody>",
            f"<tr><td>{app['name']} (App Store)</td><td>One-time upfront purchase, permanent. Includes the complete app and keyboard extension.</td><td>{upfront}</td></tr>",
            "</tbody></table>",
        ]
    p = app["prices"]
    if app.get("subs", True):
        return [
            "<h2>Free features and Pro</h2>",
            f"<p>{app['free']}</p>",
            "<p>Pro is one entitlement. It is sold in four forms for one app: a weekly, monthly or yearly auto-renewable "
            "subscription, or a one-time lifetime purchase. The features Pro unlocks are the same whichever form you buy; "
            "the difference is how long it lasts and how it is paid for.</p>",
            "<h2>Price and billing</h2>",
            f'<p>Prices are shown in US dollars. The App Store charges the price for your local storefront, in your local '
            "currency, and shows that price in the app before you confirm. Payment is charged to your Apple Account when "
            "you confirm the purchase.</p>",
            "<table>\n<thead><tr><th>Option</th><th>What it is</th><th>Price</th></tr></thead>\n<tbody>",
            f"<tr><td>Weekly</td><td>Auto-renewable, one week</td><td>{p['weekly']}</td></tr>",
            f"<tr><td>Monthly</td><td>Auto-renewable, one month</td><td>{p['monthly']}</td></tr>",
            f"<tr><td>Yearly</td><td>Auto-renewable, one year</td><td>{p['yearly']}</td></tr>",
            f"<tr><td>Lifetime</td><td>One payment, does not renew</td><td>{p['lifetime']}</td></tr>",
            "</tbody></table>",
            "<h2>Auto-renewal</h2>",
            "<p>A subscription renews automatically for the same period at the same price unless auto-renewal is turned "
            "off at least 24 hours before the end of the current period. The renewal is charged to your Apple Account "
            "within the 24 hours before the period ends. Where the store offers a price change, it is presented to you "
            "for confirmation first.</p>",
            "<h2>Managing and cancelling</h2>",
            "<p>Manage or cancel in <code>iOS Settings → Apple Account → Subscriptions</code>, or in the App Store app "
            "under your account, or at <a href=\"https://apps.apple.com/account/subscriptions\">apps.apple.com/account/"
            "subscriptions</a>. Cancelling stops the next renewal and keeps Pro until the period you already paid for "
            "ends. Deleting the app does not cancel a subscription.</p>",
            "<h2>Lifetime purchase</h2>",
            f"<p>The lifetime purchase is a single non-consumable payment of {p['lifetime']}. It does not renew, has no "
            "end date and has nothing to cancel. It stays active unless the store refunds it.</p>",
        ]
    rows = [
        "<h2>What you can buy</h2>",
        f"<p>{app['free']}</p>",
        "<p>Every purchase in this app is a one-time payment: nothing renews and there is nothing to cancel. Each purchase below is "
        "charged once to your Apple Account, at the price your App Store storefront shows before you confirm.</p>",
        "<table>\n<thead><tr><th>Purchase</th><th>What it is</th><th>Price</th></tr></thead>\n<tbody>",
    ]
    if app.get("non_consumables"):
        for item_name, item_desc, item_price in app["non_consumables"]:
            rows.append(
                f"<tr><td>{item_name}</td><td>{item_desc}</td><td>{item_price}</td></tr>"
            )
        rows.append("</tbody></table>")
        return rows
    if p.keys() == {"removeads"}:
        rows += [
            f"<tr><td>Remove Ads</td><td>One payment, permanent. Stops banners and interstitials.</td>"
            f"<td>{p['removeads']}</td></tr>",
            "</tbody></table>",
        ]
        return rows
    rows.append(
        f"<tr><td>Remove Ads</td><td>One payment, permanent; stops every ad format</td><td>{p['removeads']}</td></tr>"
    )
    if "unlock" in p:
        rows.append(
            f"<tr><td>Unlock All Levels</td><td>One payment, permanent; unlocks all levels immediately</td><td>{p['unlock']}</td></tr>"
        )
    return rows + [
        f"<tr><td>Starter Pack</td><td>One payment, permanent; a coin bundle and five hints, once</td>"
        f"<td>{p['starter']}</td></tr>",
        f"<tr><td>Coins — small</td><td>Consumable, spent in the game</td><td>{p['coins_small']}</td></tr>",
        f"<tr><td>Coins — medium</td><td>Consumable, spent in the game</td><td>{p['coins_medium']}</td></tr>",
        f"<tr><td>Coins — large</td><td>Consumable, spent in the game</td><td>{p['coins_large']}</td></tr>",
        "</tbody></table>",
        "<h2>Coins</h2>",
        "<p>Coins are spent inside the game and are not returned once spent. They are also earned by finishing levels "
        "and by the daily reward, so no purchase is needed to play any level.</p>",
    ]


def terms(app: dict) -> str:
    name, mail = app["name"], app.get("email", EMAIL)
    updated = app.get("updated", UPDATED)
    upfront = bool(app.get("upfront_price"))
    subtitle = (
        f'<p style="opacity:.6">Last updated {updated}. These terms cover {name} for iPhone.</p>'
        if upfront else
        f'<p style="opacity:.6">Last updated {updated}. These terms cover {name} for iPhone and every purchase made '
        "inside it.</p>"
    )
    restore_block = (
        [
            "<h2>Redownloading</h2>",
            "<p>To install on another iPhone or after deleting the app, open the App Store signed in with the same "
            "Apple Account that bought it and download it again at no extra charge. Purchases cannot be transferred "
            f'between Apple Accounts. If you have trouble redownloading, write to <a href="mailto:{mail}">{mail}</a>.</p>',
        ]
        if upfront else
        [
            "<h2>Restoring a purchase</h2>",
            ("<p>Pass the adult Parental Gate to open the Parent Sheet and tap <em>Restore Purchases</em>, signed in "
             "with the same Apple Account that bought it. Purchases cannot be transferred between Apple Accounts. "
             if app.get("kids") else
             "<p>Tap <em>Restore Purchases</em> on the purchase screen, signed in with the same Apple Account that bought "
             "it. Purchases cannot be transferred between Apple Accounts. ")
            + ("If a restore does not bring Pro back, write to "
               f'<a href="mailto:{mail}">{mail}</a> with the product name and the date of purchase.</p>'
               if app.get("subs", True) else
               "If a restore does not bring a purchase back, write to "
               f'<a href="mailto:{mail}">{mail}</a> with the product name and the date of purchase.</p>'),
        ]
    )
    refund_tail = (
        ""
        if upfront else
        " A refunded purchase stops unlocking Pro; work you already saved on the device is kept."
        if app.get("subs", True) else
        f" If Apple refunds a purchase, that entitlement is removed from your Apple Account and locked {app.get('refund_unit', 'chapters')} return "
        "to the free tier. Your saved progress stays on the phone."
        if app.get("non_consumables") and not app["ads"] else
        " If Apple refunds a purchase, that entitlement is removed from your Apple Account (for example, refunding "
        "Remove Ads can allow banners and interstitials to return). Your saved progress stays on the phone."
        if app.get("non_consumables") else
        " If Apple refunds Remove Ads, banners and interstitials can return. Your puzzle progress stays on the phone."
        if app["prices"].keys() == {"removeads"} else
        " A refunded purchase is removed from your Apple Account; coins you already spent and levels you already "
        "cleared on the device are kept."
    )
    body = [nav(app), f"<h1>{name} Terms of Use</h1>",
            subtitle,
            "<h2>Licence</h2>",
            f'<p>{name} is licensed, not sold, to you for use on Apple devices you own or control, under Apple\'s standard '
            f'End User License Agreement: <a href="{EULA}">{EULA}</a>. Where these terms and Apple\'s agreement differ, '
            "Apple's agreement governs the licensed application itself. Nothing in these terms limits rights Apple's EULA "
            "gives you.</p>",
            *purchase_terms(app),
            *restore_block,
            "<h2>Refunds</h2>",
            "<p>Refunds are handled by Apple, not by us — we cannot see or reverse a charge. Request one at "
            f'<a href="{REPORT_PROBLEM}">{REPORT_PROBLEM}</a>.{refund_tail}</p>',
            "<h2>What you may not do</h2>",
            "<p>Do not redistribute the app or its content, resell access, reverse-engineer it except where the law "
            "allows, remove proprietary notices, or use the app to break the law. Do not use the app's output as if it "
            "were a certified professional result where a licence or a stamped document is required.</p>",
        ]
    if app["disclaimer"]:
        body.append("<h2>Professional disclaimer</h2>")
        body.append(app["disclaimer"])
    body.append("<h2>No warranty</h2>")
    body.append(
        "<p>The app is provided as is. To the extent the law allows, we make no warranty that it is error-free or fit "
        "for a particular purpose, and we are not liable for indirect or consequential loss, or for lost data. Nothing "
        "in these terms excludes liability that cannot lawfully be excluded, or your statutory rights as a consumer.</p>"
    )
    body.append("<h2>Changes to these terms</h2>")
    body.append(
        "<p>A change appears at this address with a new date above."
        + (""
           if upfront else
           " A change to what a purchase includes applies from your next renewal, not to a period you have already paid "
           "for."
           if app.get("subs", True) else
           " A change to what a purchase includes applies from your next purchase, not to something you have already "
           "bought.")
        + "</p>"
    )
    return head(f"{name} Terms of Use") + "\n".join(body) + "\n" + tail(app)


def support(app: dict) -> str:
    name, mail, slug = app["name"], app.get("email", EMAIL), app["slug"]
    updated = app.get("updated", UPDATED)
    body = [nav(app), f"<h1>{name} Support</h1>",
            f'<p style="opacity:.6">Last updated {updated}.</p>']
    if app.get("support_intro"):
        body.append(f"<p>{app['support_intro']}</p>")
    body += [
            "<h2>Contact us</h2>",
            f'<p>Email <a href="mailto:{mail}">{mail}</a>. Include the app name, the app version (Settings → Apps → '
            f"{name}, or the About screen), your iPhone model, the iOS version, and what you did just before the problem. "
            "We answer within two business days.</p>",
            "<h2>Common questions</h2>",
            faq_html(app)]
    if app.get("purchases", True):
        body += [
            "<h2>Purchases and restoring</h2>",
            (
                "<p>Purchases are handled by Apple and are protected behind an adult Parental Gate. On a new device "
                "or after reinstalling, pass the Parental Gate to open the Parent Sheet, tap <em>Restore Purchases</em>, "
                "and make sure the device is signed in with the same Apple Account that bought it. Purchases cannot be "
                "moved between Apple Accounts.</p>"
                if app.get("kids") else
                "<p>Purchases are handled by Apple. On a new phone or after reinstalling, open the purchase screen, tap "
                "<em>Restore Purchases</em>, and make sure the device is signed in with the same Apple Account that bought "
                "it. Purchases cannot be moved between Apple Accounts.</p>"
            ),
        ]
        if app.get("subs", True):
            body += [
                "<h2>Cancel a subscription</h2>",
                "<p><code>iOS Settings → Apple Account → Subscriptions</code>. Cancelling stops the next renewal and keeps "
                "access until the paid period ends. Deleting the app does not cancel anything.</p>",
            ]
        body += [
            "<h2>Refunds</h2>",
            f'<p>We cannot issue refunds — Apple handles all billing. Request one at '
            f'<a href="{REPORT_PROBLEM}">{REPORT_PROBLEM}</a>.</p>',
        ]
    elif app.get("upfront_price"):
        body += [
            "<h2>Refunds</h2>",
            f'<p>We cannot issue refunds — Apple handles all App Store billing. Request one at '
            f'<a href="{REPORT_PROBLEM}">{REPORT_PROBLEM}</a>.</p>',
        ]
    body += [
        "<h2>Where is my data?</h2>",
        ("<p>On your device only. There is no account and no cloud sync, so deleting the app deletes its data. Export "
         "anything you want to keep first.</p>"
         if app.get("export", True) else
         "<p>On your device only. There is no account and no cloud sync, so deleting the app deletes its data, and "
         "there is no backup to restore it from.</p>"),
        "<h2>Privacy</h2>",
        f'<p>See the <a href="/legal/{slug}/privacy/">privacy policy</a>'
        + (f' and the <a href="/legal/{slug}/terms/">terms of use</a>' if "terms" in pages(app) else "")
        + ".</p>",
        "<h2>Accessibility</h2>",
        "<p>If a screen is hard to use with VoiceOver, large text or a switch control, tell us which screen and "
        "which device — we treat it as a bug.</p>",
    ]
    return head(f"{name} Support") + "\n".join(body) + "\n" + tail(app)


def page_links(app: dict) -> str:
    return " · ".join(
        f'<a href="/legal/{app["slug"]}/{page}/">{label}</a>'
        for page, label in PAGE_LABELS if page in pages(app)
    )


def apps_table() -> str:
    rows = "\n".join(
        f'<tr><td>{app["name"]}</td><td>{page_links(app)}</td></tr>'
        for app in APPS
    )
    return ("<table>\n<thead><tr><th>App</th><th>Pages</th></tr></thead>\n<tbody>\n"
            + rows + "\n</tbody></table>\n")


def obsolete(what: str) -> str:
    """The one-size-fits-all /legal/privacy/ and /legal/support/ URLs: they stayed
    in App Store Connect for months, so they keep resolving, but the per-app pages
    are the real ones."""
    return (
        head(f"Legal — {what}")
        + f'<meta http-equiv="refresh" content="0; url=/legal/">'
        + f'<nav><a href="/legal/">All apps</a></nav>'
        + f"<h1>{what}</h1>"
        + "<p>Each app now has its own pages, because they no longer collect the same things. "
          "Pick the app you are using:</p>"
        + apps_table()
        + tail()
    )


def landing(app: dict) -> str:
    """<slug>/ — the marketing URL in App Store Connect."""
    name, slug = app["name"], app["slug"]
    items = "".join(
        f'<li><a href="/legal/{slug}/{page}/">{LANDING_LABELS[page]}</a></li>'
        for page, _ in PAGE_LABELS if page in pages(app)
    )
    return (
        head(f"{name}")
        + nav(app)
        + f"<h1>{name}</h1>"
        + f"<p>{app['purpose']}</p>"
        + "<h2>Pages</h2>"
        + f"<ul>{items}</ul>"
        + tail(app)
    )


def index() -> str:
    return (
        head("Legal — iOS apps")
        + '<nav><a href="/legal/">All apps</a></nav>'
        + "<h1>Legal</h1>"
        + f'<p style="opacity:.6">Privacy policies, terms of use and support pages for the iOS apps in this account. '
          f"Last updated {UPDATED}.</p>"
        + apps_table()
        + tail()
    )


def main() -> None:
    root = Path(__file__).resolve().parent
    slugs = [app["slug"] for app in APPS]
    assert len(slugs) == len(set(slugs)), "duplicate slug"
    generators = {"privacy": privacy, "terms": terms, "support": support}
    for app in APPS:
        # Games sell Remove Ads by itself or alongside a starter pack and three coin packs.
        if app.get("purchases", True):
            if app.get("subs", True):
                assert app["prices"]["weekly"] and app["prices"]["lifetime"], app["slug"]
            elif app.get("non_consumables"):
                assert all(n and d and pr for n, d, pr in app["non_consumables"]), app["slug"]
            elif app["prices"].keys() == {"removeads"}:
                assert app["prices"]["removeads"], app["slug"]
            else:
                assert all(app["prices"].get(k) for k in
                           ("removeads", "starter", "coins_small", "coins_medium", "coins_large")), app["slug"]
        for page in pages(app):
            target = root / app["slug"] / page / "index.html"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(generators[page](app), encoding="utf-8", newline="\n")
        (root / app["slug"] / "index.html").write_text(landing(app), encoding="utf-8", newline="\n")
    (root / "index.html").write_text(index(), encoding="utf-8", newline="\n")
    (root / "privacy" / "index.html").write_text(obsolete("Privacy policy"), encoding="utf-8", newline="\n")
    (root / "support" / "index.html").write_text(obsolete("Support"), encoding="utf-8", newline="\n")
    total = sum(len(pages(app)) for app in APPS) + len(APPS)
    print(f"wrote {total} pages for {len(APPS)} apps + index.html + 2 redirect stubs")
    if "--check" in sys.argv:
        for app in APPS:
            mail = app.get("email", EMAIL)
            for page in pages(app):
                path = root / app["slug"] / page / "index.html"
                assert path.exists(), path
                text = path.read_text(encoding="utf-8")
                assert mail in text, f"{path}: no contact email"
                assert EULA in text or page != "terms", f"{path}: terms without Apple EULA"
            assert (root / app["slug"] / "index.html").exists(), app["slug"]
        print("check: every page exists, has the contact email, terms cite Apple's EULA")


if __name__ == "__main__":
    main()
