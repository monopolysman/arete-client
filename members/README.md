# Arete & Co Members' Portal (client.areteandco.com/members/)

Lives in the `members/` folder of the client portal site, using the same encryption. Each member's data is stored
**encrypted** under `members/data/<id>/`, where `<id>` is the first 32 hex characters of SHA-256 of
`lowercase(email) + "\n" + password`. An email address alone reveals nothing, and only the member's
own password can open their data, in their own browser.

Never commit unencrypted member data, email addresses or passwords to this repo.
The email -> id index lives only in OneDrive: `Arete & Co/Members Portal/members-index.json`.

Run the commands below from the repository root.

## Adding a member
1. `python3 members/tools/member_tool.py newmember EMAIL --out members` prints `{"id","password"}`.
2. Add email -> id to members-index.json in OneDrive. Give the password to the member directly.
   Never store or log it anywhere else.
3. Build their record in the shape of `members/tools/sample-record.json` (leave out `"sample"`), then
   `python3 members/tools/member_tool.py publish ID record.json --out members` and commit `members/data/<id>/data.json`.
   Write the JSON outside the repo and delete it afterwards.

## Record
member{name, first, initials, tier, splits{member, arete}} · year · earn{paid, invoiced} ·
membership{status, note} · summary · attention[] · today[] · engine[] · deals[[property, type, stage,
Member|Arete, fee]] · stock[] (url = client link, road name only) · clients[] · counts{Member, Arete, Review} ·
reports[] · payments[] · notices[] (ack: 1 = member must confirm) · links{terms, fees, onedrive} ·
daniel{question: answer} · danielHello · leaderboard

## Leaderboard
`leaderboard{updated, month, quarter, year}`. Each period is `{label, rows[]}` and each row is
`{n: name, i: initials (optional), b: billings in £, d: deals, me: 1 on the member's own row}`.
Billings are the gross fees invoiced by Arete & Co for deals the member ran. The portal sorts and ranks
the rows itself (equal billings share a place). Every member's record carries the same table, with `me`
set on their own row only. A record without `leaderboard` shows "appears once billings are linked".

Member actions (register a client, accept a deal engine opportunity, confirm a notice, etc.) open an
email to ae@areteandco.com from the member's own mailbox, so every action has a dated record.

## Demo account
`members/data/027338ac147779721260461b84984d85/` is a demo login with sample data. Delete that folder
before members are given access if you no longer need it.
