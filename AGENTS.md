# Contributor instructions

Read README.md, docs/BUILDING.md, CONTRIBUTING.md and SECURITY.md before changes.
Preserve upstream copyright and licenses, branding assets, stable package identities and the signed update channel.
Never commit private keys, credentials, signing files or environment dumps. Use protected CI secrets only in the steps that need them.
Run applicable code checks and actionlint after workflow changes. Validate packaging before publication.
Do not change server defaults, signing identities or publish application binaries as part of an unrelated change.
