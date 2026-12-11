# YouTube: podcast playlist

A Make scenario adds every video whose description contains `#ConnectionLabPodcast` to the podcast playlist
(PLXOFAM7n_237zLkOU_weUS-Sy2scgujBT), every 2 hours. The tag is the only way in.

1. **Description.** Podcast episodes only, never other long videos: `python3 yt_description.py body.txt chapters.txt > description.txt`
   puts `#ConnectionLabPodcast` on line 1. Check any description with `yt_description.py --check description.txt`.
2. **Check, about 4 h after the episode goes public on YouTube** (Make runs every 2 h): `python3 check_playlist.py <video_id>`.
   It reads the public playlist feed and exits 1 with "Make's YouTube step may have failed" if the video is missing.
   With no ID, it checks every recent channel upload tagged `#ConnectionLabPodcast`.
   Read-only; needs www.youtube.com allowed.
3. **Trigger.** When an episode is published or scheduled on YouTube, the publishing Claude session schedules a one-shot
   check into itself for the public time + 4 h (send_later), running `check_playlist.py <video_id>` and reporting the result to Alex.
