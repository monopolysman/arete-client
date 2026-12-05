# Arete & Co client portal (client.areteandco.com)

Static site on GitHub Pages. Each client's dashboard is stored **encrypted** under `clients/<id>/`
(`<id>` = first 32 hex characters of SHA-256 of the client's lower-case email). Only the client's
password can open it, in their own browser. Never commit unencrypted client data to this repo.

## Weekly update (Friday report task)
1. For each vendor/landlord who receives a report: if `clients/<id>/key.json` does not exist, run
   `python3 tools/portal_tool.py newclient EMAIL --out .` and give the printed password to the broker
   for the client's covering email (first report only). Never store or log the password anywhere else.
2. Build the client's record as JSON in the shape of `tools/sample-record.json` (all their live listings
   in `properties`, every Friday appended to `weeks`, checklist dated from Rex), then run
   `python3 tools/portal_tool.py publish EMAIL record.json --out .` and commit `clients/<id>/data.json`.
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
