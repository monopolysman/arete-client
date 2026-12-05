# Arete & Co client portal (client.areteandco.com)

Static site on GitHub Pages. Each client's dashboard is stored **encrypted** under `clients/<id>/`
(`<id>` = first 32 hex characters of SHA-256 of `lowercase(email) + "\n" + password`, so an email
address alone reveals nothing). Only the client's password can open it, in their own browser.
Never commit unencrypted client data, email addresses or passwords to this repo.

The email -> id index lives only in OneDrive: `Arete & Co/Client Portal/portal-index.json`
(`{"client@email": "id"}`), never here.

## Weekly update (Friday report task)
1. For each vendor/landlord who receives a report, look up their id in portal-index.json. If there is
   none, run `python3 tools/portal_tool.py newclient EMAIL --out .` (prints `{"id","password"}`), add
   email -> id to portal-index.json in OneDrive, and put the password only in the client's covering
   email (first report only). Never store or log the password anywhere else.
2. Build the client's record as JSON in the shape of `tools/sample-record.json` (all their live listings
   in `properties`, every Friday appended to `weeks`, checklist dated from Rex), then run
   `python3 tools/portal_tool.py publish ID record.json --out .` and commit `clients/<id>/data.json`.
   Write the JSON outside the repo and delete it afterwards. Leave out `"sample"`.

## Record fields (per property)
kind sale|rent · address · area · price · beds · baths · sqft · launched (YYYY-MM-DD)
weeks[]: w (Friday date), rmS/rmD/rmE (Rightmove search/detail views/enquiries), zS/zD/zE (Zoopla),
web (site views), view (viewings that week), off (offers that week)
marketing[[activity, result]] · brief[3 paragraphs] · themesPos/themesNeg[[theme,count]] · valueView
viewings[[date, initials, Hot|Warm|Cool|Out, feedback]] · offers[[date, amount, position, status]]
competition[[street, price, beds, status, daysListed]] · local · recs[] ·
checklist[[group, [[step, date, done 1|0, note?]]]] · reports[dates]
Only real figures; omit anything unavailable. Viewer names as initials only.
