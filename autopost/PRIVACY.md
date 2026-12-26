# My uploader: privacy policy

Last updated: 27 December 2026

My uploader is a private tool. The owner of this repository uses it to upload and schedule their own videos on their own YouTube channels. It is not offered to the public.

**What it accesses.** After the channel owner signs in with Google and presses Allow, it uses the YouTube Data API to read the channel's name, id and list of videos, to upload videos, and to add them to playlists.

**What it stores.** On the `autopost-state` branch of this repository: the channel's name and id, the ids and publish times of the videos it uploaded, and the Google login. The login is encrypted, and the key is kept in GitHub Actions secrets.

**What it shares.** Nothing is sold, used for ads or used to train AI models. The data goes only to Google, to do the uploads, and to GitHub, where the tool runs and keeps the list above. This repository is public, so that list can be seen by anyone; the login cannot be read.

**How to stop it.** Remove My uploader at https://myaccount.google.com/connections. The saved login then stops working. The stored data can be deleted by deleting the `autopost-state` branch.

**Contact.** Open an issue at https://github.com/mudit-lgtm/entertain-time-videos/issues.

The tool uses YouTube API Services. See the [YouTube Terms of Service](https://www.youtube.com/t/terms) and the [Google Privacy Policy](https://policies.google.com/privacy).
