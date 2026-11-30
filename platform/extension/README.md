# StudentBridge Connector (browser extension)

Brings the material a student **already sees** in Open eClass (and Delos lectures) into StudentBridge, so they
don't have to download and re-upload every file. It works with the access the student already has. The
university doesn't need to install, register or approve anything.

## Install (Chrome, Edge, Brave; Firefox not packaged yet)

1. Start StudentBridge (`server/start.bat` or `start.command`).
2. Open `chrome://extensions`, switch on **Developer mode** (top right), press **Load unpacked**, and pick this
   `extension` folder.
3. In StudentBridge open **Τα μαθήματά μου**, press **Κωδικός σύνδεσης**, then click the extension's icon and type the code.
4. Log in to eClass as usual, stay on an eClass page, open the extension and press **Βρες τα μαθήματά μου**.

## What it does, step by step

| Step | What happens | Where |
|---|---|---|
| Find courses | Reads the course links on your eClass home page (`courses/CODE/`) | your eClass tab |
| Scan | Opens each chosen course's **Documents** list and sub-folders, like clicking through them yourself | your eClass tab |
| Compare | Sends the list of file *addresses, dates and sizes* to StudentBridge, which answers new / changed / already here | this computer |
| Import | Downloads only the files you ticked, inside your eClass tab, and hands them to StudentBridge with their course, folder and original link | this computer |

## What it does **not** do

- It never sees your password: you log in to eClass yourself, on eClass's own page.
- It has **no "cookies" permission** and never sends your eClass session anywhere. Requests to eClass are made from
  inside the eClass tab, exactly as when you click a link.
- It never opens courses you aren't enrolled in, hidden files, or teacher/admin pages. It only fetches GET pages
  of the same eClass, and only document lists and files.
- **Download-blocked PDFs are respected.** If the lecturer turned off downloading for a PDF, the file is not
  downloaded. Only a link back to eClass is kept.
- Videos stay in Delos. Only the link is kept, plus the captions if the page's own player offers them.
- It is gentle: one request at a time, ¼ second apart, at most 150 folder pages per course.
- Everything it imports goes to StudentBridge **on this computer** (127.0.0.1), nowhere else.

## Permissions

| Permission | Why |
|---|---|
| `scripting` | to read eClass/Delos pages in the tab you're on when you press a button |
| `activeTab` | the same for other eClass installations (other universities), only after you click the icon |
| `storage` | to remember the pairing with StudentBridge and the progress of an import |
| hosts `eclass.uoa.gr`, `delos.uoa.gr` | NKUA's eClass and Delos |
| hosts `127.0.0.1:8100`, `localhost:8100` | StudentBridge on this computer |

## If something can't be imported

- **Download blocked / external link** → kept as a link to the original.
- **Unsupported type** (.zip, .doc, video…) → shown greyed out. Open it in eClass.
- **Session expired** → the import stops cleanly (what already arrived stays). Log in to eClass again and retry.
- **Anything else** → listed under "Δεν ήρθαν". Download it from eClass and use **Ανέβασμα αρχείου** in StudentBridge.

## Tested / not tested

Tested automatically (`python tools/connector_e2e.py`, 39 checks) in a real Chrome against a mock eClass built
from the real Open eClass 4.x templates. **Not yet tested against the real eclass.uoa.gr or Delos.** See the main README.
