# R2 Cost Guard

Updated: 2026-10-04

## Non-negotiable rule

The Content Platform must not intentionally exceed Cloudflare R2's included
Standard-storage allowance.

The platform therefore uses a stricter internal safety envelope:

- warning threshold: 8,000,000,000 bytes;
- absolute application hard cap: 9,000,000,000 bytes;
- Cloudflare included Standard storage: 10 GB-month/month.

The 9 GB cap is deliberately below the included 10 GB-month allowance to leave
billing margin.

Application code may allow operators to LOWER the hard cap, but it must never
allow configuration to raise it above 9,000,000,000 bytes.

## Upload enforcement

Before every rendered-Short upload:

1. list every object in the dedicated R2 bucket;
2. sum actual object sizes;
3. account for replacement of the same deterministic object key so it is not
   double-counted;
4. add the incoming MP4 size;
5. refuse the upload if projected storage is greater than 9 GB.

The check covers the entire configured bucket, not only objects known to the
local database.

The upload explicitly uses R2 Standard storage. Do not switch rendered Shorts
to Infrequent Access because the normal R2 storage free tier does not apply to
that storage class.

## Phone alerts

At or above 8 GB after a successful upload, send a Telegram ACTION_REQUIRED
notification:

    ⚠️ R2 storage warning
    <usage> used • 9 GB safety cap

The warning is deduplicated for the UTC calendar month.

If an upload would cross the 9 GB hard cap:

- do not upload the object;
- mark that remote artifact sync attempt FAILED without changing the underlying
  completed render;
- send a Telegram ACTION_REQUIRED notification:

    🛑 R2 upload blocked
    <projected usage> projected • 9 GB safety cap

The block notification is also deduplicated for the UTC calendar month.

The user/ChatGPT must decide what old R2 artifacts to delete or otherwise clean
up before explicitly retrying the remote-access sync.

## Billing context

Cloudflare R2 Standard currently includes:
- 10 GB-month storage per month;
- 1 million Class A operations per month;
- 10 million Class B operations per month;
- free Internet egress.

The current hard guard specifically guarantees that Content Platform uploads
cannot push this dedicated bucket above the conservative 9 GB storage ceiling.
Normal Content Platform object operation volume is expected to remain far below
the included operation allowances, but operation counts should remain simple
and intentional.

R2 billing/pricing may change. Before materially changing this subsystem,
re-check the current Cloudflare pricing documentation.

## Scope

Only finished rendered Shorts use this bucket.

Raw anime episodes and analysis proxies must remain local unless the user
explicitly changes that policy.

Never remove, raise, or bypass the 9 GB hard cap without an explicit user
decision that supersedes this rule.
