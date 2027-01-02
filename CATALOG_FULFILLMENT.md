# Balun Market — catalogue and fulfilment setup (v11)

## Starter catalogue

On startup, the database migration creates these top-level sections and child categories:
- Games: PUBG Mobile, Arena Breakout, Genshin Impact, Mobile Legends, Roblox
- AI tools: ChatGPT, Claude, Gemini
- Services: Telegram, Discord
- Gift cards: Apple/iTunes, PlayStation Network, Steam Global

The migration creates categories only. It deliberately does **not** create fake products, prices, balances, stock codes, or payment offers. Add actual products, prices, regions, and stock from the admin panel after confirming your supplier and authorisation.

## Safe fulfilment rules

Never ask customers for account passwords, one-time codes, recovery codes, session cookies, or full payment-card data. Ask only for the minimum non-secret delivery identifiers. If a provider's official flow requires the customer to sign in, send the customer to that official provider flow rather than collecting their credentials in this shop.

Suggested product setup (manual fulfilment uses the existing product `kind=manual` and its `ask` / `ask_en` prompt):

| Catalogue item | Customer details to request | Fulfilment notes |
|---|---|---|
| PUBG Mobile | Player UID; region/server if the selected offer needs it | Tencent's Midasbuy is an official top-up store; available games and regions vary. Do not promise a region/package until checked. |
| Arena Breakout | Player UID; region/server | Midasbuy lists Arena Breakout, but regional availability and login flow vary. Confirm the selected market and authorised channel first. |
| Genshin Impact | UID and server | HoYoverse directs users to its official top-up centre and says to select the correct server/account. Use only official or explicitly authorised channels. |
| Mobile Legends | User ID and Zone ID | Direct top-up partners commonly require both identifiers. Confirm region and package with the authorised provider. |
| Roblox | Prefer a gift-card/code product; do not request password | Customer redeems at `roblox.com/redeem`. Roblox documents gift-card credit and redemption; don't advertise unsupported direct top-ups. |
| ChatGPT | No login credentials | Do not promise third-party account top-ups. OpenAI gift cards are currently US-only and limited to US-billed accounts; otherwise customer must use official billing. |
| Claude / Gemini | No login credentials | No general third-party top-up API is configured here. Use official billing or an authorised voucher programme if one becomes available in the customer's region. |
| Telegram Premium | Recipient @username or numeric recipient identifier, and chosen term | Telegram supports official Premium gifting (3, 6, or 12 months) and subscriptions through its listed official channels. Never request Telegram login codes. |
| Discord | Gift-card region and denomination; no password | Gift cards are region-limited and redemption/spending is via web/desktop in supported regions. Confirm account country/region before sale. |
| Apple/iTunes | Country/storefront and denomination | Match the card to the customer's Apple Account country/region. Never ask for Apple password or 2FA code. |
| PlayStation Network | PSN account region and denomination | Voucher region must match account region. |
| Steam Global | Confirm wallet currency/region and denomination | Steam Wallet codes are redeemed by the customer; Steam converts code value to the wallet currency. Check applicable regional restrictions. |

## Product editor checklist

For each real product:
1. Set a clear title and English title.
2. Set a precise package/denomination, region, delivery time and refund conditions in the description.
3. Choose `manual` for ID-based top-ups that require operator handling, `code` for one-time digital codes, and `link` only for safe public links.
4. Fill both Russian and English order prompts (`ask` and `ask_en`) for manual fulfilment.
5. For manual products, use prompts like `Player UID + server` or `User ID + Zone ID`; do not ask for passwords or login codes.
6. Test one low-value internal order, confirm the identifier is correct, and record the fulfilment result in the admin order workflow.
7. Do not enable a product until its supplier, package, region, price, and delivery method are verified.

## Current implementation boundary

v11 adds the category tree, updated category presentation, and a redesigned support chat. It does not connect game publishers or subscription providers directly. Automated fulfilment requires an authorised supplier API, credentials stored as server-side environment secrets, signed callbacks, idempotency keys, and provider-specific reconciliation. Until then, use manual fulfilment and mark orders complete only after checking the provider's result.
