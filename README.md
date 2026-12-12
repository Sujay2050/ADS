# DNS Shield Cloud Database

This repository is the **cloud blocklist folder** for your DNS Shield project.
You can add your own domains in `ads/custom-ads.txt` and `tracking/custom-tracking.txt`.
A GitHub Action rebuilds `database/domains.txt` whenever you push changes and once per day.

## Repository layout

```text
ads/                 Your ad-domain lists
tracking/            Your tracking-domain lists
allowlist/           Domains that must never be blocked
sources.txt          Public source lists used by the builder
tools/build_database.py
database/domains.txt Generated combined domain list
.github/workflows/update-database.yml
```

## Create your cloud folder

1. Sign in to GitHub and create a **Public** repository named `DNS-SHIELD-DATABASE`.
2. Upload the contents of this ZIP into the repository (upload the files inside the folder, not the outer ZIP).
3. Open **Settings → Actions → General** and ensure workflow permissions allow read and write access to repository contents.
4. Open **Actions** and run **Build DNS database** once, if it has not run automatically.
5. Your public download URL will be:

   `https://raw.githubusercontent.com/YOUR-GITHUB-USERNAME/DNS-SHIELD-DATABASE/main/database/domains.txt`

Replace `YOUR-GITHUB-USERNAME` with your GitHub username.

## Add your own domains

Edit `ads/custom-ads.txt` or `tracking/custom-tracking.txt`, one domain per line, then commit the change.
The Action rebuilds the combined list.

Valid examples:
```text
ads.example.test
tracker.example.test
subdomain.example.test
```

Use real domains only when you have verified they are advertising/tracking endpoints. Do not add broad service domains such as `google.com`, `youtube.com`, `googlevideo.com`, `jiotv.com`, or `jio.com`: blocking them can break apps and video playback.

## Important limits

- This is a **domain dataset hosting project**, not the ESP8266 firmware uploader.
- The ESP8266 firmware must separately download and safely load the generated list. The existing V3 firmware does not do that yet.
- A large list can exceed ESP8266 LittleFS capacity or memory/time limits. Start with a small list and test.
- DNS blocklists cannot reliably remove YouTube in-stream ads because ads and normal video may share infrastructure.
- Lists can contain false positives. Keep an allowlist and test carefully.
- This builder accepts hosts files, common adblock syntax, dnsmasq address rules, and plain one-domain-per-line files.
- Check each source's license and terms before redistributing its contents.
