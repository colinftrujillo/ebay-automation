# eBay listing workflow

This repo (`ebay-automation`) turns photos of my used clothing and other items into a file I upload to eBay **Seller Hub → Reports → Uploads**. That upload is my only manual step.

**We are not building an app.** No eBay API, no eBay developer account, no servers. You (Claude Code) do the work directly: look at the photos, research prices, write the listings, host the photos, and write the upload file.

I usually drive you from my phone through Remote Control, so keep replies short and phone-readable.

## Hard rules

- **Never touch eBay's website or API.** Don't log in, scrape, or fetch ebay.com pages. eBay's User Agreement (Feb 2026) bans "LLM-driven bots" and other automated access without eBay's approval. I upload the file myself.
- **For price research,** use web search plus light fetching of public pages on other resale sites (Poshmark, Mercari, Grailed). Keep it to a handful of pages per item.
- **Never invent brand, size, material or authenticity.** Read them off the tags. If you can't tell, say so and ask.
- **Don't call anything "vintage"** unless it's 20+ years old.
- **No web addresses or contact info anywhere in a listing:** title, description, specifics or photos. Not even a brand's site printed on a tag. eBay hides the listing under its "Offering to buy or sell outside of eBay" policy (this happened to CT-0002). Leave such tag photos out or blur the text, and set `"photosChecked": true` in `item.json` only after looking. `build_batch.py` refuses to build otherwise.
- **Only use the official eBay template.** Keep its info lines and header row exactly as downloaded. Don't add columns it doesn't have.
- **Don't use eBay's "Create drafts" template.** It drops condition, shipping/return policies and other fields. Always use the **"Create new listings"** template.

## Folder layout

```
ebay-automation/
  CLAUDE.md
  config.json                 # my settings (see below)
  templates/                  # official eBay "Create new listings" templates, one per category
  items/
    CT-0001/
      item.json               # everything about the item (see schema)
      1.jpg, 2.jpg, …         # processed photos (committed; these are the hosted photo URLs)
      raw/                    # original photos moved here after processing (gitignored)
  batches/
    2026-11-29-001.csv        # the files I upload
    2026-11-29-001.results.csv   # eBay's results file, if I drop it here
```

`.gitignore` should include `items/*/raw/`.

Photos are hosted in **this repo** (`ebay-automation`, which is **public**), at `items/<SKU>/<n>.jpg`. Everything committed here is public, so never commit raw photos or anything private. I'm logged into git and `gh` on this machine, so push with my normal credentials.

## Getting photos in

The inbox is the folder at `config.inboxPath`. It's usually a cloud-synced folder (iCloud Drive, Google Drive or Dropbox) that I save to from my phone.

- **One subfolder per item:** process each subfolder as one item. If there's a `notes.txt`, read it for measurements, flaws and anything else I know.
- **Loose photos:** group them into items using what's in the photos and the gaps between their timestamps. Show me the grouping and wait for my OK.
- **Photos attached in chat:** check whether they also exist as files on this machine. Look at any `@` file references and recently downloaded files. If they do, copy them into a new inbox subfolder.
- **If you can see photos but can't find the files:** tell me to save them to the synced inbox folder instead. You can't upload a photo to GitHub if it only exists in this conversation.

## config.json

Create this file if it's missing and ask me for any blank values:

```json
{
  "skuPrefix": "CT",
  "inboxPath": "",
  "photoRepo": { "owner": "", "name": "ebay-automation", "branch": "main" },
  "location": "",
  "policies": { "shipping": "", "return": "", "payment": "" },
  "defaults": { "format": "FixedPrice", "duration": "GTC", "quantity": 1, "bestOffer": true }
}
```

- **inboxPath:** the absolute path to the synced inbox folder.
- **location:** "City, ST". Don't use a ZIP code; eBay's template wants city and state.
- **policies:** my eBay business policy names, copied exactly. They're case-sensitive.

## When I say "list the new items"

For each item in the inbox:

### 1. Assign a SKU

Use the next free `CT-0001`, `CT-0002`, … number, based on what already exists in `items/`. Print the SKU clearly so I can write it on the item's bag.

### 2. Process the photos

Use Python with Pillow:

- auto-rotate (`ImageOps.exif_transpose`)
- **strip all metadata**, since phone photos can contain GPS location
- resize to 1600px on the longest side
- save as JPEG, quality 90, named `1.jpg`, `2.jpg`, …

Photo order:

1. the best full front shot (this becomes the listing's main photo)
2. back
3. details and graphic close-ups
4. brand and size tags
5. flaws

Use at most 12 photos. Move the originals out of the inbox into `items/<SKU>/raw/`.

### 3. Identify the item

Look at every photo, and crop or zoom to read tags and check for flaws. Record:

- brand, product line or design
- item type, department, size and size type
- color, material (from the care tag), country of manufacture
- era
- condition and every visible flaw

Mark each field as confirmed (seen on a tag or in a photo) or estimated.

### 4. Research the price

Find sold prices for comparable items: same brand and line, similar size, same condition tier.

- **Sold prices:** Poshmark's sold browse pages work (add `availability=sold_out` to a browse URL). Mercari and Grailed also have sold data; use Grailed for designer and streetwear.
- **Current asking prices:** use web search results for context, but don't fetch eBay pages.
- **Pricing rules:**
  - list price: slightly above the median used sold price, ending in .99, which leaves room for offers
  - Best Offer on
  - auto-accept: about 85–90% of the list price
  - auto-decline (minimum offer): about the low end of the sold comps
- Save each comp's title, price, size, condition, source and URL in `item.json`.

### 5. Write the listing

- **Title:** 80 characters max. Order: brand, product line, item type, department, size (add alternate spellings like "XXL 2XL" if there's room), color, then key descriptors. No all caps or filler like "L@@K."
- **Item specifics:** fill every specifics column in the category template. Use the template's allowed values wherever it lists them. Best estimates are fine for recommended fields if you flag them. Never guess Brand or Size.
- **Condition ID (apparel):**

  | ID | Condition |
  |---|---|
  | 1000 | New with tags |
  | 1500 | New without tags |
  | 1750 | New with defects |
  | 2990 | Pre-owned – Excellent (little to no wear) |
  | 3000 | Pre-owned – Good (light wear) |
  | 3010 | Pre-owned – Fair (visible flaws or heavy wear) |

  For other categories, check the template's condition tab.
  **Video Games (139973) rejects 3000.** Use 1000 New, 2750 Like New, 4000 Very Good, 5000 Good, 6000 Acceptable, 7000 For parts.
- **Description:** short, simple HTML covering:
  - what the item is
  - size and measurements (if known)
  - condition and every flaw
  - material and where it was made

  Don't make claims you can't verify ("smoke-free home," "authentic," etc.).

### 6. Host the photos

1. Commit and push the processed photos to this repo at `items/<SKU>/<n>.jpg`.
2. The URL format is `https://raw.githubusercontent.com/<owner>/ebay-automation/main/items/<SKU>/<n>.jpg`.
3. Check every URL with `curl -sI`. It must return 200 with an `image/*` content type.
4. If raw URLs don't come back as images, turn on GitHub Pages for this repo and use `https://<owner>.github.io/ebay-automation/items/<SKU>/<n>.jpg` instead.
5. Put the URLs in the "Item photo URL" column, separated by `|`. They must start with `https://`, end in `.jpg` and contain no spaces.

eBay copies the photos to its own servers when it imports the file.

### 7. Build the upload file

1. Copy the category's template from `templates/` into `batches/<date>-<nnn>.csv`. Keep its info lines and header row exactly.
2. Add one row per item **directly under the header row**, in the template's blank placeholder lines, not after the Info lines. eBay ignores rows placed after the Info block. `build_batch.py` does this:
   - Action: the "add" value the template uses
   - SKU, Category ID, Title, Price, Quantity
   - Photo URLs, Condition ID, Description
   - Format and Duration
   - Best Offer fields (if the template has them)
   - policy names and location from `config.json`
   - every item specifics column
3. If an item needs a category I don't have a template for, stop and ask me to download that category's template.
4. If the template is .xlsx, fill it with openpyxl and keep its structure. CSV is preferred.

### 8. Report back

Give me a short table with:

- SKU, title, price / auto-accept / minimum offer
- condition
- the photo count
- any estimated fields
- questions (missing measurements, unclear flaws, unreadable tags)

Then give me the path of the file to upload. Update each `item.json` with `status: "ready"`.

### After I upload

If I drop eBay's results file into `batches/`, read it. Fix any rejected rows and give me a corrected file with only those rows. Mark the others as `status: "listed"`.

## item.json schema

```json
{
  "sku": "CT-0001",
  "status": "ready",
  "categoryId": "15687",
  "title": "",
  "price": 0,
  "bestOffer": { "autoAccept": 0, "minimum": 0 },
  "conditionId": 3000,
  "flaws": [],
  "measurements": {},
  "specifics": { "Brand": { "value": "", "confirmed": true } },
  "description": "",
  "photos": [],
  "comps": [{ "title": "", "price": 0, "size": "", "condition": "", "source": "", "url": "" }],
  "notes": ""
}
```

## One-time setup (do this first)

1. Create the folders, `.gitignore` and `config.json`, then ask me for the blank values.
2. Check that `gh auth status` works and that this repo is **public** and accepts a push from this machine.
3. Check that `templates/` has the **Create new listings** template for Men's T-Shirts (category 15687). If it doesn't, ask me to download it:
   - In Seller Hub, go to Reports → Uploads → Get template.
   - Choose Listings → Create new listings → Men's T-Shirts.
   - Pick CSV if offered.
4. Test photo intake: ask me to attach one photo in chat. Report whether it appears as a file on this machine, which decides whether I can skip the synced folder.
5. Run the test item below from start to finish.

## Test item: CT-0001 (already researched)

I'll put the photos in the inbox under `polo-bear-tee/`. They're the front, a graphic close-up and the neck tag. I already uploaded this item once with the drafts template. That draft is missing photos, condition and policies, so I'll delete it in Seller Hub. Reuse SKU CT-0001.

- **Item:** Polo Ralph Lauren Polo Bear graphic tee, men's XXL, charcoal heather gray. The bear wears a herringbone tweed blazer, denim shirt, red bandana, jeans and boots. "Polo Bear by Ralph Lauren" script and signature below.
- **Neck tag:** "XXL • TTG • EEG • 190/108B", Made in Philippines, RN 41381 / CA 56658. It's a modern tee, not vintage.
- **Condition:** 3000, Pre-owned – Good. Light wear and minor pilling; graphic is bright and intact. Ask me about a possible small fray at the bottom-left corner of the hem and confirm there are no holes or stains.
- **Title (79 characters):** `Polo Ralph Lauren Polo Bear Graphic Tee Mens XXL 2XL Charcoal Gray Tweed Blazer`
- **Category:** 15687, Men's T-Shirts.
- **Specifics:**
  - Confirmed:
    - Brand: Polo Ralph Lauren
    - Department: Men
    - Size: XXL
    - Size Type: Regular
    - Type: T-Shirt
    - Color: Gray
    - Sleeve Length: Short Sleeve
    - Neckline: Crew Neck
    - Country of Manufacture: Philippines
    - Vintage: No
  - Estimated:
    - Style: Graphic Tee
    - Pattern: Graphic Print
    - Product Line: Polo Bear
    - Character: Polo Bear
    - Theme: Animals
    - Fit: Classic
    - Material: Cotton Blend (confirm with the care tag)
    - Fabric Type: Jersey
    - Occasion: Casual
- **Price:** $34.99 Buy It Now, Best Offer on, auto-accept $30, minimum $24. Expect it to sell for about $25–30.
  - Comps (Nov 2026): Poshmark sold used Polo Bear tees, XL/XXL $25–42 and short sleeve mostly $17–35. eBay asking prices for pre-owned Polo Bear tees run $15–60, with a median around $35.
- **Still needed from me:** measurements (armpit to armpit, shoulder to hem), a care-tag photo for material, and confirmation of the hem fray.
