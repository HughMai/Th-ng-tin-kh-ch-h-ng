# Twilio — Enki setup and AU number runbook

Last verified: **2026-06-23** against the live Twilio account, Twilio's
Regulatory Compliance API, and the running speed-to-lead app.

## Current state

- Twilio account: full and active.
- One US development number: voice + SMS enabled and already wired to
  `https://stl.187-77-133-39.sslip.io/twilio/*`.
- Live app health endpoint: passing.
- AU regulatory bundles: Mobile — Individual (draft) and Local — Individual
  (draft). Each has an end user attached but no supporting documents.
- Availability check: AU mobile numbers with voice + SMS were available. No
  matching `02` local numbers with both voice + SMS were available at the time
  of checking.

Never put the Account SID, Auth Token, government ID, or proof-of-address
documents in this repository. Upload identity documents only in Twilio's
Console.

## Recommended demo-number path

Finish the existing **Australia: Mobile — Individual** bundle. Twilio states
that its individual service path can be used in connection with an individual's
trade, craft, or profession, which fits a sole trader operating under their
legal name.

Documents required by the current AU Mobile — Individual regulation:

1. Proof of identity: government-issued ID or passport.
2. Proof of Australian address: government-issued ID showing the address,
   utility bill, tax notice, rent receipt, or title deed.

The ABN is valid for business paperwork but is not a required field in this
individual bundle. A Twilio Business bundle instead requires an ABN/ACN plus a
current ASIC company extract or Record of Registration for Business, proof of
address, authorized-representative ID, and sometimes a letter of authorization.

If Twilio asks for the use case, use:

> Inbound voice and SMS for an AI-assisted missed-call text-back and booking
> service responding to customer-initiated enquiries for Australian home-service
> businesses. No cold marketing.

## After Twilio approves the bundle

1. Copy the approved bundle's `BU...` SID from Twilio Console. It is an
   identifier, not an authentication secret.
2. On the deployed app, provision an AU mobile number:

```bash
python provision_number.py \
  --tenant dave \
  --buy \
  --number-type mobile \
  --bundle-sid BUxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx \
  --owner-mobile +61XXXXXXXXX
```

This buys one available voice+SMS mobile number, attaches the bundle, points
voice and SMS webhooks at Enki, and writes the number and alert mobile to the
tenant config. Purchasing incurs Twilio charges and must not be run without
Hughie's explicit confirmation.

For an already-owned number, wire it without buying:

```bash
python provision_number.py \
  --tenant dave \
  --number +61XXXXXXXXX \
  --owner-mobile +61XXXXXXXXX
```

## Environment variables

Preferred names:

- `TWILIO_ACCOUNT_SID`
- `TWILIO_AUTH_TOKEN`
- `PUBLIC_HOSTNAME` (the provisioner derives `https://...` from this)

The code temporarily supports the old local names `Twilio_SID` and
`Twilio_Auth` for compatibility. New deployments should use the preferred
uppercase names.

## Production-client caution

The demo number is Hughie's. A production number used for a client's callers
may be considered subassigned or may need the client's regulatory details.
Check the then-current Twilio requirement before purchase or porting; do not
assume Hughie's ABN covers every client's number.

## Primary references

- Twilio AU regulatory guidelines:
  https://www.twilio.com/en-us/guidelines/au/regulatory
- Twilio AU SMS guidelines:
  https://www.twilio.com/en-us/guidelines/au/sms
- Twilio Regulatory Compliance API:
  https://www.twilio.com/docs/phone-numbers/regulatory/api
