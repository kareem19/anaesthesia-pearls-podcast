# Anaesthesia Pearls | جرعة تخدير — self-hosted podcast

Site + RSS feed for GitHub Pages; episode MP3s on Internet Archive.
Feed URL (once deployed): https://kareem19.github.io/anaesthesia-pearls-podcast/feed.xml

## Deploy (one time)
1. Create public GitHub repo `anaesthesia-pearls-podcast`, push this folder's
   contents to `main`, enable Settings → Pages → deploy from `main` / root.
2. Create the 30 Internet Archive items listed in `episodes.json`
   (`ia_item_id`), uploading each episode MP3 renamed to `ia_filename`.
   Choose a Creative Commons licence on each item (IA requirement).
3. Verify feed.xml loads and one enclosure URL plays, then submit the feed
   URL to Apple Podcasts / Spotify / Pocket Casts etc.

## Add an episode
1. Upload MP3 to a new IA item `anaesthesia-pearls-epNN-<slug>` as
   `epNN-<slug>.mp3`; add thumbnail `assets/epNN.jpg`.
2. Append one entry to `episodes.json` (copy an existing entry's fields;
   `file_size_bytes` must be the exact MP3 size, `pub_date` ISO 8601).
3. Run `python3 generate_feed.py`, commit, push. Done.

## Move to a custom domain later
Change `BASE_URL` at the top of `generate_feed.py`, rerun, redeploy,
and 301-redirect the old feed URL if the old host allows it.
